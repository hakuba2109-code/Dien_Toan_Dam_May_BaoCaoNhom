# Script kiem thu End-to-End (E2E) cho Serverless Form Backend
$ErrorActionPreference = "Stop"

$baseUrl = "https://34aezojqp3.execute-api.us-east-1.amazonaws.com/prod"
$submitKey = "QvUaToNZOu8GJpihWWbVyrZEznrd7MM9DHJJrFkc"
$adminKey = Read-Host "Nhap FormAdminKey (x-api-key cho /admin)"
$logFile = "docs\evidence\week4\e2e_test_output.txt"
$testFormId = "e2e-week4-$(Get-Date -Format 'HHmmss')"

"=== BAO CAO KIEM THU END-TO-END (E2E) - $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') ===" | Out-File -FilePath $logFile -Encoding utf8
"Form ID test: $testFormId`n" | Out-File -FilePath $logFile -Append -Encoding utf8

function Invoke-PostForm($title, $payload) {
  $json = $payload | ConvertTo-Json
  try {
    $resp = Invoke-WebRequest -Uri "$baseUrl/submit" -Method Post `
      -Headers @{ "Content-Type"="application/json; charset=utf-8"; "x-api-key"=$submitKey } `
      -Body ([System.Text.Encoding]::UTF8.GetBytes($json)) -UseBasicParsing
    $line = "[$title] -> HTTP $([int]$resp.StatusCode) | $($resp.Content)"
  } catch {
    $status = if ($_.Exception.Response) { [int]$_.Exception.Response.StatusCode.value__ } else { "ERR" }
    $errBody = $_.ErrorDetails.Message
    if (-not $errBody -and $_.Exception.Response) {
      $reader = New-Object System.IO.StreamReader($_.Exception.Response.GetResponseStream())
      $errBody = $reader.ReadToEnd()
    }
    $line = "[$title] -> HTTP $status | $errBody"
  }
  Write-Host $line
  $line | Out-File -FilePath $logFile -Append -Encoding utf8
}

$nowSec = [DateTimeOffset]::UtcNow.ToUnixTimeSeconds()

# 1. Valid submission
Invoke-PostForm "TEST 1 - VALID" @{
  formId = $testFormId; name = "E2E Valid User"; email = "e2e@example.com"
  message = "Kiem thu E2E hop le"; website = ""; website_hp = ""
  formLoadedAt = ($nowSec - 30); loadedAt = ($nowSec - 30); elapsedMs = 15000
}

# 2. Honeypot blocked
Invoke-PostForm "TEST 2 - HONEYPOT" @{
  formId = $testFormId; name = "Bot User"; email = "bot@example.com"
  message = "Spam bot"; website = "http://spam.com"; website_hp = "http://spam.com"
  formLoadedAt = ($nowSec - 30); loadedAt = ($nowSec - 30); elapsedMs = 15000
}

# 3. Time-trap blocked
Invoke-PostForm "TEST 3 - TIME_TRAP" @{
  formId = $testFormId; name = "Fast Bot"; email = "fast@example.com"
  message = "Gui qua nhanh"; website = ""; website_hp = ""
  formLoadedAt = $nowSec; loadedAt = $nowSec; elapsedMs = 100
}

# 4. Admin API read back
try {
  $adminResp = Invoke-WebRequest -Uri "$baseUrl/admin/submissions?formId=$testFormId" -Method Get `
    -Headers @{ "x-api-key"=$adminKey } -UseBasicParsing
  $line = "[TEST 4 - ADMIN GET] -> HTTP $([int]$adminResp.StatusCode) | $($adminResp.Content)"
} catch {
  $status = if ($_.Exception.Response) { [int]$_.Exception.Response.StatusCode.value__ } else { "ERR" }
  $line = "[TEST 4 - ADMIN GET] -> HTTP $status | $($_.ErrorDetails.Message)"
}
Write-Host $line
$line | Out-File -FilePath $logFile -Append -Encoding utf8

Write-Host "`nDa luu ket qua E2E tai: $logFile" -ForegroundColor Green
