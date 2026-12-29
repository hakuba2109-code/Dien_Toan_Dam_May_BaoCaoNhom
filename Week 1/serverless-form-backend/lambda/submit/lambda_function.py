import json
import os
import uuid
from datetime import datetime, timezone
import boto3
from botocore.exceptions import ClientError

import spam_filter

dynamodb = boto3.resource("dynamodb", region_name="us-east-1")
sns = boto3.client("sns", region_name="us-east-1")

SUBMISSIONS_TABLE = os.environ.get("SUBMISSIONS_TABLE", "submissions")
SNS_TOPIC_ARN = os.environ.get(
    "SNS_TOPIC_ARN",
    "arn:aws:sns:us-east-1:851725506606:FormNotificationTopic"
)

CORS_HEADERS = {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Headers": "Content-Type,x-api-key",
    "Access-Control-Allow-Methods": "OPTIONS,POST",
    "Content-Type": "application/json",
}


def build_response(status_code: int, body: dict) -> dict:
    return {
        "statusCode": status_code,
        "headers": CORS_HEADERS,
        "body": json.dumps(body, ensure_ascii=False),
    }


def extract_source_ip(event: dict) -> str:
    req_ctx = event.get("requestContext", {})
    # REST API v1
    identity = req_ctx.get("identity", {})
    if identity.get("sourceIp"):
        return identity["sourceIp"]
    # HTTP API v2
    http_info = req_ctx.get("http", {})
    if http_info.get("sourceIp"):
        return http_info["sourceIp"]
    # Fallback header X-Forwarded-For
    headers = event.get("headers") or {}
    xff = headers.get("X-Forwarded-For") or headers.get("x-forwarded-for")
    if xff:
        return xff.split(",")[0].strip()
    return "127.0.0.1"


def lambda_handler(event, context, rate_table=None, sub_table=None, sns_client=None):
    # Xử lý preflight CORS
    http_method = event.get("httpMethod") or event.get("requestContext", {}).get("http", {}).get("method", "POST")
    if http_method == "OPTIONS":
        return build_response(200, {"message": "CORS preflight OK"})

    # Parse JSON body
    try:
        raw_body = event.get("body") or "{}"
        payload = json.loads(raw_body) if isinstance(raw_body, str) else raw_body
    except json.JSONDecodeError:
        return build_response(400, {"status": "error", "message": "Invalid JSON body"})

    form_id = str(payload.get("formId", "contact-default")).strip() or "contact-default"
    name = str(payload.get("name", "")).strip()
    email = str(payload.get("email", "")).strip()
    message = str(payload.get("message", "")).strip()

    if not name or not email or not message:
        return build_response(400, {
            "status": "error",
            "message": "Vui lòng nhập đầy đủ họ tên, email và nội dung."
        })

    source_ip = extract_source_ip(event)
    now_dt = datetime.now(timezone.utc)
    now_ts = int(now_dt.timestamp())
    created_at_iso = now_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    submission_id = str(uuid.uuid4())[:8]

    # Gọi module chống spam 4 lớp
    eval_result = spam_filter.evaluate_submission(
        payload=payload,
        source_ip=source_ip,
        now_ts=now_ts,
        rate_table=rate_table,
    )

    # Lưu bản ghi vào bảng DynamoDB submissions (lưu cả valid và spam để thống kê)
    if sub_table is None:
        sub_table = dynamodb.Table(SUBMISSIONS_TABLE)

    item = {
        "formId": form_id,
        "createdAt#id": f"{created_at_iso}#{submission_id}",
        "id": submission_id,
        "createdAt": created_at_iso,
        "name": name,
        "email": email,
        "message": message,
        "status": eval_result["status"],
        "reason": eval_result["reason"],
        "score": eval_result["score"],
        "ipHash": eval_result["ip_hash"],
        "userAgent": (event.get("headers") or {}).get("User-Agent", "unknown"),
    }

    try:
        sub_table.put_item(Item=item)
    except ClientError as e:
        print(f"[ERROR] DynamoDB put_item failed: {e}")
        return build_response(500, {"status": "error", "message": "Database write error"})

    # Nếu bị chặn spam -> trả về mã lỗi tương ứng (400 hoặc 429) và KHÔNG gửi SNS
    if eval_result["is_spam"]:
        return build_response(eval_result["status_code"], {
            "status": "blocked",
            "reason": eval_result["reason"],
            "score": eval_result["score"],
            "submissionId": submission_id,
            "message": "Yêu cầu bị từ chối bởi bộ lọc chống spam."
        })

    # Nếu hợp lệ -> Gửi thông báo qua Amazon SNS
    if sns_client is None:
        sns_client = sns

    email_subject = f"[Serverless Form] Liên hệ mới từ {name} ({form_id})"
    email_body = (
        f"Bạn nhận được một phản hồi hợp lệ mới từ hệ thống Serverless Form:\n\n"
        f"- Form ID: {form_id}\n"
        f"- Mã phản hồi: {submission_id}\n"
        f"- Thời gian (UTC): {created_at_iso}\n"
        f"- Họ tên: {name}\n"
        f"- Email: {email}\n"
        f"- Nội dung:\n{message}\n"
    )

    try:
        sns_client.publish(
            TopicArn=SNS_TOPIC_ARN,
            Subject=email_subject[:100],
            Message=email_body,
        )
    except ClientError as e:
        print(f"[WARN] SNS publish failed: {e}")

    return build_response(200, {
        "status": "accepted",
        "submissionId": submission_id,
        "message": "Gửi biểu mẫu thành công!"
    })
