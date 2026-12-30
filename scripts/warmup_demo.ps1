<#
.SYNOPSIS
Pre-demo warm-up helper for TraceOps AI Cloud Run (keeps --min-instances 0 at $0/hr idle).
Hits /health only so metrics and Gemini Judge quota remain untouched.
#>
$url = "https://traceops-ai-engine-5l2wymqnga-el.a.run.app/health"
Write-Output "Warming up $url ..."
curl.exe -sS -w "`nHTTP %{http_code} | Time: %{time_total}s`n" $url
