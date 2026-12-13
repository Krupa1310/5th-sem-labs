# WARP-LEVEL CUDA REDUCTIONS FOR SOFTMAX AND LAYERNORM

## LAB EVALUATION EXPERIMENT

### Implementation and Performance Analysis of Shared-Memory and Warp-Level CUDA Reductions

**Application Domain:** GPU Computing and Deep Learning  
**Technology:** C++, CUDA C++, NVIDIA CUDA, Python, Matplotlib  
**GPU:** NVIDIA GeForce RTX 5060 Ti  
**Compute Capability:** 12.0

---

## 1. Project Overview

This project focuses on implementing and comparing two GPU reduction approaches for the Softmax and LayerNorm operations:

1. Shared-Memory Block-Level Reduction
2. Warp-Level Reduction using CUDA Shuffle Instructions

Softmax and LayerNorm are important operations used in deep learning and Transformer architectures. Their performance directly affects the computational efficiency of neural networks.

Traditional shared-memory reductions require synchronization between threads and shared-memory access. Warp-level reductions use CUDA shuffle instructions to exchange values directly between threads within a warp, reducing shared-memory usage and synchronization overhead.

This project implements both approaches and evaluates their performance across different matrix sizes.

## 2. Problem Statement

Softmax and LayerNorm are computationally important operations in deep learning models. Their reduction operations involve calculating values such as maximum, sum, mean, and variance.

Traditional shared-memory reduction techniques require shared-memory allocation and thread synchronization, which can introduce additional overhead.

The objective of this project is to implement optimized warp-level reductions using CUDA shuffle instructions and compare their execution time and numerical accuracy against conventional shared-memory reduction implementations.

## 3. Objectives

- Implement Softmax using shared-memory reduction.
- Implement Softmax using warp-level reduction.
- Implement LayerNorm using shared-memory reduction.
- Implement LayerNorm using warp-level reduction.
- Use CUDA shuffle instructions such as `__shfl_down_sync`.
- Compare execution time across different matrix dimensions.
- Validate GPU results against CPU reference implementations.
- Analyze performance improvements and numerical accuracy.
- Generate performance graphs for experimental comparison.

## 4. Technologies and Tools Used

| Technology | Purpose |
|---|---|
| C++ | Core implementation |
| CUDA C++ | GPU kernel development |
| NVIDIA CUDA Toolkit | GPU programming environment |
| NVCC | CUDA compiler |
| Visual Studio Build Tools | C++ compilation |
| Python | Performance analysis |
| Matplotlib | Graph generation |
| CSV | Benchmark result storage |

## 5. Hardware Configuration

| Component | Specification |
|---|---|
| GPU | NVIDIA GeForce RTX 5060 Ti |
| Compute Capability | 12.0 |
| Programming Platform | NVIDIA CUDA |
| Compiler | NVCC |
| Operating Environment | Windows with PowerShell |

## 6. Algorithms Implemented

### 6.1 Softmax Using Shared-Memory Reduction

Softmax converts input values into normalized probabilities.

The mathematical representation is:

\[
Softmax(x_i)=\frac{e^{x_i}}{\sum_j e^{x_j}}
\]

The shared-memory implementation performs the reduction operations using shared memory and thread synchronization.

Main operations:

- Find the maximum value in each row.
- Subtract the maximum for numerical stability.
- Calculate exponential values.
- Compute the sum using shared-memory reduction.
- Normalize each element using the calculated sum.

### 6.2 Softmax Using Warp-Level Reduction

The warp-level implementation uses CUDA shuffle instructions to exchange values between threads within a warp.

The instruction `__shfl_down_sync` is used to perform reduction operations without relying entirely on shared memory.

Main operations:

- Calculate the maximum value using warp-level reduction.
- Apply numerical stabilization.
- Calculate exponential values.
- Perform sum reduction using warp shuffle operations.
- Normalize the output values.

### 6.3 LayerNorm Using Shared-Memory Reduction

Layer Normalization normalizes input values using their mean and variance.

The mathematical representation is:

\[
\mu=\frac{1}{N}\sum_{i=1}^{N}x_i
\]

\[
\sigma^2=\frac{1}{N}\sum_{i=1}^{N}(x_i-\mu)^2
\]

\[
y_i=\frac{x_i-\mu}{\sqrt{\sigma^2+\epsilon}}
\]

The shared-memory implementation calculates the mean and variance using shared-memory reduction and synchronization.

### 6.4 LayerNorm Using Warp-Level Reduction

The warp-level LayerNorm implementation uses CUDA shuffle instructions to perform reduction operations efficiently.

Main operations:

- Calculate the sum of input values.
- Compute the mean.
- Calculate squared differences from the mean.
- Compute variance.
- Normalize the input values using the calculated mean and variance.

## 7. Implementation Approach

The project follows these major stages:

1. Input matrix generation.
2. CPU reference implementation.
3. Shared-memory CUDA kernel implementation.
4. Warp-level CUDA kernel implementation.
5. GPU kernel execution.
6. Numerical accuracy validation.
7. Performance measurement.
8. CSV result generation.
9. Performance graph generation.
10. Comparative analysis.

## 8. Experimental Configuration

The implementations were tested using three different matrix sizes.

| Experiment | Matrix Size |
|---|---|
| Experiment 1 | 1024 × 256 |
| Experiment 2 | 2048 × 1024 |
| Experiment 3 | 4096 × 4096 |

Each configuration was executed five times.

**Total benchmark executions: 15**

The average execution time was calculated for both shared-memory and warp-level implementations.

## 9. Project Structure

```text
CC-CourseProject-1/
│
├── README.md
│
├── screenshots/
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
├── results/
│   └── performance.csv
│
├── CUDA source files
├── Python analysis files
└── run.ps1
```

*Note: The tree illustrates the README and evidence organization. Keep your actual source filenames and folders unchanged.*

## 10. Execution Instructions

### Step 1: Open the Project

Open the project folder in Visual Studio Code or PowerShell.

### Step 2: Verify CUDA Environment

Ensure that the NVIDIA CUDA Toolkit and NVCC compiler are available.

Check the compiler:

```powershell
nvcc --version
```

### Step 3: Execute the Project

Run the PowerShell script from the project directory:

```powershell
powershell -ExecutionPolicy Bypass -File .\run.ps1
```

### Step 4: View Benchmark Results

The benchmark results are saved in:

```text
results/performance.csv
```

### Step 5: View Performance Graphs

The Python analysis scripts generate graphs comparing shared-memory and warp-level implementations.

## 11. Performance Graphs

The following graphs illustrate the execution-time differences between shared-memory and warp-level reductions.

### 11.1 Kernel Timings

![Kernel Timings](./screenshots/14_Kernal_Timings.png)

### 11.2 LayerNorm Shared-Memory vs Warp-Level Reduction

![LayerNorm Comparison](./screenshots/15_LayerNorm_SharedMemory_vs_WarpLevel_Reduction.png.png)

### 11.3 Reduction Performance Scaling

![Reduction Performance Scaling](./screenshots/16_Reduction_Performance_Scaling.png)

### 11.4 Softmax Shared-Memory vs Warp-Level Reduction

![Softmax Comparison](./screenshots/17_Softmax_SharedMemory_vs_WarpLevel_Reduction.png)

### 11.5 Warp Reduction Speedup

![Warp Reduction Speedup](./screenshots/18_Wrap_Reduction_Speedup.png)

### 11.6 Maximum Error Table

![Maximum Error Table](./screenshots/19_Max_error_table.png)

---

## 12. Benchmark Results

The following table presents the average execution times obtained from the experiments.

### 12.1 Softmax Performance

| Matrix Size | Shared-Memory (ms) | Warp-Level (ms) |
|---|---:|---:|
| 1024 × 256 | 0.015039 | 0.010215 |
| 2048 × 1024 | 0.029547 | 0.020840 |
| 4096 × 4096 | 0.349717 | 0.349584 |

### 12.2 LayerNorm Performance

| Matrix Size | Shared-Memory (ms) | Warp-Level (ms) |
|---|---:|---:|
| 1024 × 256 | 0.015567 | 0.010535 |
| 2048 × 1024 | 0.027079 | 0.018813 |
| 4096 × 4096 | 0.352969 | 0.353274 |

## 13. Results and Analysis

### 13.1 Softmax Performance Analysis

Observations:

- Warp-level Softmax achieved lower execution time for the 1024 × 256 matrix.
- Warp-level Softmax also performed better for the 2048 × 1024 matrix.
- For the 4096 × 4096 matrix, both implementations showed nearly identical execution times.
- Warp-level Softmax was marginally faster for the largest matrix.

### 13.2 LayerNorm Performance Analysis

Observations:

- Warp-level LayerNorm achieved lower execution time for the 1024 × 256 matrix.
- Warp-level LayerNorm also performed better for the 2048 × 1024 matrix.
- For the 4096 × 4096 matrix, both implementations showed nearly identical performance.
- Shared-memory LayerNorm was marginally faster for the largest matrix.

### 13.3 Numerical Accuracy

The GPU outputs were compared against CPU reference implementations.

The benchmark displayed:

```text
Maximum Output Error  : 0.000000
Softmax Row-Sum Error : 0.000000
```

These values are rounded to six decimal places.

The implementations passed the project's numerical validation checks.

### 13.4 Effect of Matrix Size

The experiment used three matrix sizes to understand how input dimensions affect performance.

- The smaller matrix showed an advantage for warp-level reductions.
- The medium-sized matrix also showed improved execution time using warp-level reductions.
- For the largest matrix, execution times were almost identical.

This indicates that reduction performance depends on workload size and GPU execution characteristics.

### 13.5 Overall Performance Analysis

From the experimental observations:

- Warp-level reductions performed better for Softmax and LayerNorm on smaller and medium-sized matrices.
- The performance difference became negligible for the largest matrix.
- Both approaches produced numerically validated outputs.
- Warp-level reductions can reduce execution time for suitable workloads.
- The best reduction strategy depends on input matrix size and implementation characteristics.

---

## 14. Demonstration Evidence

The following screenshots provide evidence of the implementation, benchmark execution, performance measurements, and numerical validation.

### A. Benchmark Results

#### 01. Results – 1024 × 256

![Results 1024x256](./screenshots/01_Results_1024x256.png)

#### 02. Results – 2048 × 1024

![Results 2048x1024](./screenshots/02_Results_2048x1024.png)

#### 03. Results – 4096 × 4096

![Results 4096x4096](./screenshots/03_Results_4096x4096.png)

#### 04. Performance CSV Output

![Performance CSV Output](./screenshots/04_Performance_CSV_Output.png)

---

### B. Individual Benchmark Runs

#### Matrix 1024 × 256

**05. Run 1**

![1024x256 Run 1](./screenshots/05_Matrix_1024x256_Run1.png)

**06. Run 2**

![1024x256 Run 2](./screenshots/06_Matrix_1024x256_Run2.png)

**07. Run 3**

![1024x256 Run 3](./screenshots/07_Matrix_1024x256_Run3.png)

#### Matrix 2048 × 1024

**08. Run 1**

![2048x1024 Run 1](./screenshots/08_Matrix_2048x1024_Run1.png)

**09. Run 2**

![2048x1024 Run 2](./screenshots/09_Matrix_2048x1024_Run2.png)

**10. Run 3**

![2048x1024 Run 3](./screenshots/10_Matrix_2048x1024_Run3.png)

#### Matrix 4096 × 4096

**11. Run 1**

![4096x4096 Run 1](./screenshots/11_Matrix_4096x4096_Run1.png)

**12. Run 2**

![4096x4096 Run 2](./screenshots/12_Matrix_4096x4096_Run2.png)

**13. Run 3**

![4096x4096 Run 3](./screenshots/13_Matrix_4096x4096_Run3.png)

---

### C. Performance Analysis Screenshots

#### 14. Kernel Execution Timings

![Kernel Execution Timings](./screenshots/14_Kernal_Timings.png)

#### 15. LayerNorm Comparison

![LayerNorm Comparison](./screenshots/15_LayerNorm_SharedMemory_vs_WarpLevel_Reduction.png.png)

#### 16. Reduction Performance Scaling

![Reduction Performance Scaling](./screenshots/16_Reduction_Performance_Scaling.png)

#### 17. Softmax Comparison

![Softmax Comparison](./screenshots/17_Softmax_SharedMemory_vs_WarpLevel_Reduction.png)

#### 18. Warp Reduction Speedup

![Warp Reduction Speedup](./screenshots/18_Wrap_Reduction_Speedup.png)

#### 19. Maximum Error Table

![Maximum Error Table](./screenshots/19_Max_error_table.png)

---

### D. Additional Command-Line Execution Evidence

#### 20. CLI Output – 100 × 256

![CLI Output 100x256](./screenshots/20_CLI_Output_100x256.png)

#### 21. CLI Output – 100 × 150

![CLI Output 100x150](./screenshots/21_CLI_Output_100x150.png)

---

## 15. Literature Survey

The literature survey covers foundational research related to Layer Normalization, Softmax optimization, GPU computation, and efficient Transformer operations.

### Paper 1 — Layer Normalization (2016)

**Authors:** Jimmy Lei Ba, Jamie Ryan Kiros, Geoffrey E. Hinton  
**Publication:** 2016, arXiv preprint.

**Problem Addressed:** Batch Normalization depends on mini-batch statistics, making it less suitable for certain recurrent and sequential models.

**Contribution:** Introduced Layer Normalization, which normalizes activations across the features of an individual training example.

**Relevance:** Provides the mathematical foundation for the LayerNorm operation implemented in this project.

### Paper 2 — Online Normalizer Calculation for Softmax (2018)

**Authors:** Maxim Milakov and Natalia Gimelshein  
**Publication:** 2018, arXiv preprint.

**Problem Addressed:** Conventional Softmax calculations can require multiple passes over input data.

**Contribution:** Introduced an online normalizer calculation approach that improves the efficiency of Softmax computation.

**Relevance:** Helps explain optimization opportunities in Softmax reduction operations.

### Paper 3 — Hardware-Oriented Algorithms for Softmax and Layer Normalization of Large Language Models (2024)

**Authors:** Li et al.  
**Publication:** 2024.

**Problem Addressed:** Softmax and LayerNorm operations can create computational and memory-access overhead in large language models.

**Contribution:** Investigates hardware-oriented approaches for improving the execution efficiency of these operations.

**Relevance:** Supports the motivation for optimizing GPU reduction operations.

### Paper 4 — FlashAttention (2022)

**Authors:** Tri Dao et al.  
**Publication:** NeurIPS 2022.

**Problem Addressed:** Conventional attention computation can involve significant memory traffic between GPU memory levels.

**Contribution:** Introduced an IO-aware attention algorithm that reduces memory movement while maintaining exact attention computation.

**Relevance:** Demonstrates the importance of memory-efficient GPU algorithms in Transformer architectures.

### Paper 5 — Hardware Accelerator for Approximation-Based Softmax and Layer Normalization in Transformers (2025)

**Authors:** Kim et al.  
**Publication:** 2025.

**Problem Addressed:** Softmax and LayerNorm contribute to the computational requirements of Transformer models.

**Contribution:** Studies hardware acceleration approaches for these operations.

**Relevance:** Provides additional motivation for improving the efficiency of Softmax and LayerNorm.

---

## 16. Conclusion

This project successfully implemented and compared shared-memory and warp-level CUDA reduction techniques for Softmax and LayerNorm operations.

The experimental results demonstrated that warp-level reductions achieved lower execution times for smaller and medium-sized matrices. For the largest matrix, both approaches showed nearly identical performance.

The implementations were validated against CPU reference calculations, and the benchmark results were used to analyze numerical accuracy and execution time.

The project demonstrates how CUDA warp shuffle instructions can be used to optimize GPU reduction operations and improve computational efficiency for suitable workloads.

## 17. Future Enhancements

- Experiment with additional matrix dimensions.
- Evaluate performance on different NVIDIA GPU architectures.
- Explore different warp and block configurations.
- Investigate memory-access optimization techniques.
- Compare additional reduction algorithms.
- Integrate optimized kernels into larger deep learning workloads.

## 18. Team Members

| Sl. No. | Name |
|---|---|
| 1 | Monika M. Bhandari |
| 2 | Krupa Akki |
| 3 | Srujana V. B. |
| 4 | Srujana Patil |

---

**Project Domain:** GPU Computing and Deep Learning  
**Course:** Parallel and GPU Computing  
**Experiment:** Implementation and Performance Analysis of Shared-Memory and Warp-Level CUDA Reductions
