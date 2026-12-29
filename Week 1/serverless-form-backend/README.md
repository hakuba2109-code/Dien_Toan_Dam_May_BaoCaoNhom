# Serverless Form Backend with Anti-Spam

Hệ thống tiếp nhận biểu mẫu tĩnh (Static Website Form) trên kiến trúc **AWS Serverless** tích hợp chống spam đa lớp (**Honeypot**, **Time-trap**, **Content Filtering**, **Rate Limiting**), thông báo qua **Amazon SNS**, trang quản trị **Admin Dashboard (S3)** và giám sát lỗi qua **CloudWatch Alarm**.

- **Sinh viên thực hiện (Cá nhân):** Huỳnh Triệu Phú — MSSV: `24110046`
- **Giảng viên hướng dẫn:** ThS. Huỳnh Xuân Phụng
- **Môi trường triển khai:** AWS Academy Learner Lab | Region: `us-east-1` | Account ID: `8517-2550-6606`
- **Repository:** `https://github.com/hakuba2109-code/Dien_Toan_Dam_May_BaoCaoNhom`

---

## 1. Sơ đồ kiến trúc hệ thống (Architecture Diagram)

```mermaid
flowchart LR
    User[Người dùng / Trình duyệt] -->|HTTPS POST + x-api-key| APIGW[API Gateway /prod/submit]
    Admin[Quản trị viên] -->|S3 Static Hosting| S3Admin[Admin Dashboard\nweb/admin/index.html]
    S3Admin -->|HTTPS GET + FormAdminKey| APIGWAdmin[API Gateway /prod/admin/*]

    APIGW --> LambdaSubmit[Lambda: FormSubmitFunction\nAnti-Spam đa lớp]
    APIGWAdmin --> LambdaAdmin[Lambda: FormAdminFunction\nList / Filter / Export CSV]

    LambdaSubmit -->|Kiểm tra & tăng counter TTL| DDBRate[(DynamoDB: rate_limit)]
    LambdaSubmit -->|Lưu bản ghi hợp lệ & spam| DDBSub[(DynamoDB: submissions)]
    LambdaSubmit -->|Gửi cảnh báo khi hợp lệ| SNS[Amazon SNS\nFormNotificationTopic]
    SNS --> Email[Email Quản trị viên]

    LambdaAdmin -->|Scan / Filter| DDBSub
    LambdaSubmit -.->|Errors >= 1 / 5m| CW[CloudWatch Alarm\nServerlessForm-SubmitErrors-Alarm]
    CW -.->|In alarm| SNS
```

## 2. Cấu trúc thư mục dự án

```text
serverless-form-backend/
├── docs/
│   ├── evidence/
│   │   ├── week1/                  # Ảnh minh chứng nền tảng AWS Tuần 1
│   │   ├── week2/                  # Ảnh minh chứng Lambda anti-spam & S3 Tuần 2
│   │   ├── week3/                  # Ảnh minh chứng Admin/CloudWatch + log 429 & SNS email
│   │   └── week4/
│   │       ├── aws_exports/        # File JSON export trực tiếp từ AWS CLI/CloudShell
│   │       ├── 1_dynamodb_cleaned.png
│   │       └── e2e_test_output.txt
│   ├── BAO_CAO_TUAN_3.md
│   └── BAO_CAO_TUAN_4.md
├── lambda/
│   ├── submit/lambda_function.py   # Xử lý POST /submit & lọc spam đa lớp
│   └── admin/lambda_function.py    # Xử lý GET /admin/submissions & /admin/export (CSV)
├── scripts/
│   ├── package_lambdas.ps1         # Script đóng gói zip cho 2 hàm Lambda
│   └── test_e2e.ps1                # Script kiểm thử End-to-End 4 kịch bản
├── tests/                          # Unit tests (Python)
└── web/
    ├── form/index.html             # Form liên hệ tĩnh (S3 Static Hosting)
    └── admin/index.html            # Admin Dashboard xem, lọc & xuất CSV
```
