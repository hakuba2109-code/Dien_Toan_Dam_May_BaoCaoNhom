# [AI-ASSISTED: Google Gemini - Gemini Pro] Khung xu ly GET /admin/submissions (scan/loc DynamoDB) va xuat CSV (/admin/export)
# [STUDENT-EDITED: Huynh Trieu Phu - 24110046] Chinh sua ten bien moi truong SUBMISSIONS_TABLE, cau hinh CORS headers va kiem thu 3/3 unit test.
import csv
import io
import json
import os
from decimal import Decimal
import boto3
from boto3.dynamodb.conditions import Key
from botocore.exceptions import ClientError

dynamodb = boto3.resource("dynamodb", region_name="us-east-1")
SUBMISSIONS_TABLE = os.environ.get("SUBMISSIONS_TABLE", "submissions")

CORS_HEADERS = {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Headers": "Content-Type,x-api-key",
    "Access-Control-Allow-Methods": "OPTIONS,GET",
}


class DecimalEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, Decimal):
            return int(obj) if obj % 1 == 0 else float(obj)
        return super().default(obj)


def build_json_response(status_code: int, body: dict) -> dict:
    headers = dict(CORS_HEADERS)
    headers["Content-Type"] = "application/json; charset=utf-8"
    return {
        "statusCode": status_code,
        "headers": headers,
        "body": json.dumps(body, ensure_ascii=False, cls=DecimalEncoder),
    }


def build_csv_response(rows: list, filename: str = "submissions_export.csv") -> dict:
    output = io.StringIO()
    # Thêm UTF-8 BOM để mở bằng Excel tiếng Việt không bị lỗi font
    output.write("\ufeff")
    fieldnames = [
        "formId", "id", "createdAt", "name", "email",
        "message", "status", "reason", "score", "ipHash", "userAgent"
    ]
    writer = csv.DictWriter(output, fieldnames=fieldnames, extrasaction="ignore")
    writer.writeheader()
    for row in rows:
        writer.writerow(row)

    headers = dict(CORS_HEADERS)
    headers["Content-Type"] = "text/csv; charset=utf-8"
    headers["Content-Disposition"] = f'attachment; filename="{filename}"'
    return {
        "statusCode": 200,
        "headers": headers,
        "body": output.getvalue(),
    }


def fetch_submissions(table, form_id: str = None, status_filter: str = "all") -> list:
    if form_id:
        resp = table.query(KeyConditionExpression=Key("formId").eq(form_id))
        items = resp.get("Items", [])
    else:
        resp = table.scan()
        items = resp.get("Items", [])
        while "LastEvaluatedKey" in resp:
            resp = table.scan(ExclusiveStartKey=resp["LastEvaluatedKey"])
            items.extend(resp.get("Items", []))

    # Lọc theo trạng thái (all | valid | spam)
    status_filter = (status_filter or "all").lower().strip()
    if status_filter in ("valid", "spam"):
        items = [it for it in items if str(it.get("status", "")).lower() == status_filter]

    # Sắp xếp mới nhất lên đầu
    items.sort(key=lambda x: x.get("createdAt", ""), reverse=True)
    return items


def lambda_handler(event, context, sub_table=None):
    http_method = event.get("httpMethod") or event.get("requestContext", {}).get("http", {}).get("method", "GET")
    if http_method == "OPTIONS":
        return build_json_response(200, {"message": "CORS preflight OK"})

    path = (event.get("path") or event.get("rawPath") or "/admin/submissions").lower()
    qs = event.get("queryStringParameters") or {}
    form_id = (qs.get("formId") or "").strip() or None
    status_filter = (qs.get("status") or "all").strip().lower()

    if sub_table is None:
        sub_table = dynamodb.Table(SUBMISSIONS_TABLE)

    try:
        items = fetch_submissions(sub_table, form_id=form_id, status_filter=status_filter)
    except ClientError as e:
        print(f"[ERROR] DynamoDB read failed: {e}")
        return build_json_response(500, {"status": "error", "message": "Database read error"})

    # Endpoint xuất CSV: GET /admin/export
    if path.endswith("/export"):
        return build_csv_response(items, filename="serverless_form_submissions.csv")

    # Tính toán thống kê nhanh cho trang Admin
    valid_count = sum(1 for it in items if it.get("status") == "valid")
    spam_count = sum(1 for it in items if it.get("status") == "spam")

    return build_json_response(200, {
        "status": "ok",
        "summary": {
            "total": len(items),
            "valid": valid_count,
            "spam": spam_count,
        },
        "items": items,
    })
