Param(
    [string]$ClientId = $env:GITHUB_APP_CLIENT_ID,
    [string]$EnvFilePath = "c:\Users\pvish\OneDrive - UCB-O365\Desktop\tenzor\.env",
    [switch]$PersistToEnv
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

if ([string]::IsNullOrWhiteSpace($ClientId)) {
    throw "Missing GitHub App Client ID. Pass -ClientId or set GITHUB_APP_CLIENT_ID in your environment/.env."
}

$deviceCodeUri = "https://github.com/login/device/code"
$accessTokenUri = "https://github.com/login/oauth/access_token"

function Convert-FormUrlEncodedToDictionary {
    param(
        [string]$Payload
    )

    $result = @{}
    if ([string]::IsNullOrWhiteSpace($Payload)) {
        return $result
    }

    foreach ($segment in ($Payload -split "&")) {
        if ([string]::IsNullOrWhiteSpace($segment)) {
            continue
        }

        $parts = $segment -split "=", 2
        $key = [uri]::UnescapeDataString($parts[0])
        $value = if ($parts.Count -gt 1) { [uri]::UnescapeDataString($parts[1]) } else { "" }

        if (-not [string]::IsNullOrWhiteSpace($key)) {
            $result[$key] = $value
        }
    }

    return $result
}

function Get-ApiField {
    param(
        [Parameter(Mandatory = $true)]
        $Response,

        [Parameter(Mandatory = $true)]
        [string]$FieldName
    )

    if ($null -eq $Response) {
        return $null
    }

    if ($Response -is [string]) {
        $parsed = Convert-FormUrlEncodedToDictionary -Payload $Response
        foreach ($key in $parsed.Keys) {
            if ([string]$key -ieq $FieldName) {
                return $parsed[$key]
            }
        }
        return $null
    }

    if ($Response -is [System.Collections.IDictionary]) {
        foreach ($key in $Response.Keys) {
            if ([string]$key -ieq $FieldName) {
                return $Response[$key]
            }
        }
        return $null
    }

    $property = $Response.PSObject.Properties | Where-Object { $_.Name -ieq $FieldName } | Select-Object -First 1
    if ($null -ne $property) {
        return $property.Value
    }

    return $null
}

function Get-IntValueOrDefault {
    param(
        $Value,
        [int]$DefaultValue
    )

    if ($null -eq $Value) {
        return $DefaultValue
    }

    $textValue = [string]$Value
    if ([string]::IsNullOrWhiteSpace($textValue)) {
        return $DefaultValue
    }

    $parsed = 0
    if ([int]::TryParse($textValue, [ref]$parsed)) {
        return $parsed
    }

    return $DefaultValue
}

Write-Host "Requesting device/user code for GitHub App client ID..." -ForegroundColor Cyan
$deviceResponse = Invoke-RestMethod -Method Post -Uri $deviceCodeUri -Headers @{ "Accept" = "application/json" } -Body @{ client_id = $ClientId }

$deviceCode = [string](Get-ApiField -Response $deviceResponse -FieldName "device_code")
$userCode = [string](Get-ApiField -Response $deviceResponse -FieldName "user_code")
$verificationUri = [string](Get-ApiField -Response $deviceResponse -FieldName "verification_uri")
$deviceErrorCode = [string](Get-ApiField -Response $deviceResponse -FieldName "error")
$deviceErrorDescription = [string](Get-ApiField -Response $deviceResponse -FieldName "error_description")

if (
    [string]::IsNullOrWhiteSpace($deviceCode) -or
    [string]::IsNullOrWhiteSpace($userCode) -or
    [string]::IsNullOrWhiteSpace($verificationUri)
) {
    if (-not [string]::IsNullOrWhiteSpace($deviceErrorCode)) {
        $suffix = if ([string]::IsNullOrWhiteSpace($deviceErrorDescription)) { "" } else { " ($deviceErrorDescription)" }
        throw "Device code request failed: $deviceErrorCode$suffix"
    }
    throw "Unexpected response from device code endpoint."
}

$expiresIn = Get-IntValueOrDefault -Value (Get-ApiField -Response $deviceResponse -FieldName "expires_in") -DefaultValue 900
$pollInterval = [Math]::Max((Get-IntValueOrDefault -Value (Get-ApiField -Response $deviceResponse -FieldName "interval") -DefaultValue 5), 5)
$deadline = (Get-Date).AddSeconds($expiresIn)

Write-Host "`nAuthorize this app in your browser:" -ForegroundColor Yellow
Write-Host "  URL : $verificationUri" -ForegroundColor Yellow
Write-Host "  Code: $userCode" -ForegroundColor Yellow
Write-Host "`nOpening browser..." -ForegroundColor Cyan
Start-Process $verificationUri | Out-Null

$accessToken = $null

while ((Get-Date) -lt $deadline) {
    Start-Sleep -Seconds $pollInterval

    $tokenResponse = Invoke-RestMethod -Method Post -Uri $accessTokenUri -Headers @{ "Accept" = "application/json" } -Body @{
        client_id  = $ClientId
        device_code = $deviceCode
        grant_type = "urn:ietf:params:oauth:grant-type:device_code"
    }

    $accessTokenCandidate = [string](Get-ApiField -Response $tokenResponse -FieldName "access_token")

    if (-not [string]::IsNullOrWhiteSpace($accessTokenCandidate)) {
        $accessToken = $accessTokenCandidate
        break
    }

    $errorCode = [string](Get-ApiField -Response $tokenResponse -FieldName "error")
    $errorDescription = [string](Get-ApiField -Response $tokenResponse -FieldName "error_description")

    if ($errorCode -eq "authorization_pending") {
        continue
    }

    if ($errorCode -eq "slow_down") {
        $pollInterval = [Math]::Min($pollInterval + 5, 300)
        continue
    }

    if ($errorCode -eq "expired_token" -or $errorCode -eq "bad_verification_code") {
        throw "Device code expired/invalid. Re-run this script to request a new code."
    }

    if ($errorCode -eq "device_flow_disabled") {
        throw "Device flow is disabled for this GitHub App. Enable it in app settings first."
    }

    if (-not [string]::IsNullOrWhiteSpace($errorCode)) {
        $suffix = if ([string]::IsNullOrWhiteSpace($errorDescription)) { "" } else { " ($errorDescription)" }
        throw "Device flow failed: $errorCode$suffix"
    }
}

if ([string]::IsNullOrWhiteSpace($accessToken)) {
    throw "Timed out waiting for authorization. Re-run the script."
}

Write-Host "`nSuccess: acquired GitHub user access token." -ForegroundColor Green
Write-Host "Token prefix: $($accessToken.Substring(0, [Math]::Min(8, $accessToken.Length)))..." -ForegroundColor Green

if ($PersistToEnv) {
    if (-not (Test-Path -LiteralPath $EnvFilePath)) {
        throw "Env file not found at: $EnvFilePath"
    }

    $content = Get-Content -LiteralPath $EnvFilePath -Raw
    $line = "COPILOT_GITHUB_TOKEN=$accessToken"

    if ($content -match "(?m)^COPILOT_GITHUB_TOKEN=.*$") {
        $updated = [regex]::Replace($content, "(?m)^COPILOT_GITHUB_TOKEN=.*$", $line)
    }
    else {
        $separator = if ($content.EndsWith("`r`n") -or $content.EndsWith("`n")) { "" } else { "`r`n" }
        $updated = "$content$separator$line`r`n"
    }

    Set-Content -LiteralPath $EnvFilePath -Value $updated -Encoding UTF8
    Write-Host "Updated $EnvFilePath with COPILOT_GITHUB_TOKEN." -ForegroundColor Green
}
else {
    Write-Host "Use -PersistToEnv to write token into .env automatically." -ForegroundColor Cyan
}
