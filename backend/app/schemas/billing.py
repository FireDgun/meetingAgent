from pydantic import BaseModel


class CreatePaymentRequest(BaseModel):
    plan: str  # "basic" | "pro" | "enterprise"
    full_name: str
    phone: str
    email: str = ""


class CreatePaymentResponse(BaseModel):
    payment_url: str
    process_id: str


class SubscriptionResponse(BaseModel):
    id: str
    plan: str
    max_concurrent_bots: int
    status: str
    current_period_start: str
    current_period_end: str
