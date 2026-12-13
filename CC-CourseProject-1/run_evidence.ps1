$ErrorActionPreference = "Stop"

if (!(Test-Path ".\bin\warp_reductions.exe")) {
    throw "Executable not found. Build the project first."
}

New-Item -ItemType Directory -Force -Path ".\results" | Out-Null
New-Item -ItemType Directory -Force -Path ".\report\evidence" | Out-Null

if (Test-Path ".\results\performance.csv") {
    Copy-Item ".\results\performance.csv" ".\results\performance_before_evidence.csv" -Force
    Remove-Item ".\results\performance.csv"
}

$tests = @(
    @(1024, 256),
    @(2048, 1024),
    @(4096, 4096)
)

$repeats = 5

foreach ($shape in $tests) {
    for ($run = 1; $run -le $repeats; $run++) {
        Write-Host "`n===== MATRIX $($shape[0]) x $($shape[1]) | RUN $run OF $repeats =====" -ForegroundColor Cyan

        & ".\bin\warp_reductions.exe" $shape[0] $shape[1]

        if ($LASTEXITCODE -ne 0) {
            throw "Benchmark failed."
        }
    }

    Write-Host "`nCOMPLETED: $($shape[0]) x $($shape[1]) — 5 RUNS" -ForegroundColor Green
    Read-Host "TAKE SCREENSHOT of this matrix results, then press ENTER for the next matrix"
}

Write-Host "`nALL 15 BENCHMARK RUNS COMPLETED SUCCESSFULLY" -ForegroundColor Green
Write-Host "CSV: results\performance.csv" -ForegroundColor Yellow

Read-Host "TAKE FINAL SCREENSHOT, then press ENTER to finish"
