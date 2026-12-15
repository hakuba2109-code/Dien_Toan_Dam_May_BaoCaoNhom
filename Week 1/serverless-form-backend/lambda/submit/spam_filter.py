import hashlib
import re
import time
import boto3
from botocore.exceptions import ClientError

dynamodb = boto3.resource("dynamodb", region_name="us-east-1")
RATE_LIMIT_TABLE = "rate_limit"

MIN_SUBMIT_SECONDS = 3       # Time-trap: dưới 3 giây -> bot
RATE_LIMIT_WINDOW = 60       # Cửa sổ 60 giây
RATE_LIMIT_MAX_REQ = 5       # Tối đa 5 lần gửi / 60 giây / IP
SPAM_SCORE_THRESHOLD = 50    # Điểm >= 50 -> đánh dấu spam

SPAM_KEYWORDS = [
    "crypto", "casino", "viagra", "free money", "click here",
    "win prize", "lottery", "loan", "bitcoin", "xxx"
]
DISPOSABLE_DOMAINS = [
    "tempmail.com", "10minutemail.com", "mailinator.com", "guerrillamail.com"
]


def hash_ip(ip_address: str) -> str:
    raw = (ip_address or "unknown").encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def check_rate_limit(ip_hash: str, now_ts: int, table=None) -> tuple[bool, int]:
    if table is None:
        table = dynamodb.Table(RATE_LIMIT_TABLE)

    window_start = (now_ts // RATE_LIMIT_WINDOW) * RATE_LIMIT_WINDOW
    pk = f"{ip_hash}#{window_start}"
    ttl_val = window_start + (RATE_LIMIT_WINDOW * 5)

    try:
        resp = table.update_item(
            Key={"ipHash#windowStart": pk},
            UpdateExpression="SET #cnt = if_not_exists(#cnt, :zero) + :inc, #ttl = :ttl",
            ExpressionAttributeNames={"#cnt": "count", "#ttl": "ttl"},
            ExpressionAttributeValues={":zero": 0, ":inc": 1, ":ttl": ttl_val},
            ReturnValues="UPDATED_NEW",
        )
        count = int(resp["Attributes"]["count"])
        return (count > RATE_LIMIT_MAX_REQ), count
    except ClientError as e:
        print(f"[WARN] DynamoDB rate_limit error: {e}")
        return False, 0


def calculate_content_score(name: str, email: str, message: str) -> tuple[int, list[str]]:
    score = 0
    reasons = []
    text = f"{name} {message}".strip()
    lower_text = text.lower()

    urls = re.findall(r"(https?://|www\.)", lower_text)
    if urls:
        pts = 25 * len(urls)
        score += pts
        reasons.append(f"contains_url({len(urls)})")

    matched_kw = [kw for kw in SPAM_KEYWORDS if kw in lower_text]
    if matched_kw:
        score += 40
        reasons.append(f"spam_keywords({','.join(matched_kw)})")

    letters = [c for c in message if c.isalpha()]
    if len(letters) >= 10:
        upper_ratio = sum(1 for c in letters if c.isupper()) / len(letters)
        if upper_ratio > 0.6:
            score += 20
            reasons.append("excessive_caps")

    msg_len = len(message.strip())
    if msg_len < 5 or msg_len > 2000:
        score += 20
        reasons.append("invalid_length")

    if "@" in email:
        domain = email.split("@")[-1].lower().strip()
        if domain in DISPOSABLE_DOMAINS:
            score += 30
            reasons.append("disposable_email")

    return score, reasons


def evaluate_submission(payload: dict, source_ip: str, now_ts: int = None, rate_table=None) -> dict:
    if now_ts is None:
        now_ts = int(time.time())

    ip_hash = hash_ip(source_ip)
    honeypot = str(payload.get("website_hp", "")).strip()
    name = str(payload.get("name", "")).strip()
    email = str(payload.get("email", "")).strip()
    message = str(payload.get("message", "")).strip()

    # Lớp 1: Honeypot
    if honeypot != "":
        return {
            "is_spam": True,
            "status_code": 400,
            "status": "spam",
            "reason": "honeypot",
            "score": 100,
            "ip_hash": ip_hash,
        }

    # Lớp 2: Time-trap
    try:
        loaded_at = int(payload.get("formLoadedAt", 0))
    except (ValueError, TypeError):
        loaded_at = 0

    if loaded_at <= 0 or (now_ts - loaded_at) < MIN_SUBMIT_SECONDS:
        return {
            "is_spam": True,
            "status_code": 400,
            "status": "spam",
            "reason": "time_trap",
            "score": 100,
            "ip_hash": ip_hash,
        }

    # Lớp 3: Rate limiting theo IP
    is_rate_limited, req_count = check_rate_limit(ip_hash, now_ts, table=rate_table)
    if is_rate_limited:
        return {
            "is_spam": True,
            "status_code": 429,
            "status": "spam",
            "reason": f"rate_limit(count={req_count})",
            "score": 100,
            "ip_hash": ip_hash,
        }

    # Lớp 4: Content Scoring
    score, detail_reasons = calculate_content_score(name, email, message)
    if score >= SPAM_SCORE_THRESHOLD:
        return {
            "is_spam": True,
            "status_code": 400,
            "status": "spam",
            "reason": f"content_score:{';'.join(detail_reasons)}",
            "score": score,
            "ip_hash": ip_hash,
        }

    return {
        "is_spam": False,
        "status_code": 200,
        "status": "valid",
        "reason": "ok",
        "score": score,
        "ip_hash": ip_hash,
    }
