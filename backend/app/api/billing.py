from fastapi import APIRouter, HTTPException, Depends, Request, status
from bson import ObjectId

from app.schemas.billing import CreatePaymentRequest, CreatePaymentResponse, SubscriptionResponse
from app.services.billing_service import create_payment_process, handle_webhook, get_subscription
from app.api.deps import get_authenticated_user

router = APIRouter(prefix="/api/billing", tags=["billing"])


@router.post("/create-payment", response_model=CreatePaymentResponse)
async def create_payment(req: CreatePaymentRequest, user: dict = Depends(get_authenticated_user)):
    try:
        result = await create_payment_process(
            user_id=user["_id"],
            plan=req.plan,
            full_name=req.full_name,
            phone=req.phone,
            email=req.email or user["email"],
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    data = result.get("data", {})
    return CreatePaymentResponse(
        payment_url=data.get("url", ""),
        process_id=data.get("processId", ""),
    )


@router.post("/webhook")
async def webhook(request: Request):
    form_data = await request.form()
    payload = dict(form_data)
    success = await handle_webhook(payload)
    if not success:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Webhook processing failed")
    return {"status": "ok"}


@router.get("/subscription", response_model=SubscriptionResponse)
async def get_user_subscription(user: dict = Depends(get_authenticated_user)):
    sub = await get_subscription(user["_id"])
    if not sub:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No subscription found")

    return SubscriptionResponse(
        id=str(sub["_id"]),
        plan=sub["plan"],
        max_concurrent_bots=sub["max_concurrent_bots"],
        status=sub["status"],
        current_period_start=sub["current_period_start"].isoformat(),
        current_period_end=sub["current_period_end"].isoformat(),
    )
