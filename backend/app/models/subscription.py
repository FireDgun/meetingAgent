from datetime import datetime, timezone, timedelta

PLAN_LIMITS = {
    "free": 0,
    "basic": 1,
    "pro": 3,
    "enterprise": 10,
}


def new_subscription(user_id, plan: str = "free") -> dict:
    now = datetime.now(timezone.utc)
    return {
        "user_id": user_id,
        "plan": plan,
        "max_concurrent_bots": PLAN_LIMITS.get(plan, 0),
        "grow_transaction_id": None,
        "grow_direct_debit_id": None,
        "status": "active" if plan == "free" else "trial",
        "current_period_start": now,
        "current_period_end": now + timedelta(days=30),
        "created_at": now,
        "updated_at": now,
    }
