# Static audit scanner for high-frequency Roblox Luau pitfalls.
param(
    [string]$SrcPath = "src"
)

if (-not (Test-Path $SrcPath)) {
    Write-Error "Source directory not found: $SrcPath"
    exit 1
}

$allLuau = Get-ChildItem -Path $SrcPath -Recurse -Filter "*.luau"
$serverLuau = $allLuau | Where-Object { $_.FullName -match "[\\/]server[\\/]" }

function Report-Matches($title, $files, $pattern, $excludePattern = $null) {
    Write-Output "=== $title ==="
    $hits = @()
    foreach ($f in $files) {
        $m = Select-String -Path $f.FullName -Pattern $pattern
        if ($excludePattern) {
            $m = $m | Where-Object { $_.Line -notmatch $excludePattern }
        }
        if ($m) { $hits += $m }
    }
    if ($hits.Count -eq 0) {
        Write-Output "NONE"
    } else {
        foreach ($h in $hits) {
            Write-Output ("{0}:{1}: {2}" -f $h.Filename, $h.LineNumber, $h.Line.Trim())
        }
    }
    Write-Output ""
}

Report-Matches "CameraType / CurrentCamera Writes (Verify Authorized Only)" $allLuau "CameraType\s*=|CurrentCamera\.CFrame\s*="
Report-Matches "ParticleEmitter Usage (Avoid Unless Approved)" $allLuau 'Instance\.new\("ParticleEmitter"\)'
Report-Matches "CFrame.lookAt Calls (Verify Zero-Length Vector Guard)" $allLuau 'CFrame\.lookAt\('
Report-Matches "Server-Side Highlight Creation (Check Visibility Leak)" $serverLuau 'Instance\.new\("Highlight"\)'
Report-Matches "Raw while true Loops (Ensure Wait & Lifecycle Guard)" $allLuau '^\s*while\s+true\s+do'
