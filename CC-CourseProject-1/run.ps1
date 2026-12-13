$ErrorActionPreference = "Stop"

if (!(Test-Path "bin\warp_reductions.exe")) {
    Write-Host "Executable not found. Run build.ps1 first."
    exit 1
}

New-Item -ItemType Directory -Force -Path "results" | Out-Null

if (Test-Path "results\performance.csv") {
    Remove-Item "results\performance.csv"
}

$tests = @(
    @(1024, 256),
    @(2048, 1024),
    @(4096, 4096)
)

$repeats = 5

foreach ($shape in $tests) {
    for ($run = 1; $run -le $repeats; $run++) {

        Write-Host "`n===== Matrix: $($shape[0]) x $($shape[1]) | Run $run of $repeats =====" -ForegroundColor Cyan

        & ".\bin\warp_reductions.exe" $shape[0] $shape[1]

        if ($LASTEXITCODE -ne 0) {
            throw "Test failed for $($shape[0]) x $($shape[1]), run $run."
        }
    }
}

Write-Host "`nAll benchmark repetitions completed successfully." -ForegroundColor Green
Write-Host "Raw results saved in results\performance.csv"
