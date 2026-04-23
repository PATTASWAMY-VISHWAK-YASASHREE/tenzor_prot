param(
    [Parameter(Mandatory = $true)]
    [string]$Owner,

    [Parameter(Mandatory = $true)]
    [string]$Repository,

    [string]$RulesetPath = '.github\rulesets\main-branch-protection.json',

    [switch]$DryRun
)

$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest

function Assert-CommandExists {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Name
    )

    if (-not (Get-Command $Name -ErrorAction SilentlyContinue)) {
        throw "Required command not found in PATH: $Name"
    }
}

function Resolve-RulesetFilePath {
    param(
        [Parameter(Mandatory = $true)]
        [string]$RepoRoot,

        [Parameter(Mandatory = $true)]
        [string]$PathValue
    )

    $candidatePath = if ([System.IO.Path]::IsPathRooted($PathValue)) {
        $PathValue
    }
    else {
        Join-Path $RepoRoot $PathValue
    }

    if (-not (Test-Path $candidatePath)) {
        throw "Ruleset file not found at: $candidatePath"
    }

    return (Resolve-Path $candidatePath).Path
}

$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$resolvedRulesetPath = Resolve-RulesetFilePath -RepoRoot $repoRoot -PathValue $RulesetPath

Assert-CommandExists -Name 'gh'

Write-Host 'Validating GitHub CLI authentication...'
& gh auth status | Out-Null

$apiHeaders = @(
    '--header', 'Accept: application/vnd.github+json',
    '--header', 'X-GitHub-Api-Version: 2022-11-28'
)

$rulesetObject = Get-Content -Path $resolvedRulesetPath -Raw | ConvertFrom-Json
$rulesetName = [string]$rulesetObject.name
if ([string]::IsNullOrWhiteSpace($rulesetName)) {
    throw "Ruleset JSON must include a non-empty 'name' field. File: $resolvedRulesetPath"
}

$tempInputFile = Join-Path $env:TEMP ("ruleset-{0}.json" -f ([guid]::NewGuid().ToString('N')))

try {
    $rulesetObject | ConvertTo-Json -Depth 100 | Set-Content -Path $tempInputFile -Encoding UTF8

    $rulesetsEndpoint = "repos/$Owner/$Repository/rulesets"
    $existingRulesets = (& gh api $rulesetsEndpoint @apiHeaders) | ConvertFrom-Json
    $existingRuleset = $existingRulesets | Where-Object { $_.name -eq $rulesetName } | Select-Object -First 1

    if ($DryRun) {
        if ($existingRuleset) {
            Write-Host "[DryRun] Would update ruleset '$rulesetName' (id=$($existingRuleset.id)) in $Owner/$Repository."
        }
        else {
            Write-Host "[DryRun] Would create ruleset '$rulesetName' in $Owner/$Repository."
        }

        return
    }

    if ($existingRuleset) {
        $updateEndpoint = "repos/$Owner/$Repository/rulesets/$($existingRuleset.id)"
        & gh api --method PUT $updateEndpoint @apiHeaders --input $tempInputFile | Out-Null
        Write-Host "Updated ruleset '$rulesetName' (id=$($existingRuleset.id)) in $Owner/$Repository."
    }
    else {
        & gh api --method POST $rulesetsEndpoint @apiHeaders --input $tempInputFile | Out-Null
        Write-Host "Created ruleset '$rulesetName' in $Owner/$Repository."
    }
}
finally {
    if (Test-Path $tempInputFile) {
        Remove-Item $tempInputFile -Force
    }
}
