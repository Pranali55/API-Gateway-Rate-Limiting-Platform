$headers = @{ "X-API-Key" = "demo-key-change-me" }
Invoke-RestMethod -Uri "http://127.0.0.1:8000/gateway/get" -Headers $headers
