# Script tu dong dong goi cac ham Lambda thanh file .zip
$ErrorActionPreference = "Stop"

Write-Host "=== DONG GOI SERVERLESS FORM LAMBDAS ===" -ForegroundColor Cyan

# Dong goi FormSubmitFunction
if (Test-Path "lambda\submit\lambda_function.py") {
  Compress-Archive -Path "lambda\submit\lambda_function.py" -DestinationPath "lambda\submit_lambda.zip" -Force
  Write-Host "[OK] Da tao lambda\submit_lambda.zip" -ForegroundColor Green
}

# Dong goi FormAdminFunction
if (Test-Path "lambda\admin\lambda_function.py") {
  Compress-Archive -Path "lambda\admin\lambda_function.py" -DestinationPath "lambda\admin_lambda.zip" -Force
  Write-Host "[OK] Da tao lambda\admin_lambda.zip" -ForegroundColor Green
}

Write-Host "Hoan tat dong goi!" -ForegroundColor Cyan
