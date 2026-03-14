from datetime import datetime, timezone, timedelta

import httpx
from bson import ObjectId

from app.config import settings
from app.database import get_db
from app.models.subscription import PLAN_LIMITS

PLAN_PRICES = {
    "basic": 99,
    "pro": 249,
    "enterprise": 799,
}


class GrowClient:
    """Live Grow (Meshulam) API client."""

    def __init__(self):
        self.base_url = settings.grow_base_url
        self.user_id = settings.grow_user_id
        self.page_code = settings.grow_page_code
        self.api_key = settings.grow_api_key

    async def create_payment(self, plan: str, full_name: str, phone: str, email: str, success_url: str, cancel_url: str, notify_url: str) -> dict:
        async with httpx.AsyncClient() as client:
            data = {
                "pageCode": self.page_code,
                "userId": self.user_id,
                "apiKey": self.api_key,
                "sum": PLAN_PRICES[plan],
                "successUrl": success_url,
                "cancelUrl": cancel_url,
                "description": f"Meeting Agent - {plan} plan",
                "pageField[fullName]": full_name,
                "pageField[phone]": phone,
                "pageField[email]": email,
                "notifyUrl": notify_url,
                "cField1": plan,
            }
            resp = await client.post(f"{self.base_url}/createPaymentProcess", data=data)
            return resp.json()

    async def get_transaction_info(self, process_id: str) -> dict:
        async with httpx.AsyncClient() as client:
            data = {
                "pageCode": self.page_code,
                "userId": self.user_id,
                "apiKey": self.api_key,
                "processId": process_id,
            }
            resp = await client.post(f"{self.base_url}/getPaymentProcessInfo", data=data)
            return resp.json()

    async def approve_transaction(self, transaction_id: str) -> dict:
        async with httpx.AsyncClient() as client:
            data = {
                "pageCode": self.page_code,
                "userId": self.user_id,
                "apiKey": self.api_key,
                "transactionId": transaction_id,
            }
            resp = await client.post(f"{self.base_url}/approveTransaction", data=data)
            return resp.json()


class MockGrowClient:
    """Mock Grow client for development/testing."""

    _counter = 0

    async def create_payment(self, plan: str, full_name: str, phone: str, email: str, success_url: str, cancel_url: str, notify_url: str) -> dict:
        MockGrowClient._counter += 1
        return {
            "status": 1,
            "data": {
                "processId": f"mock-process-{MockGrowClient._counter}",
                "processToken": f"mock-token-{MockGrowClient._counter}",
                "url": f"https://sandbox.meshulam.co.il/mock/{MockGrowClient._counter}",
            },
        }

    async def get_transaction_info(self, process_id: str) -> dict:
        return {
            "status": 1,
            "data": {
                "processId": process_id,
                "transactionId": "mock-txn-1",
                "statusCode": 2,  # Paid
            },
        }

    async def approve_transaction(self, transaction_id: str) -> dict:
        return {"status": 1, "data": {"transactionId": transaction_id}}


def get_grow_client():
    if settings.grow_service == "live":
        return GrowClient()
    return MockGrowClient()


async def create_payment_process(user_id: ObjectId, plan: str, full_name: str, phone: str, email: str) -> dict:
    if plan not in PLAN_PRICES:
        raise ValueError(f"Invalid plan: {plan}")

    client = get_grow_client()
    result = await client.create_payment(
        plan=plan,
        full_name=full_name,
        phone=phone,
        email=email,
        success_url="http://localhost:3000/billing?status=success",
        cancel_url="http://localhost:3000/billing?status=cancel",
        notify_url="http://localhost:8000/api/billing/webhook",
    )
    return result


async def handle_webhook(payload: dict) -> bool:
    """Process Grow webhook callback."""
    db = get_db()
    plan = payload.get("cField1", "basic")
    transaction_id = payload.get("transactionId")
    transaction_token = payload.get("transactionToken")

    # Approve the transaction
    client = get_grow_client()
    await client.approve_transaction(transaction_id)

    # Find user by email from payload or custom fields
    email = payload.get("payerEmail", "")
    user = await db["users"].find_one({"email": email})
    if not user:
        return False

    now = datetime.now(timezone.utc)
    await db["subscriptions"].update_one(
        {"user_id": user["_id"]},
        {
            "$set": {
                "plan": plan,
                "max_concurrent_bots": PLAN_LIMITS.get(plan, 0),
                "status": "active",
                "grow_transaction_id": transaction_id,
                "grow_direct_debit_id": transaction_token,
                "current_period_start": now,
                "current_period_end": now + timedelta(days=30),
                "updated_at": now,
            }
        },
    )
    return True


async def get_subscription(user_id: ObjectId) -> dict | None:
    db = get_db()
    return await db["subscriptions"].find_one({"user_id": user_id})
