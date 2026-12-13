# Warp-Level CUDA Reductions for Softmax and LayerNorm
# COURSE PROJECT

A Parallel and Distributed Computing course project implementing and comparing shared-memory and warp-level CUDA reductions for Softmax and Layer Normalization operations.

The project studies GPU reduction techniques, thread communication, synchronization overhead, numerical accuracy, and execution performance across different input matrix sizes.

The experiment implements and compares:

- Shared-memory CUDA reductions for Softmax and LayerNorm.
- Warp-level CUDA reductions using `__shfl_down_sync()`.
- CPU reference implementations for numerical validation.
- GPU performance benchmarking across three matrix sizes.
- Execution-time comparison using five benchmark repetitions.
- Performance graphs using Python and Matplotlib.

The experiment demonstrates how warp-level shuffle operations can reduce communication overhead and improve GPU performance for suitable workloads.

---

## Table of Contents

1. [Aim](#1-aim)
2. [Problem Statement](#2-problem-statement)
3. [Project Objectives](#3-project-objectives)
4. [Components and Configuration](#4-components-and-configuration)
5. [Theory](#5-theory)
   - [5.1 Softmax](#51-softmax)
   - [5.2 Layer Normalization](#52-layer-normalization)
   - [5.3 CUDA Shared Memory](#53-cuda-shared-memory)
   - [5.4 Warp-Level Reduction](#54-warp-level-reduction)
   - [5.5 CUDA Shuffle Instructions](#55-cuda-shuffle-instructions)
6. [System Architecture](#6-system-architecture)
7. [Project Structure](#7-project-structure)
8. [Installation and Environment Setup](#8-installation-and-environment-setup)
9. [Checkpoint 1 - Study Softmax and LayerNorm](#9-checkpoint-1---study-softmax-and-layernorm)
10. [Checkpoint 2 - Shared-Memory CUDA Implementation](#10-checkpoint-2---shared-memory-cuda-implementation)
11. [Checkpoint 3 - Warp-Level CUDA Implementation](#11-checkpoint-3---warp-level-cuda-implementation)
12. [Checkpoint 4 - CPU Reference and Accuracy Validation](#12-checkpoint-4---cpu-reference-and-accuracy-validation)
13. [Checkpoint 5 - Performance Benchmarking](#13-checkpoint-5---performance-benchmarking)
14. [Literature Survey](#14-literature-survey)
15. [Research Gap and Project Contribution](#15-research-gap-and-project-contribution)
16. [Execution Steps](#16-execution-steps)
17. [Experimental Configuration](#17-experimental-configuration)
18. [Performance Observation Table](#18-performance-observation-table)
19. [Experimental Graphs](#19-experimental-graphs)
20. [Execution Screenshots](#20-execution-screenshots)
21. [Observation and Comparison](#21-observation-and-comparison)
22. [Limitations](#22-limitations)
23. [Troubleshooting](#23-troubleshooting)
24. [Final Workflow](#24-final-workflow)
25. [Conclusion](#25-conclusion)
26. [References](#26-references)
27. [Authors](#27-authors)

---

## 1. Aim

To implement and compare shared-memory block reductions and warp-level shuffle reductions for Softmax and Layer Normalization operations using CUDA.

The project evaluates execution time, numerical accuracy, and GPU performance across different input matrix sizes to understand the benefits and limitations of different CUDA reduction techniques.

## 2. Problem Statement

Softmax and Layer Normalization are important mathematical operations used in deep learning and Transformer-based models.

These operations involve reduction computations such as finding maximum values, calculating sums, and computing mean and variance.

On GPUs, the performance of these operations depends on memory access, thread communication, synchronization, and reduction overhead.

Shared-memory-based reductions and warp-level shuffle operations provide different approaches to performing these computations.

Although existing research has explored efficient normalization algorithms, memory optimization, and hardware acceleration, a focused comparison of shared-memory and warp-level reduction techniques for both Softmax and LayerNorm across different input sizes is needed within our project scope.

Therefore, this project implements and compares shared-memory-based and warp-level CUDA reduction techniques for Softmax and LayerNorm. Their execution time and numerical accuracy are evaluated across multiple matrix dimensions to understand their performance benefits and limitations.

## 3. Project Objectives

The main objectives of this project are:

1. To study the working principles of Softmax and Layer Normalization.
2. To understand shared-memory and warp-level reduction techniques in CUDA.
3. To implement shared-memory reduction kernels for Softmax and LayerNorm.
4. To implement warp-level reduction kernels using CUDA shuffle instructions.
5. To compare execution time across different input matrix sizes.
6. To validate GPU outputs against CPU reference implementations.
7. To measure maximum output error and Softmax row-sum error.
8. To analyze numerical accuracy and identify which technique performs better for different workloads.
9. To generate performance graphs using Python and Matplotlib.
10. To understand the effect of GPU architecture and workload size on reduction performance.

## 4. Components and Configuration

### 4.1 Hardware Configuration

| Component | Configuration |
|---|---|
| GPU | NVIDIA GeForce RTX 5060 Ti |
| Compute Capability | 12.0 |
| GPU Programming Environment | NVIDIA CUDA |
| Development System | Windows |
| Processor Execution | GPU-based parallel computation |

### 4.2 Software Requirements

| Software / Tool | Purpose |
|---|---|
| Windows PowerShell | Project execution |
| Visual Studio Build Tools | C++ compilation support |
| NVIDIA CUDA Toolkit | GPU programming |
| NVCC | CUDA compiler |
| C++ | CPU reference implementation |
| CUDA C++ | GPU kernel implementation |
| Python 3 | Performance analysis |
| Matplotlib | Graph generation |
| CSV | Benchmark result storage |
| Git | Version control |
| GitHub | Project repository |

### 4.3 Compiler and Runtime Configuration

| Component | Version / Configuration |
|---|---|
| GPU | NVIDIA GeForce RTX 5060 Ti |
| Compute Capability | 12.0 |
| Compiler | NVCC |
| CUDA Language | CUDA C++ |
| Reduction Method 1 | Shared-Memory Reduction |
| Reduction Method 2 | Warp-Level Shuffle Reduction |
| CUDA Instruction | `__shfl_down_sync()` |
| Matrix Sizes | 1024×256, 2048×1024, 4096×4096 |
| Benchmark Repetitions | 5 per matrix size |
| Total Benchmark Runs | 15 |
| Output File | `results/performance.csv` |
| Graph Library | Matplotlib |

## 5. Theory

### 5.1 Softmax

Softmax is a mathematical function used in neural networks to convert input values into normalized probability values.

The output values lie between 0 and 1, and the sum of all values in each row is approximately equal to 1.

Mathematical expression:

\[
Softmax(x_i)=\frac{e^{x_i}}{\sum_j e^{x_j}}
\]

For numerical stability, the maximum input value is subtracted before exponentiation.

\[
Softmax(x_i)=
\frac{e^{x_i-\max(x)}}
{\sum_j e^{x_j-\max(x)}}
\]

The implementation involves:

1. Loading input values.
2. Finding the maximum value in each row.
3. Calculating exponential values.
4. Computing the sum of exponential values.
5. Normalizing each output value.

**Importance:** Softmax is commonly used in classification models and Transformer attention mechanisms.

### 5.2 Layer Normalization

Layer Normalization is a technique used to normalize input values using the mean and variance of individual input rows.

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

1. Loading input values.
2. Computing the row-wise mean.
3. Calculating the variance.
4. Computing the normalization factor.
5. Producing normalized output values.

**Importance:** LayerNorm helps maintain stable activation distributions during neural network training and inference.

### 5.3 CUDA Shared Memory

Shared memory is a fast memory space available within a CUDA thread block.

Threads belonging to the same block can access shared memory to exchange intermediate computation results.

In this project, shared memory is used for reduction operations such as:

- Finding maximum values.
- Computing sums.
- Calculating mean and variance.
- Sharing intermediate values between threads.

The shared-memory approach requires synchronization between threads using `__syncthreads()` when necessary.

### 5.4 Warp-Level Reduction

A warp is a group of 32 threads that execute together on an NVIDIA GPU.

Warp-level reduction uses communication between threads within a warp to perform reduction operations.

Instead of storing every intermediate value in shared memory, threads can exchange values directly through registers using shuffle instructions.

Advantages:

- Reduces shared-memory usage.
- Reduces synchronization overhead within a warp.
- Enables efficient parallel reduction.
- Can improve execution time for suitable workloads.

### 5.5 CUDA Shuffle Instructions

The project uses the CUDA shuffle instruction:

```cpp
__shfl_down_sync()
```

This instruction allows threads within a warp to exchange register values with other threads.

It is used to perform reduction operations such as:

- Maximum reduction.
- Sum reduction.
- Mean calculation.
- Variance calculation.

The warp-level implementation aims to reduce communication overhead compared with traditional shared-memory reductions.

---

## 6. System Architecture

### 6.1 Overall Project Architecture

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
        +----+----+             +----+----+
        |         |             |         |
        v         v             v         v
      Shared    Warp         Shared     Warp
      Memory    Level        Memory     Level
      Reduction Shuffle      Reduction  Shuffle
        |         |             |         |
        +---------+-------------+---------+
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
                    RESULTS AND
                       GRAPHS
```

### 6.2 Implementation Components

| Component | Description |
|---|---|
| CPU Reference | Calculates reference Softmax and LayerNorm outputs |
| Softmax Basic | Shared-memory CUDA reduction for Softmax |
| Softmax Warp | Warp-level shuffle reduction for Softmax |
| LayerNorm Basic | Shared-memory CUDA reduction for LayerNorm |
| LayerNorm Warp | Warp-level shuffle reduction for LayerNorm |
| Accuracy Validation | Compares GPU output with CPU reference |
| Benchmarking | Measures kernel execution time |
| Graph Generation | Visualizes performance comparisons |

### 6.3 Reduction Workflow

**Softmax workflow:**

```text
INPUT ROW
    |
    v
FIND MAXIMUM
    |
    v
SUBTRACT MAXIMUM
    |
    v
CALCULATE EXPONENTIALS
    |
    v
SUM EXPONENTIALS
    |
    v
NORMALIZE VALUES
    |
    v
SOFTMAX OUTPUT
```

**LayerNorm workflow:**

```text
INPUT ROW
    |
    v
CALCULATE MEAN
    |
    v
CALCULATE VARIANCE
    |
    v
COMPUTE NORMALIZATION FACTOR
    |
    v
NORMALIZE INPUT VALUES
    |
    v
LAYERNORM OUTPUT
```

---

## 7. Project Structure

The project repository is organized as follows:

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
│
├── results/
│   └── performance.csv
│
├── src/
│
├── README.md
├── build.ps1
├── generate_graphs.py
├── run.ps1
├── run_backup.ps1
└── run_evidence.ps1
```

*The structure follows the project repository organization. The source files are maintained inside the `src/` directory.*

---

## 8. Installation and Environment Setup

### 8.1 Windows and PowerShell

The project is executed using Windows PowerShell.

Open PowerShell and navigate to the project directory.

```powershell
cd "C:\Users\User\Downloads\Warp_Level_CUDA_Reductions_9"
```

### 8.2 CUDA Toolkit and NVCC

Verify the CUDA compiler installation:

```powershell
nvcc --version
```

The NVCC compiler is used to compile CUDA C++ programs.

### 8.3 NVIDIA GPU Verification

Check the available NVIDIA GPU:

```powershell
nvidia-smi
```

The project uses an NVIDIA GeForce RTX 5060 Ti GPU.

### 8.4 Python and Matplotlib

Verify Python:

```powershell
python --version
```

Verify Matplotlib:

```powershell
python -c "import matplotlib; print('Matplotlib installed')"
```

### 8.5 System Verification

The following commands verify the development environment:

| Command | Purpose |
|---|---|
| `nvcc --version` | Verify CUDA compiler |
| `nvidia-smi` | Verify NVIDIA GPU |
| `python --version` | Verify Python |
| `python -c "import matplotlib"` | Verify Matplotlib |

---

## 9. Checkpoint 1 - Study Softmax and LayerNorm

The first checkpoint focuses on understanding the mathematical operations and their importance in deep learning.

**Softmax**

- Converts input values into normalized probabilities.
- Uses maximum and sum reduction operations.
- Produces output values between 0 and 1.
- Each output row sums approximately to 1.

**LayerNorm**

- Normalizes input values using mean and variance.
- Performs row-wise reduction operations.
- Helps maintain stable activation distributions.

### Reduction Operations

| Operation | Reduction |
|---|---|
| Softmax | Maximum |
| Softmax | Sum of exponentials |
| LayerNorm | Mean |
| LayerNorm | Variance |

These reduction operations form the foundation of the CUDA implementations.

---

## 10. Checkpoint 2 - Shared-Memory CUDA Implementation

The second checkpoint implements basic CUDA reductions using shared memory.

Shared memory allows threads within the same CUDA thread block to exchange intermediate results.

### 10.1 Softmax Basic

The shared-memory Softmax implementation performs:

1. Loading input values.
2. Computing the maximum value.
3. Storing intermediate values in shared memory.
4. Performing maximum reduction.
5. Computing exponential values.
6. Calculating the sum.
7. Performing sum reduction.
8. Normalizing the output.

### 10.2 LayerNorm Basic

The shared-memory LayerNorm implementation performs:

1. Loading input values.
2. Computing the mean.
3. Storing intermediate values in shared memory.
4. Performing mean reduction.
5. Computing variance.
6. Calculating the normalization factor.
7. Producing normalized output.

### 10.3 Purpose

These implementations serve as the baseline for comparison with warp-level CUDA reductions.

---

## 11. Checkpoint 3 - Warp-Level CUDA Implementation

The third checkpoint implements warp-level reductions using CUDA shuffle instructions.

The project uses:

```cpp
__shfl_down_sync()
```

Warp-level shuffle operations allow threads within a warp to exchange register values directly.

### 11.1 Softmax Warp-Level Implementation

The warp-level Softmax implementation performs:

1. Loading input values.
2. Computing the maximum using warp-level reduction.
3. Calculating exponential values.
4. Computing the sum using warp-level reduction.
5. Normalizing the output.

### 11.2 LayerNorm Warp-Level Implementation

The warp-level LayerNorm implementation performs:

1. Loading input values.
2. Computing the mean using warp-level reduction.
3. Calculating squared differences.
4. Computing variance using warp-level reduction.
5. Producing normalized output.

### 11.3 Purpose

The objective is to reduce communication overhead and improve execution efficiency where the workload benefits from warp-level operations.

---

## 12. Checkpoint 4 - CPU Reference and Accuracy Validation

The fourth checkpoint focuses on numerical accuracy validation.

CPU implementations are used as reference implementations for Softmax and LayerNorm.

The outputs produced by the CUDA kernels are compared against the CPU reference outputs.

### 12.1 Validation Metrics

| Metric | Purpose |
|---|---|
| Maximum Output Error | Measures the largest difference between GPU and CPU outputs |
| Softmax Row-Sum Error | Checks whether each output row sums approximately to 1 |
| Numerical Validation | Checks GPU output against CPU reference |

### 12.2 Accuracy Validation Process

```text
             INPUT MATRIX
                   |
          +--------+--------+
          |                 |
          v                 v
       CPU REF           CUDA GPU
          |                 |
          v                 v
      CPU OUTPUT        GPU OUTPUT
          |                 |
          +--------+--------+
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

### 12.3 Validation Results

The benchmark output displayed:

```text
Maximum Output Error  -> 0.000000
Softmax Row-Sum Error -> 0.000000
```

These values are rounded to six decimal places.

This indicates that the errors were below the displayed precision. It does not necessarily mean that the underlying floating-point errors were mathematically exactly zero.

The implementations passed the project's numerical validation checks.

---

## 13. Checkpoint 5 - Performance Benchmarking

The fifth checkpoint evaluates the execution performance of shared-memory and warp-level implementations.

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

The benchmark results were stored in:

```text
results/performance.csv
```

The benchmark was executed on the NVIDIA GeForce RTX 5060 Ti GPU.

### 13.1 Benchmarking Parameters

| Parameter | Value |
|---|---|
| Number of matrix sizes | 3 |
| Repetitions per matrix | 5 |
| Total benchmark runs | 15 |
| GPU | NVIDIA GeForce RTX 5060 Ti |
| Output format | CSV |
| Performance metric | Average execution time |

---

## 14. Literature Survey

The literature survey covers five research papers related to LayerNorm, Softmax optimization, memory-efficient GPU computation, and hardware acceleration.

### Paper 1 - Layer Normalization (2016)

**Authors:** Jimmy Lei Ba, Jamie Ryan Kiros, Geoffrey E. Hinton

This paper introduces Layer Normalization, which computes normalization statistics across the features of an individual training example.

**Contribution to the project:** Provides the mathematical foundation and working principles of LayerNorm.

### Paper 2 - Online Normalizer Calculation for Softmax (2018)

**Authors:** Maxim Milakov, Natalia Gimelshein

This paper introduces an online method for calculating normalization statistics using running maximum and normalization values.

**Contribution to the project:** Provides background on efficient Softmax calculations and parallel normalization.

### Paper 3 - Hardware-Oriented Algorithms for Softmax and Layer Normalization of Large Language Models (2024)

**Authors:** Wenjie Li, Dongxu Lyu, Gang Wang, Aokun Hu, Ningyi Xu, Guanghui He

This research investigates hardware-oriented approaches to improving Softmax and LayerNorm operations for large language models.

**Contribution to the project:** Demonstrates the importance of efficient implementations of Softmax and LayerNorm on hardware.

### Paper 4 - FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness (2022)

**Authors:** Tri Dao, Daniel Y. Fu, Stefano Ermon, Atri Rudra, Christopher Ré

This paper introduces an IO-aware attention algorithm using tiling and memory-hierarchy optimization. It also uses online Softmax calculations.

**Contribution to the project:** Explains the importance of memory hierarchy, tiling, and online Softmax in GPU performance.

### Paper 5 - Hardware Accelerator for Approximation-Based Softmax and Layer Normalization in Transformers (2025)

**Authors:** Raehyeong Kim, Dayoung Lee, Jinyeol Kim, Joungmin Park, Seung Eun Lee

This paper explores hardware acceleration for Softmax and LayerNorm using approximation-based methods.

**Contribution to the project:** Demonstrates hardware acceleration while considering numerical accuracy.

---

## 15. Research Gap and Project Contribution

The reviewed research provides the theoretical and technical foundation for developing CUDA-based reduction implementations.

### 15.1 Research and Project Connection

| Research Paper | Connection to Our Project |
|---|---|
| Layer Normalization (2016) | Provides the foundational LayerNorm operation. |
| Online Normalizer Calculation (2018) | Establishes efficient Softmax and parallel normalization calculations. |
| Hardware-Oriented Algorithms (2024) | Demonstrates the importance of efficient Softmax and LayerNorm hardware. |
| FlashAttention (2022) | Shows the importance of memory hierarchy, tiling, and online Softmax in GPU performance. |
| Hardware Accelerator (2025) | Demonstrates acceleration of both operations while considering numerical accuracy. |
| **Our Project** | **Compares shared-memory and warp-level CUDA reductions using execution time and numerical accuracy.** |

### 15.2 Research Gap

The reviewed papers explore normalization algorithms, memory optimization, and hardware acceleration.

Our project focuses on a specific experimental comparison:

- Shared-memory block reductions versus warp-level shuffle reductions.
- Softmax and LayerNorm operations.
- Multiple input matrix sizes.
- GPU execution-time comparison.
- Numerical accuracy validation against CPU reference implementations.

The project provides a practical comparison of these CUDA reduction approaches on the same GPU architecture.

---

## 16. Execution Steps

The following commands summarize the complete project execution.

### Step 1 - Navigate to Project Directory

Open Windows PowerShell:

```powershell
cd "C:\Users\User\Downloads\Warp_Level_CUDA_Reductions_9"
```

### Step 2 - Verify CUDA Compiler

```powershell
nvcc --version
```

### Step 3 - Verify GPU

```powershell
nvidia-smi
```

### Step 4 - Build the Project

Execute the build script:

```powershell
powershell -ExecutionPolicy Bypass -File .\build.ps1
```

### Step 5 - Run the Project

Execute the benchmark script:

```powershell
powershell -ExecutionPolicy Bypass -File .\run.ps1
```

The script compiles and executes the CUDA implementations and performs the benchmark runs.

### Step 6 - View Performance Results

After execution, the benchmark results are saved in:

```text
results/performance.csv
```

### Step 7 - Generate Performance Graphs

Use Python and Matplotlib to analyze the benchmark output:

```powershell
python .\generate_graphs.py
```

### Step 8 - Execute Evidence Script

```powershell
powershell -ExecutionPolicy Bypass -File .\run_evidence.ps1
```

The generated results and screenshots can be used for project demonstration and documentation.

### Complete Execution Summary

| Step | Command | Purpose |
|---|---|---|
| 1 | `cd "C:\Users\User\Downloads\Warp_Level_CUDA_Reductions_9"` | Navigate to project |
| 2 | `nvcc --version` | Verify CUDA compiler |
| 3 | `nvidia-smi` | Verify GPU |
| 4 | `.\build.ps1` | Compile project |
| 5 | `.\run.ps1` | Execute benchmarks |
| 6 | View `results/performance.csv` | Check benchmark results |
| 7 | `python .\generate_graphs.py` | Generate graphs |
| 8 | `.\run_evidence.ps1` | Execute evidence script |

---

## 17. Experimental Configuration

The following configuration was used for the performance evaluation.

| Parameter | Value |
|---|---|
| GPU | NVIDIA GeForce RTX 5060 Ti |
| Compute Capability | 12.0 |
| Programming Language | CUDA C++ |
| Operations | Softmax and LayerNorm |
| Reduction Methods | Shared Memory and Warp Shuffle |
| Matrix Size 1 | 1024 × 256 |
| Matrix Size 2 | 2048 × 1024 |
| Matrix Size 3 | 4096 × 4096 |
| Repetitions per Matrix | 5 |
| Total Benchmark Runs | 15 |
| Accuracy Reference | CPU Implementation |
| Output File | `results/performance.csv` |
| Visualization | Python and Matplotlib |

---

## 18. Performance Observation Table

The following table shows the average execution time obtained from five benchmark runs for each matrix size.

**Execution Time (milliseconds)**

| Matrix Size | Softmax Basic | Softmax Warp | LayerNorm Basic | LayerNorm Warp |
|---|---:|---:|---:|---:|
| 1024 × 256 | 0.015039 | 0.010215 | 0.015567 | 0.010535 |
| 2048 × 1024 | 0.029547 | 0.020840 | 0.027079 | 0.018813 |
| 4096 × 4096 | 0.349717 | 0.349584 | 0.352969 | 0.353274 |

### 18.1 Softmax Comparison

| Matrix Size | Shared-Memory (ms) | Warp-Level (ms) | Better Performance |
|---|---:|---:|---|
| 1024 × 256 | 0.015039 | 0.010215 | Warp-Level |
| 2048 × 1024 | 0.029547 | 0.020840 | Warp-Level |
| 4096 × 4096 | 0.349717 | 0.349584 | Warp-Level (marginally) |

### 18.2 LayerNorm Comparison

| Matrix Size | Shared-Memory (ms) | Warp-Level (ms) | Better Performance |
|---|---:|---:|---|
| 1024 × 256 | 0.015567 | 0.010535 | Warp-Level |
| 2048 × 1024 | 0.027079 | 0.018813 | Warp-Level |
| 4096 × 4096 | 0.352969 | 0.353274 | Shared-Memory (marginally) |

### 18.3 Numerical Accuracy Results

| Validation Metric | Displayed Result |
|---|---:|
| Maximum Output Error | 0.000000 |
| Softmax Row-Sum Error | 0.000000 |

The values are displayed up to six decimal places.

---

## 19. Experimental Graphs

The performance graphs illustrate the execution-time differences between shared-memory and warp-level reductions.

### 19.1 Kernel Execution Timings

This graph compares the execution times of the implemented CUDA kernels.

![Kernel Timings](Screenshots/14_Kernal_Timings.png)

### 19.2 LayerNorm Shared-Memory vs Warp-Level Reduction

This graph compares the average execution time of shared-memory and warp-level LayerNorm implementations.

![LayerNorm Comparison](Screenshots/15_LayerNorm_SharedMemory_vs_WarpLevel_Reduction.png.png)

### 19.3 Reduction Performance Scaling

This graph illustrates how execution time changes with increasing matrix dimensions.

![Reduction Performance Scaling](Screenshots/16_Reduction_Performance_Scaling.png)

### 19.4 Softmax Shared-Memory vs Warp-Level Reduction

This graph compares the average execution time of shared-memory and warp-level Softmax implementations.

![Softmax Comparison](Screenshots/17_Softmax_SharedMemory_vs_WarpLevel_Reduction.png)

### 19.5 Warp Reduction Speedup

This graph illustrates the performance improvement obtained using warp-level reduction techniques.

![Warp Reduction Speedup](Screenshots/18_Wrap_Reduction_Speedup.png)

### 19.6 Maximum Error Table

This screenshot displays the numerical accuracy validation results.

![Maximum Error Table](Screenshots/19_Max_error_table.png)

---

## 20. Execution Screenshots

The following screenshots provide evidence of implementation, benchmark execution, performance measurements, and numerical validation.

### A. Benchmark Results

#### 01. Results - 1024 × 256

![Results 1024x256](Screenshots/01_Results_1024x256.png)

#### 02. Results - 2048 × 1024

![Results 2048x1024](Screenshots/02_Results_2048x1024.png)

#### 03. Results - 4096 × 4096

![Results 4096x4096](Screenshots/03_Results_4096x4096.png)

#### 04. Performance CSV Output

![Performance CSV](Screenshots/04_Performance_CSV_Output.png)

---

### B. Individual Benchmark Runs

#### Matrix 1024 × 256

**Run 1**

![1024x256 Run 1](Screenshots/05_Matrix_1024x256_Run1.png)

**Run 2**

![1024x256 Run 2](Screenshots/06_Matrix_1024x256_Run2.png)

**Run 3**

![1024x256 Run 3](Screenshots/07_Matrix_1024x256_Run3.png)

#### Matrix 2048 × 1024

**Run 1**

![2048x1024 Run 1](Screenshots/08_Matrix_2048x1024_Run1.png)

**Run 2**

![2048x1024 Run 2](Screenshots/09_Matrix_2048x1024_Run2.png)

**Run 3**

![2048x1024 Run 3](Screenshots/10_Matrix_2048x1024_Run3.png)

#### Matrix 4096 × 4096

**Run 1**

![4096x4096 Run 1](Screenshots/11_Matrix_4096x4096_Run1.png)

**Run 2**

![4096x4096 Run 2](Screenshots/12_Matrix_4096x4096_Run2.png)

**Run 3**

![4096x4096 Run 3](Screenshots/13_Matrix_4096x4096_Run3.png)

---

### C. Performance Analysis Screenshots

#### 14. Kernel Execution Timings

![Kernel Timings](Screenshots/14_Kernal_Timings.png)

#### 15. LayerNorm Comparison

![LayerNorm Comparison](Screenshots/15_LayerNorm_SharedMemory_vs_WarpLevel_Reduction.png.png)

#### 16. Reduction Performance Scaling

![Reduction Scaling](Screenshots/16_Reduction_Performance_Scaling.png)

#### 17. Softmax Comparison

![Softmax Comparison](Screenshots/17_Softmax_SharedMemory_vs_WarpLevel_Reduction.png)

#### 18. Warp Reduction Speedup

![Warp Speedup](Screenshots/18_Wrap_Reduction_Speedup.png)

#### 19. Maximum Error Table

![Maximum Error](Screenshots/19_Max_error_table.png)

---

### D. Command-Line Output Screenshots

#### CLI Output - 100 × 256

![CLI Output 100x256](Screenshots/20_CLI_Output_100x256.png)

#### CLI Output - 100 × 150

![CLI Output 100x150](Screenshots/21_CLI_Output_100x150.png)

---

## 21. Observation and Comparison

### 21.1 Overall Performance Comparison

| Case | Correctness | Performance Observation |
|---|---|---|
| Softmax Basic | Validated | Shared-memory baseline |
| Softmax Warp | Validated | Faster for all three tested sizes, marginally for the largest |
| LayerNorm Basic | Validated | Shared-memory baseline |
| LayerNorm Warp | Validated | Faster for smaller and medium matrices |
| CPU Reference | Reference | Used for numerical validation |

### 21.2 Important Observations

1. Softmax and LayerNorm require multiple reduction operations.
2. Shared memory allows threads within a block to exchange intermediate values.
3. Warp-level shuffle instructions enable direct register-level communication within a warp.
4. Warp-level Softmax achieved lower execution time for the smaller and medium-sized matrices.
5. Warp-level LayerNorm also achieved lower execution time for the smaller and medium-sized matrices.
6. For the largest matrix, both implementations showed nearly identical performance.
7. Shared-memory LayerNorm was marginally faster for the largest matrix.
8. GPU outputs passed the project's numerical validation checks.
9. Execution time increased as the matrix size increased.
10. The best reduction technique depends on workload size and GPU execution characteristics.

### 21.3 Performance Interpretation

For smaller and medium-sized matrices, warp-level reductions demonstrated lower execution times than shared-memory reductions.

For the largest matrix, the performance difference became negligible.

This indicates that warp-level reductions can improve performance for suitable workloads, but they do not guarantee better execution time for every input size.

The performance depends on factors such as memory access, thread communication, synchronization, and GPU architecture.

---

## 22. Limitations

The project has the following limitations:

- The experiment uses one GPU configuration: NVIDIA GeForce RTX 5060 Ti.
- Only three matrix dimensions were evaluated.
- The performance comparison is limited to shared-memory and warp-level reduction implementations.
- Execution times may vary due to GPU utilization and background processes.
- Floating-point operations can introduce small numerical differences.
- Warp-level shuffle communication is limited to threads participating in the same warp.
- Performance results may differ across GPU architectures.
- The experiment does not compare against all optimized libraries or production-level GPU kernels.

The results represent the performance observed under the tested experimental configuration.

---

## 23. Troubleshooting

| Problem | Solution |
|---|---|
| `nvcc: command not found` | Install the NVIDIA CUDA Toolkit and configure PATH. |
| `nvidia-smi` not recognized | Verify NVIDIA GPU drivers and installation. |
| CUDA compilation error | Verify CUDA source files and compiler configuration. |
| Visual Studio compiler error | Verify Visual Studio Build Tools and C++ build components. |
| Python not recognized | Install Python and configure PATH. |
| Matplotlib import error | Install Matplotlib using `pip install matplotlib`. |
| CSV file not generated | Verify benchmark execution and output directory. |
| Graphs not generated | Run `python .\generate_graphs.py`. |
| Unexpected execution time | Check GPU utilization and repeat the benchmark. |
| Numerical validation failure | Verify reduction calculations and floating-point precision. |

---

## 24. Final Workflow

The following workflow summarizes the complete project.

```text
       STUDY SOFTMAX AND LAYERNORM
                    |
                    v
          REVIEW EXISTING RESEARCH
                    |
                    v
          UNDERSTAND CUDA REDUCTIONS
                    |
                    v
       IMPLEMENT SHARED-MEMORY KERNELS
                    |
                    v
         IMPLEMENT WARP-LEVEL KERNELS
                    |
                    v
             CREATE CPU REFERENCE
                    |
                    v
          VALIDATE NUMERICAL ACCURACY
                    |
                    v
              EXECUTE BENCHMARKS
                    |
                    v
          COLLECT PERFORMANCE RESULTS
                    |
                    v
          GENERATE PERFORMANCE GRAPHS
                    |
                    v
            COMPARE AND ANALYZE
                    |
                    v
             DOCUMENT RESULTS
```

---

## 25. Conclusion

This project successfully implements and compares two CUDA reduction techniques: **shared-memory block reductions and warp-level shuffle reductions** for Softmax and LayerNorm operations.

The implementations were tested using three different matrix sizes on an NVIDIA GeForce RTX 5060 Ti GPU with compute capability 12.0.

The experimental results showed that:

- Warp-level Softmax achieved lower execution time for smaller and medium-sized matrices.
- Warp-level LayerNorm also achieved lower execution time for smaller and medium-sized matrices.
- Both approaches showed nearly identical performance for the largest matrix.
- GPU outputs passed the project's numerical validation checks.
- Warp-level shuffle operations can reduce communication overhead for suitable workloads.
- The performance of reduction techniques depends on workload size and GPU execution characteristics.

Thus, the experiment demonstrates how CUDA shared-memory and warp-level shuffle techniques can be implemented and evaluated for reduction-based deep learning operations.

Overall, the project provides practical understanding of GPU parallelism, CUDA memory hierarchy, thread communication, synchronization, reduction operations, and performance optimization.

---

## 26. References

1. Jimmy Lei Ba, Jamie Ryan Kiros, Geoffrey E. Hinton, **Layer Normalization**, 2016.
2. Maxim Milakov and Natalia Gimelshein, **Online Normalizer Calculation for Softmax**, 2018.
3. Tri Dao et al., **FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness**, 2022.
4. Wenjie Li et al., **Hardware-Oriented Algorithms for Softmax and Layer Normalization of Large Language Models**, 2024.
5. Raehyeong Kim et al., **Hardware Accelerator for Approximation-Based Softmax and Layer Normalization in Transformers**, 2025.
6. NVIDIA, **CUDA C++ Programming Guide**.
7. NVIDIA, **CUDA C++ Best Practices Guide**.

---

## 27. Authors

1. **Monika M. Bhandari**
2. **Krupa Akki**
3. **Srujana V. B.**
4. **Srujana Patil**

**Course:** Parallel and Distributed Computing

**Project Title:** Warp-Level CUDA Reductions for Softmax and LayerNorm

**Application Domain:** GPU Computing and Deep Learning

**Institution:** K.L.E. Technological University, Hubli

---

**Project Repository:** `CC-CourseProject-1`

**Technologies:** C++, CUDA C++, NVIDIA CUDA, Python, Matplotlib

---
