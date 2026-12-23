# Checks Luau require() graph under src/ for circular dependencies.
param(
    [string]$SrcPath = "src"
)

if (-not (Test-Path $SrcPath)) {
    Write-Error "Source directory not found: $SrcPath"
    exit 1
}

$files = Get-ChildItem -Path $SrcPath -Recurse -Filter "*.luau"
$edges = @{}
foreach ($f in $files) {
    $name = $f.BaseName
    $edges[$name] = @()
    $content = Get-Content -Raw $f.FullName
    $pattern = 'require\([^\r\n]*WaitForChild\("([^"]+)"\)'
    $ms = [regex]::Matches($content, $pattern)
    foreach ($m in $ms) {
        $target = $m.Groups[1].Value
        if ($edges[$name] -notcontains $target) {
            $edges[$name] += $target
        }
    }
}

$serverDir = Join-Path $SrcPath "server"
if (Test-Path $serverDir) {
    Write-Output "=== SERVER REQUIRE EDGES ==="
    foreach ($f in (Get-ChildItem -Path $serverDir -Filter "*.luau" | Sort-Object Name)) {
        $n = $f.BaseName
        Write-Output ($n + " -> " + ($edges[$n] -join ", "))
    }
}

$visited = @{}
$stack = @{}
$cycles = New-Object System.Collections.ArrayList

function Dfs($u, $path) {
    $visited[$u] = $true
    $stack[$u] = $true
    if ($edges.ContainsKey($u)) {
        foreach ($v in $edges[$u]) {
            if (-not $visited[$v]) {
                Dfs $v ($path + @($v))
            } elseif ($stack[$v]) {
                $idx = [array]::IndexOf($path, $v)
                $cyc = ($path[$idx..($path.Length - 1)] + @($v)) -join " -> "
                [void]$cycles.Add($cyc)
            }
        }
    }
    $stack[$u] = $false
}

foreach ($k in ($edges.Keys | Sort-Object)) {
    if (-not $visited[$k]) {
        Dfs $k @($k)
    }
}

Write-Output ""
Write-Output "=== CYCLES DETECTED ==="
if ($cycles.Count -eq 0) {
    Write-Output "NONE"
    exit 0
} else {
    foreach ($c in $cycles) {
        Write-Output $c
    }
    exit 2
}
