# WARP-LEVEL CUDA REDUCTIONS FOR SOFTMAX AND LAYERNORM

## Course Project: Implementation and Performance Analysis of Shared-Memory and Warp-Level CUDA Reductions

## Implementation and Performance Analysis of Shared-Memory and Warp-Level CUDA Reductions

**Application Domain:** GPU Computing and Deep Learning  
**Technology:** C++, CUDA C++, NVIDIA CUDA, Python, Matplotlib  
**Experiment:** Warp-Level CUDA Reductions for Softmax and LayerNorm
**Project Type:** CC Course Project

---

## 📑 Table of Contents

1. [Aim](#-aim)
2. [Problem Statement](#-problem-statement)
3. [Project Objectives](#-project-objectives)
4. [Technologies and Configuration](#-technologies-and-configuration)
5. [Architecture](#-architecture)
6. [Project Structure](#-project-structure)
7. [Checkpoint 1 – Study Softmax and LayerNorm](#-checkpoint-1--study-softmax-and-layernorm)
8. [Checkpoint 2 – Shared-Memory CUDA Implementation](#-checkpoint-2--shared-memory-cuda-implementation)
9. [Checkpoint 3 – Warp-Level CUDA Implementation](#-checkpoint-3--warp-level-cuda-implementation)
10. [Checkpoint 4 – CPU Reference and Accuracy Validation](#-checkpoint-4--cpu-reference-and-accuracy-validation)
11. [Checkpoint 5 – Performance Benchmarking](#-checkpoint-5--performance-benchmarking)
12. [Literature Survey](#-literature-survey)
13. [How the Literature Connects to Our Project](#-how-the-literature-connects-to-our-project)
14. [Execution](#-execution)
15. [Experimental Configuration](#-experimental-configuration)
16. [Performance Observation Table](#-performance-observation-table)
17. [Performance Graphs](#-performance-graphs)
18. [Results and Analysis](#-results-and-analysis)
19. [Demonstration Evidence](#-demonstration-evidence)
20. [Final Workflow](#-final-workflow)
21. [Conclusion](#-conclusion)
22. [References](#-references)
23. [Authors](#-authors)

---

# 🎯 Aim

To implement and compare shared-memory block reductions and warp-level shuffle reductions for Softmax and LayerNorm operations using CUDA, evaluate their execution time across different matrix sizes, validate numerical accuracy against CPU reference implementations, and analyze GPU performance.

---

# Problem Statement

Softmax and Layer Normalization are important operations used in deep learning and Transformer-based models. These operations involve reduction computations such as finding maximum values, calculating sums, and computing mean and variance.

On GPUs, the performance of these operations can be affected by memory access, thread communication, and synchronization overhead. Shared-memory-based reductions and warp-level shuffle operations provide different approaches to performing these computations.

Although existing research has explored efficient normalization algorithms, memory optimization, and hardware acceleration, a focused comparison of shared-memory and warp-level reduction techniques for both Softmax and LayerNorm across different input sizes is still needed within our project scope.

Therefore, this project aims to implement and compare shared-memory-based and warp-level CUDA reduction techniques for Softmax and LayerNorm. Their execution time and numerical accuracy are evaluated across different matrix dimensions to understand their performance benefits and limitations.

---

# Project Objectives

The main objectives of this project are:

1. To study the working principles of Softmax and Layer Normalization.
2. To understand shared-memory and warp-level reduction techniques in CUDA.
3. To implement basic shared-memory reduction kernels for Softmax and LayerNorm.
4. To implement warp-level reduction kernels using CUDA shuffle instructions.
5. To compare execution time across different input matrix sizes.
6. To validate GPU outputs against CPU reference implementations.
7. To analyze numerical accuracy and identify which technique performs better for different workloads.

---

# Technologies and Configuration

| Component | Technology / Configuration |
|---|---|
| Programming Language | C++ and CUDA C++ |
| GPU Programming | NVIDIA CUDA |
| Compiler | NVCC |
| Development Environment | Visual Studio Build Tools |
| Analysis Language | Python |
| Visualization | Matplotlib |
| GPU | NVIDIA GeForce RTX 5060 Ti |
| Compute Capability | 12.0 |
| Reduction Technique 1 | Shared-Memory Reduction |
| Reduction Technique 2 | Warp-Level Shuffle Reduction |
| CUDA Instruction | `__shfl_down_sync` |
| Operations | Softmax and LayerNorm |
| Matrix Sizes | 1024×256, 2048×1024, 4096×4096 |
| Benchmark Repetitions | 5 per matrix size |
| Total Benchmark Runs | 15 |

---

# Architecture

The project consists of CPU reference implementations and four GPU kernel implementations.

The GPU implementations are divided into two reduction approaches for each operation.

```text
                   INPUT MATRIX
                        |
                 +-------------+
                 |   CPU / GPU |
                 +-------------+
                        |
            +-----------+-----------+
            |                       |
            v                       v
      +-----------+           +-----------+
      |  SOFTMAX  |           | LAYERNORM |
      +-----------+           +-----------+
            |                       |
      +-----+-----+           +-----+-----+
      |           |           |           |
      v           v           v           v
   Shared      Warp       Shared      Warp
   Memory      Level      Memory      Level
   Reduction   Shuffle    Reduction   Shuffle
      |           |           |           |
      +-----------+-----------+-----------+
                        |
                        v
                GPU OUTPUT RESULTS
                        |
                        v
               CPU REFERENCE CHECK
                        |
                        v
                ACCURACY VALIDATION
                        |
                        v
                PERFORMANCE ANALYSIS
                        |
                        v
                RESULTS AND GRAPHS
```

## Implementation Responsibilities

### 1. Softmax

Softmax converts input values into normalized probability values.

The mathematical expression is:

\[
Softmax(x_i)=\frac{e^{x_i}}{\sum_j e^{x_j}}
\]

For numerical stability, the maximum input value is subtracted before exponentiation:

\[
Softmax(x_i)=
\frac{e^{x_i-\max(x)}}
{\sum_j e^{x_j-\max(x)}}
\]

The implementation involves:

- Finding the maximum value in each row.
- Calculating exponentials.
- Computing the row-wise sum.
- Normalizing the exponential values.

### 2. LayerNorm

Layer Normalization normalizes values using the mean and variance of each input row.

Mean:

\[
\mu=\frac{1}{N}\sum_{i=1}^{N}x_i
\]

Variance:

\[
\sigma^2=\frac{1}{N}\sum_{i=1}^{N}(x_i-\mu)^2
\]

Normalized output:

\[
y_i=\frac{x_i-\mu}{\sqrt{\sigma^2+\epsilon}}
\]

The implementation involves:

- Computing the row-wise mean.
- Computing the row-wise variance.
- Calculating the normalization factor.
- Producing normalized output values.

---

# Project Structure

```text
CC-CourseProject-1/
│
├── Literature-Review/
│
├── Screenshots/
│   ├── 01_Results_1024x256.png
│   ├── 02_Results_2048x1024.png
│   ├── 03_Results_4096x4096.png
│   ├── 04_Performance_CSV_Output.png
│   ├── 05_Matrix_1024x256_Run1.png
│   ├── 06_Matrix_1024x256_Run2.png
│   ├── 07_Matrix_1024x256_Run3.png
│   ├── 08_Matrix_2048x1024_Run1.png
│   ├── 09_Matrix_2048x1024_Run2.png
│   ├── 10_Matrix_2048x1024_Run3.png
│   ├── 11_Matrix_4096x4096_Run1.png
│   ├── 12_Matrix_4096x4096_Run2.png
│   ├── 13_Matrix_4096x4096_Run3.png
│   ├── 14_Kernal_Timings.png
│   ├── 15_LayerNorm_SharedMemory_vs_WarpLevel_Reduction.png.png
│   ├── 16_Reduction_Performance_Scaling.png
│   ├── 17_Softmax_SharedMemory_vs_WarpLevel_Reduction.png
│   ├── 18_Wrap_Reduction_Speedup.png
│   ├── 19_Max_error_table.png
│   ├── 20_CLI_Output_100x256.png
│   └── 21_CLI_Output_100x150.png
│
├── report/
├── results/
├── src/
├── README.md
├── build.ps1
├── generate_graphs.py
├── run.ps1
├── run_backup.ps1
└── run_evidence.ps1
```

*The structure above follows the repository layout shown for CC-CourseProject-1.*

---

# Checkpoint 1 – Study Softmax and LayerNorm

The first checkpoint focuses on understanding the mathematical operations and their importance in deep learning.

### Softmax

Softmax transforms a vector of values into normalized probabilities.

The output values lie between 0 and 1, and their sum for each row is approximately equal to 1.

### LayerNorm

LayerNorm normalizes input values using row-wise mean and variance.

It helps maintain stable activation distributions during neural network training.

### Reduction Operations

| Operation | Reduction |
|---|---|
| Softmax | Maximum |
| Softmax | Sum of exponentials |
| LayerNorm | Mean |
| LayerNorm | Variance |

These reductions form the foundation of the CUDA implementations.

---

# Checkpoint 2 – Shared-Memory CUDA Implementation

The second checkpoint implements basic CUDA reductions using shared memory.

Shared memory is a fast memory space available within a CUDA thread block. It allows threads in the same block to exchange intermediate results.

### Softmax Basic

The shared-memory Softmax implementation performs:

1. Loading input values.
2. Computing the maximum value.
3. Storing intermediate values in shared memory.
4. Performing reduction operations.
5. Computing exponential values.
6. Calculating the sum.
7. Normalizing the output.

### LayerNorm Basic

The shared-memory LayerNorm implementation performs:

1. Loading input values.
2. Computing the mean.
3. Storing intermediate values in shared memory.
4. Computing variance.
5. Calculating the normalization factor.
6. Producing normalized output.

The basic implementations serve as the baseline for performance comparison.

---

# Checkpoint 3 – Warp-Level CUDA Implementation

The third checkpoint implements warp-level reductions using CUDA shuffle instructions.

Warp-level shuffle operations allow threads within a warp to exchange register values directly.

The project uses:

```cpp
__shfl_down_sync()
```

### Softmax Warp-Level Implementation

The warp-level Softmax implementation performs:

1. Loading input values.
2. Computing the maximum using warp-level reduction.
3. Calculating exponential values.
4. Computing the sum using warp-level reduction.
5. Normalizing the output.

### LayerNorm Warp-Level Implementation

The warp-level LayerNorm implementation performs:

1. Loading input values.
2. Computing the mean using warp-level reduction.
3. Calculating squared differences.
4. Computing variance using warp-level reduction.
5. Producing normalized output.

The objective is to reduce communication overhead and improve execution efficiency where the workload benefits from warp-level operations.

---

# Checkpoint 4 – CPU Reference and Accuracy Validation

CPU implementations are used as reference implementations for Softmax and LayerNorm.

The outputs produced by the CUDA kernels are compared with the CPU reference outputs.

### Validation Metrics

| Metric | Purpose |
|---|---|
| Maximum Output Error | Measures the largest difference between GPU and CPU outputs |
| Softmax Row-Sum Error | Checks whether each output row sums approximately to 1 |
| Numerical Validation | Checks GPU output against CPU reference |

### Accuracy Validation Process

```text
          INPUT MATRIX
                |
         +------+------+
         |             |
         v             v
      CPU REF        CUDA GPU
         |             |
         v             v
     CPU OUTPUT     GPU OUTPUT
         |             |
         +------+------+
                |
                v
         COMPARE OUTPUTS
                |
                v
       CALCULATE MAX ERROR
                |
                v
        VALIDATION CHECK
```

The benchmark output displayed maximum output error and Softmax row-sum error as `0.000000` at six decimal places.

This indicates that the errors were below the displayed precision. It does not necessarily mean that the underlying floating-point errors were mathematically exactly zero.

---

# Checkpoint 5 – Performance Benchmarking

The fifth checkpoint evaluates the execution performance of the shared-memory and warp-level implementations.

Three different matrix sizes were tested:

```text
1024 × 256
2048 × 1024
4096 × 4096
```

Each configuration was executed five times.

The average execution time was calculated for:

- Softmax Basic
- Softmax Warp
- LayerNorm Basic
- LayerNorm Warp

The results were stored in:

```text
results/performance.csv
```

The benchmark was executed on the NVIDIA GeForce RTX 5060 Ti GPU.

---

# Literature Survey

The literature survey covers five research papers related to LayerNorm, Softmax optimization, memory-efficient GPU computation, and hardware acceleration.

### Paper 1 – Layer Normalization (2016)

**Authors:** Jimmy Lei Ba, Jamie Ryan Kiros, Geoffrey E. Hinton

This paper introduces Layer Normalization, which computes normalization statistics across the features of an individual training example.

**Contribution to the project:** Provides the mathematical foundation and working principles of LayerNorm.

### Paper 2 – Online Normalizer Calculation for Softmax (2018)

**Authors:** Maxim Milakov, Natalia Gimelshein

This paper introduces an online method for calculating normalization statistics using running maximum and normalization values.

**Contribution to the project:** Provides background on efficient Softmax calculations and parallel normalization.

### Paper 3 – Hardware-Oriented Algorithms for Softmax and Layer Normalization of Large Language Models (2024)

**Authors:** Wenjie Li, Dongxu Lyu, Gang Wang, Aokun Hu, Ningyi Xu, Guanghui He

This research investigates hardware-oriented approaches to improving Softmax and LayerNorm operations for large language models.

**Contribution to the project:** Demonstrates the importance of efficient implementations of Softmax and LayerNorm on hardware.

### Paper 4 – FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness (2022)

**Authors:** Tri Dao, Daniel Y. Fu, Stefano Ermon, Atri Rudra, Christopher Ré

This paper introduces an IO-aware attention algorithm using tiling and memory-hierarchy optimization. It also uses online Softmax calculations.

**Contribution to the project:** Explains the importance of memory hierarchy, tiling, and online Softmax in GPU performance.

### Paper 5 – Hardware Accelerator for Approximation-Based Softmax and Layer Normalization in Transformers (2025)

**Authors:** Raehyeong Kim, Dayoung Lee, Jinyeol Kim, Joungmin Park, Seung Eun Lee

This paper explores hardware acceleration for Softmax and LayerNorm using approximation-based methods.

**Contribution to the project:** Demonstrates hardware acceleration while considering numerical accuracy.

---

# How the Literature Connects to Our Project

The reviewed research provides the theoretical and technical foundation for developing our CUDA-based reduction implementations.

### Research → Project Development

| Research Paper | Connection to Our Project |
|---|---|
| Layer Normalization (2016) | Provides the foundational LayerNorm operation. |
| Online Normalizer Calculation (2018) | Establishes efficient Softmax and parallel normalization calculations. |
| Hardware-Oriented Algorithms (2024) | Demonstrates the importance of efficient Softmax and LayerNorm hardware. |
| FlashAttention (2022) | Shows the importance of memory hierarchy, tiling, and online Softmax in GPU performance. |
| Hardware Accelerator (2025) | Demonstrates acceleration of both operations while considering numerical accuracy. |
| **Our Project** | **Compares shared-memory and warp-level CUDA reductions using execution time and numerical accuracy.** |

### Research Gap

The reviewed papers explore normalization algorithms, memory optimization, and hardware acceleration. Our project focuses on a specific experimental comparison: shared-memory block reductions versus warp-level shuffle reductions for both Softmax and LayerNorm, using CUDA on the same GPU across multiple matrix sizes.

The comparison considers both execution time and numerical accuracy.

---

# ⚙️ Execution

## Step 1 – Navigate to Project Directory

Open PowerShell and navigate to the project folder.

```powershell
cd "C:\Users\User\Downloads\Warp_Level_CUDA_Reductions_9"
```

## Step 2 – Verify CUDA Compiler

```powershell
nvcc --version
```

## Step 3 – Verify GPU

```powershell
nvidia-smi
```

## Step 4 – Compile and Run the Project

Execute the benchmark script:

```powershell
powershell -ExecutionPolicy Bypass -File .\run.ps1
```

The script compiles and executes the CUDA implementations and performs the benchmark runs.

## Step 5 – View Performance Results

After execution, the benchmark results are saved in:

```text
results/performance.csv
```

## Step 6 – Analyze the Results

Use Python and Matplotlib to analyze the benchmark output and generate performance graphs.

---

# 📊 Experimental Configuration

| Parameter | Value |
|---|---|
| GPU | NVIDIA GeForce RTX 5060 Ti |
| Compute Capability | 12.0 |
| Operations | Softmax and LayerNorm |
| Reduction Methods | Shared Memory and Warp Shuffle |
| Matrix Size 1 | 1024 × 256 |
| Matrix Size 2 | 2048 × 1024 |
| Matrix Size 3 | 4096 × 4096 |
| Repetitions per Matrix | 5 |
| Total Successful Runs | 15 |
| Output File | `results/performance.csv` |

---

# 📈 Performance Observation Table

The following table shows the average execution time obtained from five benchmark runs for each matrix size.

**Execution Time (milliseconds)**

| Matrix Size | Softmax Basic | Softmax Warp | LayerNorm Basic | LayerNorm Warp |
|---|---:|---:|---:|---:|
| 1024 × 256 | 0.015039 | 0.010215 | 0.015567 | 0.010535 |
| 2048 × 1024 | 0.029547 | 0.020840 | 0.027079 | 0.018813 |
| 4096 × 4096 | 0.349717 | 0.349584 | 0.352969 | 0.353274 |

---

# 📊 Performance Graphs

The performance graphs illustrate the execution-time differences between shared-memory and warp-level reductions.

## 1. Kernel Timings

![Kernel Timings](Screenshots/14_Kernal_Timings.png)

## 2. LayerNorm Shared-Memory vs Warp-Level Reduction

![LayerNorm Comparison](Screenshots/15_LayerNorm_SharedMemory_vs_WarpLevel_Reduction.png.png)

## 3. Reduction Performance Scaling

![Reduction Performance Scaling](Screenshots/16_Reduction_Performance_Scaling.png)

## 4. Softmax Shared-Memory vs Warp-Level Reduction

![Softmax Comparison](Screenshots/17_Softmax_SharedMemory_vs_WarpLevel_Reduction.png)

## 5. Warp Reduction Speedup

![Warp Reduction Speedup](Screenshots/18_Wrap_Reduction_Speedup.png)

## 6. Maximum Error Table

![Maximum Error Table](Screenshots/19_Max_error_table.png)

---

# 🔍 Results and Analysis

### 1. Softmax Performance

The average execution times were:

```text
Matrix 1024 × 256
Basic → 0.015039 ms
Warp  → 0.010215 ms

Matrix 2048 × 1024
Basic → 0.029547 ms
Warp  → 0.020840 ms

Matrix 4096 × 4096
Basic → 0.349717 ms
Warp  → 0.349584 ms
```

Observations:

- Warp-level Softmax achieved lower execution time for the first two matrix sizes.
- For the largest matrix, both implementations showed nearly identical execution times.
- Warp-level Softmax was marginally faster for the largest matrix.

### 2. LayerNorm Performance

The average execution times were:

```text
Matrix 1024 × 256
Basic → 0.015567 ms
Warp  → 0.010535 ms

Matrix 2048 × 1024
Basic → 0.027079 ms
Warp  → 0.018813 ms

Matrix 4096 × 4096
Basic → 0.352969 ms
Warp  → 0.353274 ms
```

Observations:

- Warp-level LayerNorm achieved lower execution time for the first two matrix sizes.
- For the largest matrix, both implementations showed nearly identical performance.
- Shared-memory LayerNorm was marginally faster for the largest matrix.

### 3. Numerical Accuracy

The GPU outputs were compared against CPU reference implementations.

The benchmark displayed:

```text
Maximum Output Error → 0.000000
Softmax Row-Sum Error → 0.000000
```

These values are rounded to six decimal places.

The implementations passed the project's numerical validation checks.

### 4. Effect of Matrix Size

The experiment used three matrix sizes to understand how input dimensions affect performance.

- The smaller matrix showed an advantage for warp-level reductions.
- The medium matrix also showed improved execution time using warp-level reductions.
- For the largest matrix, the execution times were almost identical.

This indicates that reduction performance depends on workload size and GPU execution characteristics.

### 5. Overall Performance Analysis

From the experimental observations:

- Warp-level reductions performed better for Softmax and LayerNorm on smaller and medium-sized matrices.
- The performance difference became negligible for the largest matrix.
- Shared-memory and warp-level approaches both produced numerically validated outputs.
- Warp-level reductions can reduce execution time for suitable workloads.
- The best reduction strategy depends on the input matrix size and implementation characteristics.

---

# 🖼️ Demonstration Evidence

The following screenshots provide evidence of the implementation, benchmark execution, performance measurements, and numerical validation.

## A. Benchmark Results

### 01. Results – 1024 × 256

![Results 1024x256](Screenshots/01_Results_1024x256.png)

### 02. Results – 2048 × 1024

![Results 2048x1024](Screenshots/02_Results_2048x1024.png)

### 03. Results – 4096 × 4096

![Results 4096x4096](Screenshots/03_Results_4096x4096.png)

### 04. Performance CSV Output

![Performance CSV](Screenshots/04_Performance_CSV_Output.png)

---

## B. Individual Benchmark Runs

### Matrix 1024 × 256

![1024x256 Run 1](Screenshots/05_Matrix_1024x256_Run1.png)

![1024x256 Run 2](Screenshots/06_Matrix_1024x256_Run2.png)

![1024x256 Run 3](Screenshots/07_Matrix_1024x256_Run3.png)

### Matrix 2048 × 1024

![2048x1024 Run 1](Screenshots/08_Matrix_2048x1024_Run1.png)

![2048x1024 Run 2](Screenshots/09_Matrix_2048x1024_Run2.png)

![2048x1024 Run 3](Screenshots/10_Matrix_2048x1024_Run3.png)

### Matrix 4096 × 4096

![4096x4096 Run 1](Screenshots/11_Matrix_4096x4096_Run1.png)

![4096x4096 Run 2](Screenshots/12_Matrix_4096x4096_Run2.png)

![4096x4096 Run 3](Screenshots/13_Matrix_4096x4096_Run3.png)

---

## C. Performance Analysis Screenshots

### 14. Kernel Execution Timings

![Kernel Timings](Screenshots/14_Kernal_Timings.png)

### 15. LayerNorm Shared-Memory vs Warp-Level Reduction

![LayerNorm Comparison](Screenshots/15_LayerNorm_SharedMemory_vs_WarpLevel_Reduction.png.png)

### 16. Reduction Performance Scaling

![Reduction Performance Scaling](Screenshots/16_Reduction_Performance_Scaling.png)

### 17. Softmax Shared-Memory vs Warp-Level Reduction

![Softmax Comparison](Screenshots/17_Softmax_SharedMemory_vs_WarpLevel_Reduction.png)

### 18. Warp Reduction Speedup

![Warp Reduction Speedup](Screenshots/18_Wrap_Reduction_Speedup.png)

### 19. Maximum Error Table

![Maximum Error Table](Screenshots/19_Max_error_table.png)

---

## D. Command-Line Output Screenshots

### CLI Output – 100 × 256

![CLI Output 100x256](Screenshots/20_CLI_Output_100x256.png)

### CLI Output – 100 × 150

![CLI Output 100x150](Screenshots/21_CLI_Output_100x150.png)

---

# 🔄 Final Workflow

```text
STUDY SOFTMAX AND LAYERNORM
            ↓
REVIEW EXISTING RESEARCH
            ↓
UNDERSTAND CUDA REDUCTIONS
            ↓
IMPLEMENT SHARED-MEMORY KERNELS
            ↓
IMPLEMENT WARP-LEVEL KERNELS
            ↓
CREATE CPU REFERENCE
            ↓
VALIDATE NUMERICAL ACCURACY
            ↓
EXECUTE BENCHMARKS
            ↓
COLLECT PERFORMANCE RESULTS
            ↓
GENERATE PERFORMANCE GRAPHS
            ↓
COMPARE AND ANALYZE
            ↓
DOCUMENT RESULTS
```

---

# ✅ Conclusion

The project successfully implements and compares two CUDA reduction techniques: **shared-memory block reductions and warp-level shuffle reductions** for Softmax and LayerNorm operations.

The implementations were tested using three different matrix sizes on an NVIDIA GeForce RTX 5060 Ti GPU with compute capability 12.0.

The experimental results showed that:

- Warp-level Softmax achieved lower execution time for the smaller and medium-sized matrices.
- Warp-level LayerNorm also achieved lower execution time for the smaller and medium-sized matrices.
- Both approaches showed nearly identical performance for the largest matrix.
- GPU outputs passed the project's numerical validation checks.
- The performance of reduction techniques depends on workload size and GPU execution characteristics.

Thus, the experiment demonstrates how CUDA shared-memory and warp-level shuffle techniques can be implemented and evaluated for reduction-based deep learning operations.

---

# 📚 References

1. Jimmy Lei Ba, Jamie Ryan Kiros, Geoffrey E. Hinton, **Layer Normalization**, 2016.
2. Maxim Milakov and Natalia Gimelshein, **Online Normalizer Calculation for Softmax**, 2018.
3. Tri Dao et al., **FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness**, 2022.
4. Wenjie Li et al., **Hardware-Oriented Algorithms for Softmax and Layer Normalization of Large Language Models**, 2024.
5. Raehyeong Kim et al., **Hardware Accelerator for Approximation-Based Softmax and Layer Normalization in Transformers**, 2025.

---

# 👥 Authors

1. **Monika M. Bhandari**
2. **Krupa Akki**
3. **Srujana V. B.**
4. **Srujana Patil**
