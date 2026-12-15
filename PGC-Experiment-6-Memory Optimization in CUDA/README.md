# Experiment 6: Memory Optimization in CUDA

**Course:** Memory Systems and Synchronization  
**Experiment:** 6 – Memory Optimization in CUDA  
**Topics:** Coalesced vs. uncoalesced memory access, shared-memory transpose, naive matrix multiplication, and execution-time comparison  
**Platform:** NVIDIA GPU with CUDA Toolkit (`nvcc`) or Google Colab GPU runtime  
**Language:** CUDA C/C++

---
## Table of Contents

1. [Aim](#1-aim)
   - [Learning Outcomes](#learning-outcomes)
2. [Theory](#2-theory)
   - [Memory Coalescing](#21-memory-coalescing)
   - [Matrix Transpose](#22-matrix-transpose)
   - [Naive Matrix Multiplication](#23-naive-matrix-multiplication)
   - [Performance Formulas](#24-performance-formulas)
3. [Requirements and Setup](#3-requirements-and-setup)
   - [NVIDIA GPU on a PC](#option-a-nvidia-gpu-on-a-pc)
   - [Google Colab](#option-b-google-colab)
4. [Implementation Procedure](#4-implementation-procedure)
   - [Headers, Constants, and Error Checking](#step-1-headers-constants-and-error-checking)
   - [Transpose Kernels](#step-2-transpose-kernels)
   - [Naive Matrix-Multiplication Kernel](#step-3-naive-matrix-multiplication-kernel)
   - [Timing and Verification](#step-4-timing-and-verification)
   - [Main Program](#step-5-main-program)
   - [Compile](#step-6-compile)
   - [Run](#step-7-run)
5. [Sample Output](#5-sample-output)
6. [Observation Table](#6-observation-table)
7. [Analysis and Discussion](#7-analysis-and-discussion)
8. [Conclusion](#8-conclusion)
9. [Troubleshooting](#9-troubleshooting)
10. [Experimental Screenshots](#10-experimental-screenshots)
    - [GPU Information](#101-gpu-information)
    - [CUDA Compiler](#102-cuda-compiler)
    - [CUDA Source Code](#103-cuda-source-code)
    - [Execution Result 1](#104-execution-result-1)
    - [Execution Result 2](#105-execution-result-2)
    - [Execution Result 3](#106-execution-result-3)
11. [Author](#11-author)

## 1. Aim

To study how global-memory access patterns affect CUDA kernel performance by comparing an uncoalesced and a coalesced matrix transpose, executing naive matrix multiplication, and measuring GPU execution time.

### Learning Outcomes

- Explain memory coalescing and why it matters for global-memory bandwidth.
- Write and launch 2D CUDA kernels using `dim3` grids and blocks.
- Use shared memory to convert strided global-memory access into coalesced access.
- Measure kernel execution time using CUDA events.
- Calculate effective bandwidth (GB/s), GFLOPS, and speedup.
- Verify GPU results against a CPU reference.

## 2. Theory

### 2.1 Memory Coalescing

GPU threads execute in groups of 32 called **warps**. When threads in a warp access neighbouring global-memory addresses, the GPU combines those accesses into fewer memory transactions. This is called **coalesced access**.

When threads access scattered addresses or addresses separated by a large stride, more memory transactions are required. This reduces effective memory bandwidth.

| Feature | Coalesced access | Uncoalesced access |
|---|---|---|
| Thread access pattern | Neighbouring addresses | Scattered or strided addresses |
| Memory transactions | Fewer | More |
| Bandwidth utilization | Higher | Lower |

### 2.2 Matrix Transpose

Matrix transpose changes rows into columns.

```cpp
out[j][i] = in[i][j];
```

For a row-major matrix, element `(r, c)` is stored at index:

```cpp
r * N + c
```

- **Uncoalesced transpose:** Each thread copies one element. Reads are row-wise and coalesced, but writes are column-wise and separated by a stride of `N`.
- **Coalesced transpose:** A block loads a `32 × 32` tile into shared memory, synchronizes, and writes the tile in transposed order. Both global-memory reads and writes are coalesced.
- **Padding:** The shared-memory tile is declared as `tile[32][33]`. The extra column helps avoid shared-memory bank conflicts.

### 2.3 Naive Matrix Multiplication

For two `N × N` matrices:

\[
C = A \times B
\]

Each output element is calculated as:

\[
C[i][j] = \sum_{k=0}^{N-1} A[i][k] \times B[k][j]
\]

In the naive kernel, one thread computes one output element. It repeatedly reads values from global memory and does not reuse data through shared memory. This causes unnecessary global-memory traffic and limits performance.

### 2.4 Performance Formulas

| Metric | Formula |
|---|---|
| Effective transpose bandwidth | \(\frac{2 \times N \times N \times 4}{\text{time in seconds}}\) bytes/s |
| Matrix multiplication operations | \(2 \times N^3\) FLOPs |
| GFLOPS | \(\frac{2 \times N^3}{\text{time in seconds} \times 10^9}\) |
| Speedup | \(\frac{\text{Uncoalesced time}}{\text{Coalesced time}}\) |

The transpose bandwidth counts one read and one write for every 4-byte float.

## 3. Requirements and Setup

### Option A: NVIDIA GPU on a PC

- NVIDIA GPU and working NVIDIA driver.
- CUDA Toolkit installed.
- `nvcc` compiler available in the terminal.
- On Windows, Visual Studio C++ Build Tools may also be required.

Check the environment:

```bash
nvidia-smi
nvcc --version
```

### Option B: Google Colab

1. Open [Google Colab](https://colab.research.google.com/).
2. Select **Runtime → Change runtime type**.
3. Choose a GPU runtime and save.
4. Run the following command:

```bash
!nvidia-smi
```

5. Create the CUDA source file using `%%writefile exp6.cu`, then compile and run it.

## 4. Implementation Procedure

The experiment uses one CUDA source file named `exp6.cu`. The implementation contains the following parts.

### Step 1: Headers, Constants, and Error Checking

The program includes the CUDA runtime header and defines constants for the transpose and matrix-multiplication block sizes. A `CHECK` macro reports CUDA errors.

```cpp
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <cuda_runtime.h>

#define TILE 32
#define BLK 16

#define CHECK(call) do { \
    cudaError_t e = (call); \
    if (e != cudaSuccess) { \
        fprintf(stderr, "CUDA error: %s (%s:%d)\n", \
                cudaGetErrorString(e), __FILE__, __LINE__); \
        exit(1); \
    } \
} while (0)
```

### Step 2: Transpose Kernels

The first kernel performs an uncoalesced transpose. The second uses shared memory to improve global-memory access.

```cpp
// Uncoalesced transpose
__global__ void transposeNaive(const float *in, float *out, int N)
{
    int x = blockIdx.x * TILE + threadIdx.x;
    int y = blockIdx.y * TILE + threadIdx.y;

    if (x < N && y < N)
        out[x * N + y] = in[y * N + x];
}

// Coalesced transpose using shared memory
__global__ void transposeCoalesced(const float *in, float *out, int N)
{
    __shared__ float tile[TILE][TILE + 1];

    int x = blockIdx.x * TILE + threadIdx.x;
    int y = blockIdx.y * TILE + threadIdx.y;

    if (x < N && y < N)
        tile[threadIdx.y][threadIdx.x] = in[y * N + x];

    __syncthreads();

    x = blockIdx.y * TILE + threadIdx.x;
    y = blockIdx.x * TILE + threadIdx.y;

    if (x < N && y < N)
        out[y * N + x] = tile[threadIdx.x][threadIdx.y];
}
```

### Step 3: Naive Matrix-Multiplication Kernel

Each CUDA thread calculates one element of the output matrix `C`.

```cpp
__global__ void matMulNaive(const float *A, const float *B,
                            float *C, int N)
{
    int row = blockIdx.y * BLK + threadIdx.y;
    int col = blockIdx.x * BLK + threadIdx.x;

    if (row < N && col < N) {
        float sum = 0.0f;

        for (int k = 0; k < N; k++)
            sum += A[row * N + k] * B[k * N + col];

        C[row * N + col] = sum;
    }
}
```

### Step 4: Timing and Verification

CUDA kernel launches are asynchronous. CUDA events are therefore used to measure GPU execution time. A warm-up launch is performed before timing, and the measured execution is repeated to reduce timing variation.

The program also checks transpose results against the expected output and spot-checks matrix multiplication against a CPU reference.

### Step 5: Main Program

The `main()` function:

1. Reads matrix sizes or uses the default sizes.
2. Identifies the GPU.
3. Allocates host and device memory.
4. Copies input data to the GPU.
5. Launches and times both transpose kernels.
6. Verifies the transpose results.
7. Launches and times naive matrix multiplication.
8. Copies results back and checks correctness.
9. Prints execution time, bandwidth/GFLOPS, and PASS/FAIL status.

**Default matrix sizes:**

- Transpose: `N = 4096`
- Matrix multiplication: `N = 1024`

The complete source file is `exp6.cu` (also supplied as `exp6_cuda_memory.cu`, if provided with the lab files).

### Step 6: Compile

Linux / Google Colab:

```bash
nvcc -O2 -o exp6 exp6.cu
```

Windows Developer Command Prompt:

```bash
nvcc -O2 -o exp6.exe exp6.cu
```

If required, specify the GPU architecture using `-arch=sm_XX`, matching the installed GPU.

### Step 7: Run

Linux / Google Colab:

```bash
./exp6
```

Optional custom sizes:

```bash
./exp6 2048 512
```

Windows:

```bash
exp6.exe
```

Run the program at least three times and record the results. The first run may be slower because the GPU is initializing or warming up.

## 5. Sample Output

The following values are **illustrative sample values**, not guaranteed results. Actual execution time and performance depend on the GPU model, driver, clocks, and system configuration.

```text
GPU: Tesla T4 (compute capability 7.5)

=== PART A: Matrix transpose (N = 4096) ===
Uncoalesced : 1.850 ms | 145.1 GB/s | PASS
Coalesced   : 0.720 ms | 372.8 GB/s | PASS
Speedup (uncoalesced / coalesced) = 2.57x

=== PART B: Naive matrix multiplication (N = 1024) ===
Naive matmul: 3.900 ms | 550.6 GFLOPS | PASS

=== SUMMARY ===
Transpose uncoalesced : 1.850 ms
Transpose coalesced   : 0.720 ms
Naive matmul          : 3.900 ms
```

The expected pattern is that both transpose implementations pass correctness checks and the coalesced transpose is faster. Your measured values may differ.

## 6. Observation Table

Fill in this table using your own execution results.

| Kernel | Matrix size (N) | Time (ms) | Speedup | Bandwidth (GB/s) / GFLOPS | Result |
|---|---:|---:|---:|---:|---|
| Transpose – uncoalesced | 4096 | __________ | 1.0× (baseline) | __________ GB/s | PASS / FAIL |
| Transpose – coalesced | 4096 | __________ | __________ | __________ GB/s | PASS / FAIL |
| Naive matrix multiplication | 1024 | __________ | — | __________ GFLOPS | PASS / FAIL |

**Speedup of coalesced over uncoalesced transpose:** __________ ×

**GPU model used:** ______________________________

**Compute capability:** ___________________________

## 7. Analysis and Discussion

### Why does the coalesced transpose perform better?

In the uncoalesced transpose, neighbouring threads write to addresses separated by `N` elements. This causes more global-memory transactions. The coalesced implementation uses a shared-memory tile to rearrange the data, allowing both global-memory reads and writes to be contiguous.

### Why is padding used in shared memory?

The shared-memory tile uses `TILE + 1` columns. This padding helps prevent shared-memory bank conflicts when threads access the tile in transposed order.

### Why is naive matrix multiplication less efficient?

Each thread repeatedly reads matrix elements from global memory. The kernel does not reuse data through shared memory, resulting in high memory traffic. Shared-memory tiling can improve performance by reusing blocks of matrices `A` and `B`.

### Why are CUDA events used for timing?

Kernel launches are asynchronous with respect to the CPU. CUDA events measure elapsed time on the GPU and provide a suitable way to time GPU kernels. A warm-up launch and repeated measurements help reduce startup effects and timing noise.

## 8. Conclusion

This experiment demonstrates that global-memory access patterns have a significant effect on CUDA performance. The uncoalesced transpose performs strided writes, while the coalesced transpose uses shared memory to achieve more efficient global-memory access. The naive matrix-multiplication kernel also demonstrates the performance limitation caused by repeatedly accessing data from global memory without reuse.

## 9. Troubleshooting

| Problem | Likely cause / solution |
|---|---|
| `nvcc: command not found` | CUDA Toolkit is not installed or `nvcc` is not in the system PATH. |
| No CUDA-capable device detected | Check that an NVIDIA GPU and a working driver are available. On Colab, enable a GPU runtime. |
| Result shows `FAIL` | Check index calculations, swapped block coordinates, synchronization, and boundary checks. |
| Very small speedup | The matrix may be too small. Try a larger transpose size, such as `N = 4096`. |
| Out of memory | Reduce the matrix sizes, for example: `./exp6 2048 512`. |

## 10. Experimental Screenshots

The following screenshots document the GPU environment, CUDA compilation, source code, and execution results.

### 10.1 GPU Information

[View Screenshot 1 – GPU information](https://github.com/Krupa1310/5th-sem-labs/blob/main/PGC-Experiment-6-Memory%20Optimization%20in%20CUDA/screenshots/Screenshot%201%20%E2%80%93%20GPU%20information.png)

![Screenshot 1 – GPU information](https://github.com/Krupa1310/5th-sem-labs/raw/main/PGC-Experiment-6-Memory%20Optimization%20in%20CUDA/screenshots/Screenshot%201%20%E2%80%93%20GPU%20information.png)

### 10.2 CUDA Compiler

[View Screenshot 2 – CUDA compiler](https://github.com/Krupa1310/5th-sem-labs/blob/main/PGC-Experiment-6-Memory%20Optimization%20in%20CUDA/screenshots/Screenshot%202%20%E2%80%93%20CUDA%20compiler.png)

![Screenshot 2 – CUDA compiler](https://github.com/Krupa1310/5th-sem-labs/raw/main/PGC-Experiment-6-Memory%20Optimization%20in%20CUDA/screenshots/Screenshot%202%20%E2%80%93%20CUDA%20compiler.png)

### 10.3 CUDA Source Code

[View Screenshot 3 – CUDA source code](https://github.com/Krupa1310/5th-sem-labs/blob/main/PGC-Experiment-6-Memory%20Optimization%20in%20CUDA/screenshots/Screenshot%203%20%E2%80%93%20CUDA%20source%20code.png)

![Screenshot 3 – CUDA source code](https://github.com/Krupa1310/5th-sem-labs/raw/main/PGC-Experiment-6-Memory%20Optimization%20in%20CUDA/screenshots/Screenshot%203%20%E2%80%93%20CUDA%20source%20code.png)

### 10.4 Execution Result 1

[View Screenshot 4 – Execution Result 1](https://github.com/Krupa1310/5th-sem-labs/blob/main/PGC-Experiment-6-Memory%20Optimization%20in%20CUDA/screenshots/Screenshot%204%20%E2%80%93%20Execution%20Result%201.png)

![Screenshot 4 – Execution Result 1](https://github.com/Krupa1310/5th-sem-labs/raw/main/PGC-Experiment-6-Memory%20Optimization%20in%20CUDA/screenshots/Screenshot%204%20%E2%80%93%20Execution%20Result%201.png)

### 10.5 Execution Result 2

[View Screenshot 5 – Execution Result 2](https://github.com/Krupa1310/5th-sem-labs/blob/main/PGC-Experiment-6-Memory%20Optimization%20in%20CUDA/screenshots/Screenshot%205%20%E2%80%93%20Execution%20Result%202.png)

![Screenshot 5 – Execution Result 2](https://github.com/Krupa1310/5th-sem-labs/raw/main/PGC-Experiment-6-Memory%20Optimization%20in%20CUDA/screenshots/Screenshot%205%20%E2%80%93%20Execution%20Result%202.png)

### 11.6 Execution Result 3

[View Screenshot 6 – Execution Result 3](https://github.com/Krupa1310/5th-sem-labs/blob/main/PGC-Experiment-6-Memory%20Optimization%20in%20CUDA/screenshots/Screenshot%206%20%E2%80%93%20Execution%20Result%203.png)

![Screenshot 6 – Execution Result 3](https://github.com/Krupa1310/5th-sem-labs/raw/main/PGC-Experiment-6-Memory%20Optimization%20in%20CUDA/screenshots/Screenshot%206%20%E2%80%93%20Execution%20Result%203.png)

## 11. Author

**Name:** Krupa Akki  
**Branch:** CSE (AI)  
**Institution:** KLE Technological University, Hubballi
