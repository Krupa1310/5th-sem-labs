$ErrorActionPreference = "Stop"
New-Item -ItemType Directory -Force -Path "bin" | Out-Null
nvcc -O2 -std=c++17 -arch=sm_120 src\main.cu -o bin\warp_reductions.exe
if ($LASTEXITCODE -ne 0) { throw "CUDA compilation failed." }
Write-Host "Build successful: bin\warp_reductions.exe" -ForegroundColor Green
