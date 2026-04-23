$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest

$repoRoot = Resolve-Path (Join-Path $PSScriptRoot '..')
$skillsBase = Join-Path $env:USERPROFILE '.agents\skills'

$requiredSkills = @(
    'context-map',
    'create-implementation-plan',
    'update-implementation-plan',
    'create-specification',
    'create-technical-spike',
    'create-architectural-decision-record',
    'create-github-action-workflow-specification',
    'cloud-design-patterns',
    'devops-rollout-plan',
    'agent-governance',
    'secret-scanning',
    'security-review',
    'threat-model-analyst',
    'codeql',
    'dependabot',
    'mcp-security-audit',
    'eval-driven-dev',
    'quality-playbook',
    'playwright-generate-test',
    'webapp-testing'
)

$requiredRepoFiles = @(
    '.github\copilot-instructions.md',
    '.github\instructions\official-skills-routing.instructions.md',
    'docs\skills\skills-usage-audit-plan.md',
    'docs\skills\official-copilot-skills-selection.md'
)

$failures = New-Object System.Collections.Generic.List[string]
$skillRows = New-Object System.Collections.Generic.List[object]
$fileRows = New-Object System.Collections.Generic.List[object]

foreach ($skill in $requiredSkills) {
    $skillPath = Join-Path $skillsBase $skill
    $exists = Test-Path $skillPath
    $skillRows.Add([pscustomobject]@{
            Skill  = $skill
            Exists = $exists
            Path   = $skillPath
        })

    if (-not $exists) {
        $failures.Add("Missing installed skill: $skill")
    }
}

foreach ($relativeFile in $requiredRepoFiles) {
    $absolutePath = Join-Path $repoRoot $relativeFile
    $exists = Test-Path $absolutePath
    $fileRows.Add([pscustomobject]@{
            File   = $relativeFile
            Exists = $exists
            Path   = $absolutePath
        })

    if (-not $exists) {
        $failures.Add("Missing repository routing/audit file: $relativeFile")
    }
}

$copilotInstructionsPath = Join-Path $repoRoot '.github\copilot-instructions.md'
$guardrailPath = Join-Path $repoRoot '.github\instructions\official-skills-routing.instructions.md'

if ((Test-Path $copilotInstructionsPath) -and (Test-Path $guardrailPath)) {
    $routingText = (Get-Content $copilotInstructionsPath -Raw) + "`n" + (Get-Content $guardrailPath -Raw)

    foreach ($skill in $requiredSkills) {
        if ($routingText.IndexOf($skill, [System.StringComparison]::OrdinalIgnoreCase) -lt 0) {
            $failures.Add("Skill not referenced in routing config: $skill")
        }
    }
}

Write-Host ''
Write-Host '=== Official Skill Installation Check ==='
$skillRows | Sort-Object Skill | Format-Table -AutoSize

Write-Host ''
Write-Host '=== Routing/Audit File Check ==='
$fileRows | Sort-Object File | Format-Table -AutoSize

if ($failures.Count -gt 0) {
    Write-Host ''
    Write-Host '❌ Skill routing verification failed:' -ForegroundColor Red
    foreach ($failure in $failures) {
        Write-Host " - $failure" -ForegroundColor Red
    }

    exit 1
}

Write-Host ''
Write-Host '✅ Skill routing verification passed.' -ForegroundColor Green
Write-Host ("Verified {0} skills and {1} repository routing/audit files." -f $requiredSkills.Count, $requiredRepoFiles.Count)
