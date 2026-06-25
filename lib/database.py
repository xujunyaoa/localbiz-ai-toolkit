"""Supabase database management"""
import random
import string
from datetime import datetime, date
from supabase import create_client, Client
from lib.config import SUPABASE_URL, SUPABASE_KEY

_client: Client = None


def get_client() -> Client:
    global _client
    if _client is None:
        _client = create_client(SUPABASE_URL, SUPABASE_KEY)
    return _client


def get_today_usage(fingerprint: str) -> int:
    today = date.today().isoformat()
    result = get_client().table("usage_log").select("id", count="exact").eq(
        "fingerprint", fingerprint
    ).gte("created_at", today).execute()
    return result.count or 0


def record_usage(fingerprint: str, tool_type: str):
    get_client().table("usage_log").insert({
        "fingerprint": fingerprint,
        "tool_type": tool_type,
    }).execute()


def is_activated(fingerprint: str) -> bool:
    result = get_client().table("activated_users").select("id").eq(
        "fingerprint", fingerprint
    ).limit(1).execute()
    return len(result.data) > 0


def activate_code(code: str, fingerprint: str) -> tuple[bool, str]:
    client = get_client()
    result = client.table("activation_codes").select("*").eq("code", code).limit(1).execute()
    if not result.data:
        return False, "Activation code not found"
    row = result.data[0]
    if row["is_used"]:
        return False, "This code has already been used"
    now = datetime.now().isoformat()
    client.table("activation_codes").update({
        "is_used": True,
        "used_by_fingerprint": fingerprint,
        "used_at": now,
    }).eq("code", code).execute()
    client.table("activated_users").upsert({
        "fingerprint": fingerprint,
    }).execute()
    return True, "Activated! Unlimited access unlocked"


def claim_from_pool(fingerprint: str = "") -> tuple[bool, str]:
    client = get_client()
    if fingerprint:
        if is_activated(fingerprint):
            return False, "Already activated, no need to claim again"
        result = client.table("activation_codes").select("code").eq(
            "claimed_by_fingerprint", fingerprint
        ).eq("is_used", False).limit(1).execute()
        if result.data:
            return True, result.data[0]["code"]
    result = client.table("activation_codes").select("code").eq(
        "is_used", False
    ).is_("claimed_by_fingerprint", None).order("created_at").limit(1).execute()
    if not result.data:
        return False, "No codes available. Please contact the seller."
    code = result.data[0]["code"]
    now = datetime.now().isoformat()
    client.table("activation_codes").update({
        "claimed_at": now,
        "claimed_by_fingerprint": fingerprint or None,
    }).eq("code", code).execute()
    return True, code


def get_unused_count() -> int:
    result = get_client().table("activation_codes").select("id", count="exact").eq("is_used", False).execute()
    return result.count or 0


def generate_codes(count: int = 10) -> list[str]:
    client = get_client()
    codes = []
    for _ in range(count):
        while True:
            parts = [''.join(random.choices(string.ascii_uppercase + string.digits, k=4)) for _ in range(3)]
            code = f"LBZ-{'-'.join(parts)}"
            try:
                client.table("activation_codes").insert({"code": code}).execute()
                codes.append(code)
                break
            except Exception:
                continue
    return codes


def get_code_stats() -> dict:
    client = get_client()
    total = client.table("activation_codes").select("id", count="exact").execute().count or 0
    used = client.table("activation_codes").select("id", count="exact").eq("is_used", True).execute().count or 0
    users = client.table("activated_users").select("id", count="exact").execute().count or 0
    return {"total": total, "used": used, "unused": total - used, "activated_users": users}


def get_all_codes() -> list[dict]:
    result = get_client().table("activation_codes").select("*").order("created_at", desc=True).execute()
    return result.data


def get_setting(key: str, default: str = "") -> str:
    result = get_client().table("settings").select("value").eq("key", key).limit(1).execute()
    return result.data[0]["value"] if result.data else default


def set_setting(key: str, value: str):
    get_client().table("settings").upsert({"key": key, "value": value}).execute()


def get_all_settings() -> dict:
    result = get_client().table("settings").select("key, value").execute()
    return {row["key"]: row["value"] for row in result.data}
