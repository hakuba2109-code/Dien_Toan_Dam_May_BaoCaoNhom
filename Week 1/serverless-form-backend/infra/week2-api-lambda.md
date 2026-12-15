# Cấu hình triển khai AWS Tuần 2
- Region: us-east-1
- Account ID: 8517-2550-6606
- Lambda Function: FormSubmitFunction (Runtime: Python 3.12, Role: LabRole, Timeout: 10s)
- API Gateway (REST API): ServerlessFormAPI (ID: 34aezojqp3, Stage: prod)
- Endpoint: POST https://34aezojqp3.execute-api.us-east-1.amazonaws.com/prod/submit (API Key Required: true)
- Usage Plan: FormPublicUsagePlan (ID: y90lmf | Rate: 5 req/s, Burst: 10, Quota: 1000 req/day)
