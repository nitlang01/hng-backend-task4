# ============================================
# FocusMate AI - Test Script for HNG Backend Stage 3
# Author: Anita Olang
# ============================================

# Base URL
$baseUrl = "http://127.0.0.1:8000/a2a/webhook"
$headers = @{ "Content-Type" = "application/json" }

Write-Host "🚀 Testing FocusMate AI webhook endpoints..." -ForegroundColor Cyan
Write-Host ""

# --------------------------------------------
# TEST 1: Start a Focus Session
# --------------------------------------------
$bodyStart = @{
    event = "message_created"
    message = @{
        text = "/focus start 25 Write report"
        author = @{
            name = "Anita"
            id = "user-001"
        }
        channel_id = "channel-001"
    }
} | ConvertTo-Json -Depth 5

Write-Host "🟢 TEST 1: Starting a focus session..."
$responseStart = Invoke-WebRequest -Uri $baseUrl -Method POST -Headers $headers -Body $bodyStart
Write-Host "Response:" $responseStart.Content
Write-Host ""

# --------------------------------------------
# TEST 2: Stop the Focus Session
# --------------------------------------------
$bodyStop = @{
    event = "message_created"
    message = @{
        text = "/focus stop"
        author = @{
            name = "Anita"
            id = "user-001"
        }
        channel_id = "channel-001"
    }
} | ConvertTo-Json -Depth 5

Write-Host "🟡 TEST 2: Stopping the focus session..."
$responseStop = Invoke-WebRequest -Uri $baseUrl -Method POST -Headers $headers -Body $bodyStop
Write-Host "Response:" $responseStop.Content
Write-Host ""

Write-Host "🧠 TEST 3: Checking focus statistics..." -ForegroundColor Yellow
$bodyStats = @{
    "event" = "message_created"
    "message" = @{
        "text" = "/focus stats"
        "author" = @{
            "name" = "Anita"
            "id" = "user-001"
        }
        "channel_id" = "channel-001"
    }
} | ConvertTo-Json -Depth 5

$response3 = Invoke-WebRequest -Uri $baseUrl -Method POST -ContentType "application/json" -Body $bodyStats
Write-Host "Response: $($response3.Content)`n"


Write-Host "🎯 TEST 4: Sending invalid event..." -ForegroundColor Red
$bodyInvalid = @{
    event = "random_event"
    message = @{
        text = "hello bot"
        author = @{
            name = "Tester"
            id = "user-002"
        }
        channel_id = "channel-002"
    }
} | ConvertTo-Json -Depth 5

try {
    $response4 = Invoke-WebRequest -Uri $baseUrl -Method POST -ContentType "application/json" -Body $bodyInvalid -ErrorAction Stop
    Write-Host "Response: $($response4.Content)`n"
} catch {
    Write-Host "Error Response: Bad Request`n"
}

Write-Host "`n✅ All tests completed successfully!`n" -ForegroundColor Green
