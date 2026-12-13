$ErrorActionPreference = "Stop"
if (!(Test-Path "bin\warp_reductions.exe")) {
    Write-Host "Executable not found. Run .\build.ps1 first."
    exit 1
}
New-Item -ItemType Directory -Force -Path "results" | Out-Null
# Remove the previous CSV so each full run creates a fresh results table.
if (Test-Path "results\performance.csv") { Remove-Item "results\performance.csv" }
$tests = @(
    @(1024, 256),
    @(2048, 1024),
    @(4096, 4096)
)
foreach ($shape in $tests) {
    Write-Host "`n===== Testing $($shape[0]) rows x $($shape[1]) columns =====" -ForegroundColor Cyan
    & ".\bin\warp_reductions.exe" $shape[0] $shape[1]
    if ($LASTEXITCODE -ne 0) { throw "Test failed for $($shape[0]) x $($shape[1])." }
}
Write-Host "`nAll test cases completed. Results: results\performance.csv" -ForegroundColor Green
