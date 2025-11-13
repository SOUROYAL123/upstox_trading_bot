# ----------------------------------------
# WhatsApp AI Bot - Execute Workflow Script
# ----------------------------------------

# 1️⃣ Configuration
$baseUrl = "https://n8n-whatsapp-ai-yh03.onrender.com"    # Replace if your Render URL changes
$workflowFile = "C:\Users\user\Desktop\WhatsApp AI Bot - Fixed.json"
$apiUser = "admin"
$apiPass = "admin123"

# 2️⃣ Load workflow JSON
Write-Host "Loading workflow file..."
$json = Get-Content -Path $workflowFile -Raw

# 3️⃣ Encode credentials
$authHeader = "Basic " + [Convert]::ToBase64String([Text.Encoding]::ASCII.GetBytes("$apiUser`:$apiPass"))
$headers = @{
    "Authorization" = $authHeader
    "Content-Type"  = "application/json"
}

# 4️⃣ Try uploading workflow
Write-Host "Uploading workflow to n8n..."
try {
    $uploadResponse = Invoke-RestMethod -Uri "$baseUrl/rest/workflows" -Headers $headers -Method POST -Body $json
    $workflowId = $uploadResponse.id
    Write-Host "Workflow uploaded successfully: ID $workflowId"
} catch {
    Write-Warning "Upload failed. Using fallback workflow ID."
    $workflowId = "aZEQPmt4xKQwkSNi"   # ID from the JSON you provided
}

# 5️⃣ Simulate WhatsApp Message input
$sampleBody = @{
    "entry" = @(
        @{
            "changes" = @(
                @{
                    "value" = @{
                        "contacts" = @(@{ "profile" = @{ "name" = "Test User" }; "wa_id" = "919876543210" })
                        "messages" = @(@{ "from" = "919876543210"; "text" = @{ "body" = "Book a table for 2" } })
                    }
                }
            )
        }
    )
} | ConvertTo-Json -Depth 10

# 6️⃣ Execute workflow manually
Write-Host "Executing workflow..."
$body = @{
    "workflowId" = $workflowId
    "mode" = "manual"
    "inputData" = @(
        @{
            "json" = @{
                "body" = (ConvertFrom-Json $sampleBody)
            }
        }
    )
} | ConvertTo-Json -Depth 10

try {
    $response = Invoke-RestMethod -Uri "$baseUrl/rest/executions/run" -Headers $headers -Method POST -Body $body
    Write-Host "`n✅ Execution successful! Showing AI bot result:`n"
    $result = $response.data.resultData.runData."Send WhatsApp Reply"[0].data.main[0][0].json
    $result | ConvertTo-Json -Depth 5 | Write-Output
} catch {
    Write-Error "❌ Execution failed: $($_.Exception.Message)"
    if ($_.ErrorDetails) { Write-Error $_.ErrorDetails.Message }
}
