# PGC-Experiment-6-Memory-Optimization-in-CUDA

## Experiment 6: Memory Optimization in CUDA

**Course:** Parallel and GPU Computing (PGC)  
**Experiment:** Memory Optimization in CUDA  
**Topics:** Memory coalescing, uncoalesced and coalesced matrix transpose, naive matrix multiplication, CUDA event timing  
**Language:** CUDA C/C++  
**Platform:** NVIDIA GPU with CUDA Toolkit (`nvcc`) or Google Colab GPU runtime  
**Duration:** 2 Hours

---

## Table of Contents

1. [Aim](#1-aim)
2. [Learning Outcomes](#2-learning-outcomes)
3. [Theory](#3-theory)
4. [Requirements](#4-requirements)
5. [Program Structure](#5-program-structure)
6. [CUDA Kernel Implementation](#6-cuda-kernel-implementation)
7. [Compilation and Execution](#7-compilation-and-execution)
8. [Expected Output](#8-expected-output)
9. [Observation and Results](#9-observation-and-results)
10. [Analysis and Discussion](#10-analysis-and-discussion)
11. [Execution Screenshots](#11-execution-screenshots)
12. [Troubleshooting](#12-troubleshooting)
13. [Viva Questions](#13-viva-questions)
14. [Conclusion](#14-conclusion)

## 1. Aim

To study how global-memory access patterns affect CUDA kernel performance by comparing uncoalesced and coalesced matrix transpose operations, executing naive matrix multiplication, and measuring GPU execution times.

## 2. Learning Outcomes

After completing this experiment, we should be able to:

- Explain memory coalescing and its importance for global-memory bandwidth.
- Write and launch two-dimensional CUDA kernels using `dim3` grids and blocks.
- Use shared memory to convert strided global-memory access into coalesced access.
- Measure kernel execution time using CUDA events.
- Calculate effective memory bandwidth in GB/s and floating-point performance in GFLOPS.
- Verify GPU results against CPU reference calculations.

## 3. Theory

### 3.1 Memory Coalescing

A GPU executes threads in groups of 32 called **warps**. When threads in a warp access neighbouring global-memory addresses, the hardware combines these accesses into a small number of memory transactions. This is called **memory coalescing**.

When threads access scattered addresses or addresses separated by a large stride, more memory transactions are required. This reduces effective memory bandwidth.

| Feature | Coalesced Access | Uncoalesced Access |
|---|---|---|
| Thread access pattern | Consecutive addresses | Strided or scattered addresses |
| Memory transactions | Fewer transactions | More transactions |
| Bandwidth utilization | Higher | Lower |
| Performance | Usually faster | Usually slower |

For a warp of 32 threads:
- Coalesced access: thread `i` accesses `base + i`.
- Uncoalesced access: thread `i` accesses `base + i × N`.

### 3.2 Matrix Transpose

Matrix transpose changes the rows of a matrix into columns. For an input matrix `in`:

```text
out[j][i] = in[i][j]
```

For a row-major matrix of size `N × N`, the element at row `r` and column `c` is stored at:

```text
index = r * N + c
```

**Uncoalesced transpose**
- Each CUDA thread copies one matrix element.
- Consecutive threads read consecutive elements from a row.
- Output writes are separated by a stride of `N`.
- These strided writes require more global-memory transactions.

**Coalesced transpose**
- A block loads a `32 × 32` tile into shared memory.
- Threads first perform coalesced global-memory reads.
- `__syncthreads()` ensures that the tile is fully loaded.
- The tile is written in transposed order using coalesced global-memory writes.
- The shared-memory array is declared as `tile[32][33]`. The extra column helps avoid shared-memory bank conflicts.

### 3.3 Naive Matrix Multiplication

Matrix multiplication calculates:

```text
C = A × B
C[i][j] = sum(A[i][k] * B[k][j])
```

In the naive CUDA implementation:
- One thread calculates one output element `C[row][col]`.
- Each thread executes a loop of `N` iterations.
- Every iteration reads one element from matrix `A` and one from matrix `B`.
- The same input values may be fetched repeatedly from global memory.
- Shared-memory data reuse is not implemented, so this is a baseline implementation.

### 3.4 Performance Calculations

| Metric | Formula |
|---|---|
| Effective transpose bandwidth | `(2 × N × N × 4 bytes) / time` |
| Matrix multiplication operations | `2 × N³` floating-point operations |
| Matrix multiplication performance | `(2 × N³) / time` |
| Transpose speedup | `Uncoalesced time / Coalesced time` |

Time must be converted to seconds when calculating bandwidth and GFLOPS.

## 4. Requirements

### Hardware
- Computer or lab machine with an NVIDIA GPU.
- Sufficient GPU memory for the selected matrix sizes.

### Software
- NVIDIA GPU driver.
- NVIDIA CUDA Toolkit.
- CUDA C/C++ compiler (`nvcc`).
- C/C++ development environment.
- Alternatively, Google Colab with a GPU runtime.

### Verify the Environment

Check the NVIDIA GPU and driver:

```bash
nvidia-smi
```

Check the CUDA compiler:

```bash
nvcc --version
```

For Google Colab, select **Runtime → Change runtime type → GPU**, then run `!nvidia-smi`.

## 5. Program Structure

The experiment uses one CUDA source file named `exp6.cu`.

```text
PGC-Experiment-6-Memory-Optimization-in-CUDA/
├── README.md
├── exp6.cu
└── screenshots/
    ├── 01_gpu_and_cuda_environment.png
    ├── 02_cuda_compilation.png
    ├── 03_matrix_transpose_results.png
    ├── 04_matrix_multiplication_results.png
    └── 05_final_execution_summary.png
```

| Part | Description |
|---|---|
| Part 1 | Header files, constants and CUDA error-checking macro |
| Part 2 | Uncoalesced and coalesced matrix transpose kernels |
| Part 3 | Naive matrix multiplication kernel |
| Part 4 | CUDA event timing and result-verification functions |
| Part 5 | Host code for memory allocation, kernel launches and result display |

## 6. CUDA Kernel Implementation

### 6.1 Constants

```cpp
#define TILE 32
#define BLK 16
```

- `TILE = 32` defines the transpose tile and block dimensions.
- `BLK = 16` defines the matrix multiplication block dimensions.

### 6.2 Uncoalesced Transpose Kernel

The uncoalesced kernel reads input elements row-wise but writes output elements with a stride of `N`.

```cpp
__global__ void transposeNaive(const float *in, float *out, int N)
{
    int x = blockIdx.x * TILE + threadIdx.x;
    int y = blockIdx.y * TILE + threadIdx.y;

    if (x < N && y < N)
        out[x * N + y] = in[y * N + x];
}
```

### 6.3 Coalesced Transpose Kernel

The coalesced kernel uses shared memory to perform the transpose while maintaining coalesced global-memory accesses.

```cpp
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

### 6.4 Naive Matrix Multiplication Kernel

Each thread computes one output element by accumulating the products of the corresponding row of `A` and column of `B`.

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

### 6.5 Timing and Verification

- CUDA events measure kernel execution time on the GPU.
- A warm-up kernel launch is performed before timing.
- Transpose kernels are repeated 20 times, and the average time is calculated.
- Naive matrix multiplication is repeated 5 times, and the average time is calculated.
- The transpose output is checked against the CPU input.
- Twenty randomly selected matrix multiplication output elements are checked against a CPU reference calculation.

## 7. Compilation and Execution

### Linux / WSL / Google Colab

Compile the CUDA program:

```bash
nvcc -O2 -o exp6 exp6.cu
```

Run using the default matrix sizes:

```bash
./exp6
```

Run with custom matrix sizes:

```bash
./exp6 2048 512
```

The first argument specifies the transpose matrix size, and the second specifies the matrix multiplication size.

### Windows

Compile from a suitable Visual Studio Developer Command Prompt:

```powershell
nvcc -O2 -o exp6.exe exp6.cu
```

Run:

```powershell
.\exp6.exe
```

If required, specify the GPU architecture using the appropriate `-arch=sm_XX` option supported by the installed CUDA Toolkit and GPU.

## 8. Expected Output

The following is an **illustrative sample output**, not a guaranteed result for every GPU.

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

Actual execution times and performance values depend on the GPU model, memory bandwidth, driver, CUDA version and system load.

## 9. Observation and Results

### 9.1 Main Observation Table

The table below is filled with the illustrative sample values shown in Section 8. Replace them with your own execution results if your GPU produces different values.

| Kernel | Matrix size (N) | Time (ms) | Bandwidth (GB/s) / GFLOPS | Result |
|---|---:|---:|---:|---|
| Transpose: uncoalesced | 4096 | 1.850 | 145.1 GB/s | PASS |
| Transpose: coalesced | 4096 | 0.720 | 372.8 GB/s | PASS |
| Naive matrix multiplication | 1024 | 3.900 | 550.6 GFLOPS | PASS |

### 9.2 Speedup Calculation

```text
Speedup = Uncoalesced transpose time / Coalesced transpose time
        = 1.850 / 0.720
        = 2.57x (approximately)
```

### 9.3 GPU Information

| Hardware detail | Illustrative sample value |
|---|---|
| GPU model | NVIDIA Tesla T4 |
| Compute capability | 7.5 |

### 9.4 Repeated-Run Record

The source material contains one illustrative sample measurement, not three separately measured runs. Therefore, repeated-run values are marked as not available rather than inventing measurements.

| Run | Uncoalesced transpose (ms) | Coalesced transpose (ms) | Naive matrix multiplication (ms) |
|---|---:|---:|---:|
| Sample value provided | 1.850 | 0.720 | 3.900 |
| Additional run 2 | Not measured | Not measured | Not measured |
| Additional run 3 | Not measured | Not measured | Not measured |

## 10. Analysis and Discussion

### Why is the coalesced transpose faster?

In the uncoalesced transpose, neighbouring threads write to addresses separated by `N` elements. This causes many separate global-memory transactions. The coalesced version uses shared memory to rearrange the tile, allowing both global-memory reads and writes to be contiguous.

### Why is padding used in shared memory?

The shared-memory tile is declared as `tile[32][33]` instead of `tile[32][32]`. The extra column helps avoid shared-memory bank conflicts when threads access the tile in transposed order.

### Why is naive matrix multiplication less efficient?

The naive kernel repeatedly reads matrix elements from global memory and does not reuse data through shared memory. Shared-memory tiling can reduce repeated global-memory accesses and improve performance.

### Why are CUDA events used for timing?

CUDA kernel launches are asynchronous with respect to the CPU. CUDA events measure execution time on the GPU. A warm-up launch and repeated measurements help reduce startup effects and timing noise.

## 11. Execution Screenshots

**Important:** GitHub displays screenshots only when the image files actually exist in the `screenshots` folder and the filenames match the links below. These are normal Markdown image links (do not add a backslash before the opening parenthesis).

## 11. Screenshots

### 11.4 Experimental Screenshots

The following screenshots show the execution and profiling results of the baseline and optimized GPU implementations.

#### 1. Baseline Execution

**Initial Baseline Run**

![Baseline Initial Run](screenshots/01_baseline_initial_run.png)

**Baseline Profiler Output**

![Baseline Profiler Output](screenshots/02_baseline_profiler_output.png)

**Baseline Perfetto Timeline**

![Baseline Perfetto Trace](screenshots/03_baseline_perfetto_trace.png)

#### 2. Optimized Execution

**Optimized Profiler Output**

![Optimized Profiler Output](screenshots/04_optimized_profiler_output.png)

**Optimized Perfetto Timeline**

![Optimized Perfetto Trace](screenshots/05_optimized_perfetto_trace.png)

#### 3. Comparison

The baseline screenshots show the original GPU execution and profiling behavior. The optimized screenshots show the execution after applying pinned memory, two CUDA streams, and double buffering.

The Perfetto timelines help visualize GPU kernel execution, data transfers, and overlapping operations.
**Screenshot filenames required:**

| Filename | What the screenshot should show |
|---|---|
| `01_gpu_and_cuda_environment.png` | `nvidia-smi` and `nvcc --version` output |
| `02_cuda_compilation.png` | Successful `nvcc` compilation command |
| `03_matrix_transpose_results.png` | Uncoalesced and coalesced transpose timings, bandwidth and PASS status |
| `04_matrix_multiplication_results.png` | Naive matrix multiplication timing, GFLOPS and PASS status |
| `05_final_execution_summary.png` | Complete program summary and final verification |

## 12. Troubleshooting

| Problem | Possible Cause / Solution |
|---|---|
| `nvcc: command not found` | CUDA Toolkit may not be installed or `nvcc` may not be in the PATH. |
| No CUDA-capable device detected | Check the NVIDIA driver and GPU using `nvidia-smi`. |
| Transpose result shows FAIL | Check index calculations, swapped block coordinates and boundary conditions. |
| Very small speedup | The matrix may be too small. Try a larger transpose size such as `4096`. |
| Out of memory | Reduce matrix sizes, for example `./exp6 2048 512`. |

## 13. Viva Questions

1. What is a warp in CUDA?
2. What is memory coalescing?
3. Why does uncoalesced memory access reduce performance?
4. Which operation is strided in the uncoalesced transpose?
5. Why is `__syncthreads()` required in the coalesced transpose?
6. What is a shared-memory bank conflict?
7. Why is the shared-memory tile declared as `[32][33]`?
8. Why are CUDA events used instead of only a CPU timer?
9. What does one thread calculate in the naive matrix multiplication kernel?
10. How can shared-memory tiling improve matrix multiplication?

## 14. Conclusion

This experiment demonstrates that global-memory access patterns have a significant effect on CUDA kernel performance. The uncoalesced transpose performs strided writes, while the coalesced transpose uses shared memory to achieve more efficient global-memory access. The experiment also demonstrates naive matrix multiplication, CUDA event-based timing and result verification. Overall, coalesced memory access improves memory efficiency, and shared-memory data reuse is an important direction for further CUDA optimization.

---

**Student:** Krupa Akki  
**Department:** Computer Science and Engineering (Artificial Intelligence)  
**Institution:** K.L.E. Technological University, Hubli
