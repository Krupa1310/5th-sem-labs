# Input-Distribution-Aware Numerical Stability Optimization for CUDA Softmax and LayerNorm

# COURSE PROJECT

A Parallel and Distributed Computing course project implementing and evaluating numerically stable CUDA algorithms for Softmax and Layer Normalization operations.

The project focuses on floating-point numerical stability, GPU parallel reduction techniques, warp-level communication, and partial-state combination.

Softmax and LayerNorm are important operations in Transformer-based neural networks. Both operations involve reduction computations and can experience numerical errors when implemented using naive floating-point formulas.

This project implements and studies:

- Numerically stable Softmax using maximum-shifted and online normalization techniques.
- Stable LayerNorm using Welford's online mean and variance algorithm.
- Warp-level CUDA reductions using `__shfl_down_sync()`.
- Shared-memory tree reduction for block-level state combination.
- Reusable reduction structures for Softmax and LayerNorm.
- CPU double-precision reference implementations for numerical validation.
- Numerical stability analysis using different input distributions.
- CUDA execution-time measurement using CUDA events.
- A desktop-based CUDA Numerical Stability Workbench using Python and PySide6.

The experiment demonstrates how stable partial-state representations and GPU reduction techniques can be used to maintain numerical accuracy while performing parallel Softmax and LayerNorm computations.

---
## Table of Contents

1. [Aim](#1-aim)
2. [Problem Statement](#2-problem-statement)
3. [Project Objectives](#3-project-objectives)
4. [Components and Configuration](#4-components-and-configuration)
5. [Theory](#5-theory)
6. [System Architecture](#6-system-architecture)
7. [Project Structure](#7-project-structure)
8. [Installation and Environment Setup](#8-installation-and-environment-setup)
9. [Checkpoint 1 - Study Softmax and LayerNorm](#9-checkpoint-1---study-softmax-and-layernorm)
10. [Checkpoint 2 - Stable Softmax Implementation](#10-checkpoint-2---stable-softmax-implementation)
11. [Checkpoint 3 - Stable LayerNorm Implementation](#11-checkpoint-3---stable-layernorm-implementation)
12. [Checkpoint 4 - CUDA Warp-Level Reduction](#12-checkpoint-4---cuda-warp-level-reduction)
13. [Checkpoint 5 - Unified Reduction Framework](#13-checkpoint-5---unified-reduction-framework)
14. [Checkpoint 6 - CPU Reference and Accuracy Validation](#14-checkpoint-6---cpu-reference-and-accuracy-validation)
15. [Literature Survey](#15-literature-survey)
16. [Research Gap and Project Contribution](#16-research-gap-and-project-contribution)
17. [Mathematical Examples](#17-mathematical-examples)
18. [System Modules](#18-system-modules)
19. [System Requirements](#19-system-requirements)
20. [Implementation](#20-implementation)
21. [Execution Steps](#21-execution-steps)
22. [Experimental Configuration](#22-experimental-configuration)
23. [Results and Observations](#23-results-and-observations)
24. [Numerical Accuracy Analysis](#24-numerical-accuracy-analysis)
25. [Performance Analysis](#25-performance-analysis)
26. [Results Screenshots](#26-results-screenshots)
27. [CUDA Numerical Stability Workbench](#27-cuda-numerical-stability-workbench)
28. [Limitations](#28-limitations)
29. [Troubleshooting](#29-troubleshooting)
30. [Conclusion](#30-conclusion)
31. [References](#31-references)
32. [Authors](#32-authors)

---

## 1. Aim

To implement and evaluate numerically stable CUDA algorithms for Softmax and Layer Normalization using maximum-shifted Softmax, online Softmax state combination, Welford's algorithm, and warp-level GPU reduction techniques.

The project aims to develop a unified reduction-oriented framework that maintains numerical accuracy while performing parallel computations on NVIDIA GPUs.

## 2. Problem Statement

Softmax and Layer Normalization are fundamental mathematical operations used in deep learning and Transformer-based neural networks.

Both operations involve reduction computations across input elements. However, direct floating-point implementations can introduce numerical instability.

In Softmax, calculating exponential values directly can cause overflow when input values are large.

In LayerNorm, calculating variance using the formula:

\[
\sigma^2=E[x^2]-E[x]^2
\]

can lead to loss of numerical precision when the mean is large and the variance is small.

Furthermore, GPU implementations require efficient thread communication and reduction operations to combine intermediate results.

Therefore, a unified CUDA reduction framework is required to implement numerically stable Softmax and LayerNorm operations using appropriate partial states, warp-level communication, and state-combination techniques.

This project implements and evaluates stable CUDA algorithms for both operations and validates their outputs against CPU double-precision reference calculations.

## 3. Project Objectives

1. To implement numerically stable CUDA Softmax using maximum-shifted and online reduction states.
2. To implement LayerNorm using Welford's online mean and variance formulation.
3. To study reusable warp-level reduction and state-combination techniques.
4. To understand the working principles of CUDA thread distribution and synchronization.
5. To analyze numerical behavior under different input distributions.
6. To compare standard variance calculation with Welford's stable formulation.
7. To implement CPU double-precision reference calculations.
8. To validate CUDA outputs using maximum absolute error.
9. To evaluate CUDA execution behavior and performance.
10. To develop a desktop workbench for executing and inspecting different CUDA experiments.

## 4. Components and Configuration

### 4.1 Hardware Configuration

| Component | Configuration |
|---|---|
| GPU | NVIDIA GeForce RTX 5060 Ti |
| VRAM | 16 GB |
| Compute Capability | 12.0 |
| Operating System | Windows 11 |
| Development Platform | Windows |
| GPU Architecture | NVIDIA CUDA-compatible GPU |

### 4.2 Software Requirements

| Software / Tool | Purpose |
|---|---|
| CUDA Toolkit | GPU programming environment |
| NVCC | CUDA C++ compiler |
| CUDA C++ | GPU kernel implementation |
| C++ | CPU reference implementation |
| Python | Desktop application and experiment interface |
| PySide6 | GUI development |
| Visual Studio Build Tools | C++ compilation |
| CUDA Events | GPU execution-time measurement |

### 4.3 Compiler and Runtime Configuration

| Parameter | Configuration |
|---|---|
| CUDA Toolkit | 13.4 |
| NVCC Version | 13.4.92 |
| Programming Language | CUDA C++ |
| GPU | NVIDIA GeForce RTX 5060 Ti |
| Compute Capability | 12.0 |
| GPU Input Precision | float32 |
| CPU Reference Precision | double |
| Warp Size | 32 threads |
| Main Block Size | 256 threads |
| Main Reduction Method | Shared-memory tree reduction |
| Warp Reduction Instruction | `__shfl_down_sync()` |
| GUI Framework | Python / PySide6 |

---

## 5. Theory

### 5.1 Softmax

Softmax converts input values into normalized probability values.

\[
Softmax(x_i)=\frac{e^{x_i}}{\sum_j e^{x_j}}
\]

To avoid overflow, the maximum input value is subtracted before exponentiation:

\[
Softmax(x_i)=\frac{e^{x_i-m}}{\sum_j e^{x_j-m}}
\]

where:

\[
m=\max(x)
\]

This ensures that the largest exponent is equal to 1.

### 5.2 Online Softmax

Online Softmax maintains a running maximum and exponential sum using a partial state:

\[
(m,d)
\]

Where:
- \(m\) = Maximum input value.
- \(d\) = Sum of exponential values relative to the maximum.

When two partial states are combined:

\[
m=\max(m_1,m_2)
\]

\[
d=d_1e^{m_1-m}+d_2e^{m_2-m}
\]

Final Softmax output:

\[
y_i=\frac{e^{x_i-m}}{d}
\]

### 5.3 Layer Normalization

For an input vector containing \(N\) elements:

Mean:

\[
\mu=\frac{1}{N}\sum_{i=1}^{N}x_i
\]

Population variance:

\[
\sigma^2=\frac{1}{N}\sum_{i=1}^{N}(x_i-\mu)^2
\]

Normalized output:

\[
y_i=\frac{x_i-\mu}{\sqrt{\sigma^2+\epsilon}}
\]

The standard variance formula \(E[x^2]-E[x]^2\) may suffer from catastrophic cancellation when two large, nearly equal values are subtracted.

### 5.4 Welford's Algorithm

Welford's algorithm calculates mean and variance incrementally using a stable partial state:

\[
(n,\mu,M2)
\]

When two partial states are combined:

\[
\delta=\mu_B-\mu_A
\]

\[
n=n_A+n_B
\]

\[
\mu=\mu_A+\delta\frac{n_B}{n}
\]

\[
M2=M2_A+M2_B+\delta^2\frac{n_An_B}{n}
\]

The final population variance is:

\[
\sigma^2=\frac{M2}{n}
\]

### 5.5 CUDA Warp-Level Reduction

A warp is a group of 32 threads that execute together on an NVIDIA GPU.

The project uses:

```cpp
__shfl_down_sync()
```

Typical reduction offsets:

```text
16 → 8 → 4 → 2 → 1
```

Warp-level reduction combines Softmax maximum values, exponential sums, LayerNorm counts, means, and M2 values.

### 5.6 Shared-Memory Reduction

The main unified implementation uses:

- 256 threads per block.
- One block per input row.
- Per-thread partial states.
- Shared-memory tree reduction.
- Synchronization during block-level combination.

The reduction tree follows:

```text
128 → 64 → 32 → 16 → 8 → 4 → 2 → 1
```

---

## 6. System Architecture

### 6.1 Overall Project Architecture

```text
                 INPUT MATRIX
                       |
                       v
              CUDA THREAD DISTRIBUTION
                       |
                       v
             PER-THREAD PARTIAL STATES
                       |
             +---------+---------+
             |                   |
             v                   v
       SOFTMAX STATE        LAYERNORM STATE
          (m, d)              (n, μ, M2)
             |                   |
             v                   v
       WARP / BLOCK       WARP / BLOCK
        REDUCTION          REDUCTION
             |                   |
             v                   v
      STATE COMBINATION  STATE COMBINATION
             |                   |
             v                   v
       SOFTMAX OUTPUT     LAYERNORM OUTPUT
             |                   |
             +---------+---------+
                       |
                       v
             CPU REFERENCE VALIDATION
                       |
                       v
                ERROR CALCULATION
                       |
                       v
             ACCURACY AND PERFORMANCE
```

### 6.2 Implementation Components

| Component | Description |
|---|---|
| CPU Reference | Calculates Softmax and LayerNorm using double precision |
| Softmax State | Maintains maximum and exponential sum |
| LayerNorm State | Maintains count, mean and M2 |
| Warp Reduction | Combines partial states using shuffle instructions |
| Block Reduction | Combines thread states using shared memory |
| State Combination | Merges Softmax and Welford states |
| Unified Engine | Reuses reduction structures for both operations |
| Accuracy Validation | Compares CUDA outputs with CPU reference |
| Performance Evaluation | Measures execution time using CUDA events |
| Desktop Workbench | Provides a GUI for running CUDA experiments |

### 6.3 Softmax Workflow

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
COMPUTE EXPONENTIAL SUM
    |
    v
COMBINE PARTIAL STATES
    |
    v
NORMALIZE VALUES
    |
    v
SOFTMAX OUTPUT
```

### 6.4 LayerNorm Workflow

```text
INPUT ROW
    |
    v
INITIALIZE WELFORD STATE
    |
    v
CALCULATE PARTIAL MEAN
    |
    v
CALCULATE PARTIAL M2
    |
    v
COMBINE PARTIAL STATES
    |
    v
COMPUTE POPULATION VARIANCE
    |
    v
NORMALIZE INPUT VALUES
    |
    v
LAYERNORM OUTPUT
```

---

## 7. Project Structure

```text
CUDA-Numerical-Stability-Project/
│
├── src/
│   ├── compare_softmax
│   ├── parallel_softmax_combine
│   ├── unified_softmax_warp
│   │
│   ├── layernorm_stable
│   ├── parallel_layernorm_output
│   ├── unified_warp_test
│   │
│   ├── compare_layernorm
│   ├── adaptive_layernorm
│   ├── adaptive_layernorm_lowrisk
│   ├── input_analysis
│   │
│   ├── parallel_welford
│   ├── test_unified_states
│   │
│   ├── unified_both_outputs
│   ├── unified_engine_32
│   ├── unified_engine_test
│   │
│   ├── unified_matrix_output
│   ├── unified_block_reduction
│   └── unified_complete_project
│
├── GUI/
│   └── CUDA Numerical Stability Workbench
│
├── results/
│   ├── screenshots/
│   └── performance/
│
├── README.md
│
└── Other build and configuration files
```

*Note: The executable and module names are based on the experiment programs described in the project presentation. Retain the actual source-file extensions and folder arrangement used in the repository.*

---

## 8. Installation and Environment Setup

### 8.1 CUDA Toolkit Verification

```bash
nvcc --version
```

Expected compiler version:

```text
CUDA Toolkit: 13.4
NVCC: 13.4.92
```

### 8.2 GPU Verification

```bash
nvidia-smi
```

Expected GPU:

```text
NVIDIA GeForce RTX 5060 Ti
```

### 8.3 Python Verification

```bash
python --version
```

### 8.4 PySide6 Installation

```bash
pip install PySide6
```

---

## 9. Checkpoint 1 - Study Softmax and LayerNorm

The first checkpoint focuses on understanding the mathematical operations and their numerical challenges.

**Softmax**
- Converts logits into normalized probabilities.
- Uses maximum and exponential-sum reductions.
- Can experience overflow during direct exponential calculation.
- Uses maximum subtraction to improve numerical stability.

**LayerNorm**
- Normalizes input values using mean and variance.
- Performs row-wise reduction operations.
- Can experience precision loss during variance calculation.
- Uses Welford's algorithm for stable statistics.

| Operation | Required Reduction |
|---|---|
| Softmax | Maximum |
| Softmax | Exponential sum |
| LayerNorm | Count |
| LayerNorm | Mean |
| LayerNorm | M2 |

## 10. Checkpoint 2 - Stable Softmax Implementation

The second checkpoint focuses on implementing numerically stable Softmax using CUDA.

Maximum-shifted Softmax:

\[
m=\max(x)
\]

\[
x'_i=x_i-m
\]

\[
e_i=e^{x_i-m}
\]

\[
d=\sum_i e_i
\]

\[
y_i=\frac{e_i}{d}
\]

The online Softmax state is:

\[
(m,d)
\]

Partial states are combined using:

\[
m=\max(m_1,m_2)
\]

\[
d=d_1e^{m_1-m}+d_2e^{m_2-m}
\]

## 11. Checkpoint 3 - Stable LayerNorm Implementation

The third checkpoint implements LayerNorm using Welford's online mean and variance formulation.

Each thread starts with:

\[
n=0,\quad \mu=0,\quad M2=0
\]

Two partial states are combined using:

\[
\delta=\mu_B-\mu_A
\]

\[
n=n_A+n_B
\]

\[
\mu=\mu_A+\delta\frac{n_B}{n}
\]

\[
M2=M2_A+M2_B+\delta^2\frac{n_An_B}{n}
\]

Final variance:

\[
\sigma^2=\frac{M2}{n}
\]

Final normalization:

\[
y_i=\frac{x_i-\mu}{\sqrt{\sigma^2+\epsilon}}
\]

## 12. Checkpoint 4 - CUDA Warp-Level Reduction

The fourth checkpoint focuses on parallel reduction using CUDA warp-level shuffle instructions.

```cpp
__shfl_down_sync()
```

The reduction uses:

```text
16
 8
 4
 2
 1
```

Each lane combines its partial state with the corresponding lane's state.

Softmax uses the partial state `(m, d)`, while LayerNorm uses `(n, μ, M2)`.

## 13. Checkpoint 5 - Unified Reduction Framework

The fifth checkpoint combines the Softmax and LayerNorm reduction structures into a reusable CUDA framework.

The framework follows a common execution structure:

1. Input matrix is provided.
2. CUDA threads are distributed across each row.
3. Each thread calculates a partial state.
4. Warp-level or shared-memory reduction combines the states.
5. Operation-specific state-combination functions are executed.
6. Final statistics are calculated.
7. Softmax and LayerNorm outputs are generated.
8. CUDA outputs are validated against CPU reference calculations.

| Operation | Partial State | State Combination |
|---|---|---|
| Softmax | `(m, d)` | `combineSoftmax` |
| LayerNorm | `(n, μ, M2)` | `combineLayerNorm` |

The main program is:

```text
unified_complete_project
```

Its execution configuration includes one CUDA block per input row, 256 threads per block, strided element processing, per-thread partial-state calculations, shared-memory tree reduction, and CPU double-precision reference validation.

## 14. Checkpoint 6 - CPU Reference and Accuracy Validation

The CPU reference implementation calculates Softmax and LayerNorm using double-precision floating-point arithmetic.

Maximum absolute error:

\[
E_{\max}=\max_i|y_i^{GPU}-y_i^{CPU}|
\]

Softmax row-sum error:

\[
E_{\text{sum}}=\left|\sum_i y_i-1\right|
\]

Validation workflow:

```text
             INPUT MATRIX
                   |
          +--------+--------+
          |                 |
          v                 v
      CPU REFERENCE      CUDA GPU
          |                 |
          v                 v
      CPU OUTPUT         GPU OUTPUT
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
          NUMERICAL VALIDATION
```

---

## 15. Literature Survey

### Paper 1 - Layer Normalization (2016)

**Authors:** Jimmy Lei Ba, Jamie Ryan Kiros, Geoffrey E. Hinton.

Introduces Layer Normalization and provides the mathematical foundation for the LayerNorm operation.

### Paper 2 - Online Normalizer Calculation for Softmax (2018)

**Authors:** Maxim Milakov and Natalia Gimelshein.

Introduces an online method for calculating Softmax normalization statistics using a running maximum and normalization value.

### Paper 3 - Hardware-Oriented Algorithms for Softmax and Layer Normalization of Large Language Models (2024)

Provides background on hardware-efficient implementations of Softmax and LayerNorm.

### Paper 4 - FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness (2022)

**Authors:** Tri Dao, Daniel Y. Fu, Stefano Ermon, Atri Rudra, Christopher Ré.

Explains online Softmax calculations, tiling, and memory-hierarchy optimization.

### Paper 5 - Hardware Accelerator for Approximation-Based Softmax and Layer Normalization in Transformers (2025)

Provides background on hardware acceleration and numerical accuracy.

*Verify the bibliographic details and authors of Papers 3 and 5 against the original publications before submission.*

---

## 16. Research Gap and Project Contribution

Existing research explores online Softmax, numerically stable normalization algorithms, hardware-oriented implementations, and efficient GPU computation.

Softmax requires:

\[
(m,d)
\]

LayerNorm requires:

\[
(n,\mu,M2)
\]

The project focuses on implementing both state-combination approaches within a reusable CUDA reduction framework.

The project contribution includes:

- Implementing Softmax and LayerNorm using CUDA.
- Using separate partial states for the two operations.
- Studying warp-level reduction and shared-memory state combination.
- Evaluating numerical accuracy under different input distributions.
- Comparing standard variance calculation with Welford's formulation.
- Validating results using CPU double-precision references.
- Developing a unified CUDA execution framework.

The project does not claim to invent online Softmax, Welford's algorithm, or warp-level reduction.

---

## 17. Mathematical Examples

### 17.1 Softmax Example

Input:

\[
x=[1,2,3,4]
\]

Maximum:

\[
m=4
\]

Shifted input:

\[
x'=[-3,-2,-1,0]
\]

Exponentials:

\[
e=[0.049787,0.135335,0.367879,1]
\]

Exponential sum:

\[
d=1.553001
\]

Softmax output:

\[
y=[0.032059,0.087144,0.236883,0.643914]
\]

### 17.2 Online Softmax State Combination

Divide the input into two groups:

\[
A=[1,2],\quad B=[3,4]
\]

Partial states:

\[
A=(2,1.367879)
\]

\[
B=(4,1.367879)
\]

Combined state:

\[
m=4
\]

\[
d=1.367879e^{-2}+1.367879
\]

\[
d=1.553001
\]

### 17.3 LayerNorm Example

Input:

\[
x=[1,2,3,4]
\]

Mean:

\[
\mu=2.5
\]

Squared deviations:

\[
[2.25,0.25,0.25,2.25]
\]

\[
M2=5
\]

Variance:

\[
\sigma^2=\frac{5}{4}=1.25
\]

For \(\epsilon=10^{-5}\):

\[
y\approx[-1.3416,-0.4472,0.4472,1.3416]
\]

### 17.4 Welford State Combination

Partial states:

\[
A=(2,1.5,0.5)
\]

\[
B=(2,3.5,0.5)
\]

Combined state:

\[
n=4,\quad \mu=2.5,\quad M2=5
\]

Final variance:

\[
\sigma^2=1.25
\]

---

## 18. System Modules

### 18.1 Softmax Experiments

| Module | Purpose |
|---|---|
| `compare_softmax` | Softmax comparison and validation |
| `parallel_softmax_combine` | Parallel Softmax state combination |
| `unified_softmax_warp` | Warp-level Softmax reduction |

### 18.2 LayerNorm Experiments

| Module | Purpose |
|---|---|
| `layernorm_stable` | Numerically stable LayerNorm |
| `parallel_layernorm_output` | Parallel LayerNorm output |
| `unified_warp_test` | Unified warp-level testing |

### 18.3 Numerical Stability Experiments

| Module | Purpose |
|---|---|
| `compare_layernorm` | Standard and stable LayerNorm comparison |
| `adaptive_layernorm` | Adaptive LayerNorm experiment |
| `adaptive_layernorm_lowrisk` | Low-risk numerical strategy |
| `input_analysis` | Input distribution analysis |

### 18.4 State Combination Experiments

| Module | Purpose |
|---|---|
| `parallel_welford` | Parallel Welford state combination |
| `parallel_softmax_combine` | Softmax partial-state combination |
| `test_unified_states` | Unified state validation |

### 18.5 Unified Reduction Engine

| Module | Purpose |
|---|---|
| `unified_both_outputs` | Unified Softmax and LayerNorm |
| `unified_engine_32` | Templated warp engine |
| `unified_engine_test` | Unified engine testing |

### 18.6 Matrix and Block Reduction

| Module | Purpose |
|---|---|
| `unified_matrix_output` | Matrix-based execution |
| `unified_block_reduction` | CUDA block reduction |
| `unified_complete_project` | Main unified CUDA program |

---

## 19. System Requirements

### Hardware Requirements

| Component | Requirement |
|---|---|
| GPU | NVIDIA GeForce RTX 5060 Ti |
| VRAM | 16 GB |
| Compute Capability | 12.0 |
| Operating System | Windows 11 |

### Software Requirements

| Component | Version / Tool |
|---|---|
| CUDA Toolkit | 13.4 |
| NVCC | 13.4.92 |
| Programming Language | CUDA C++ |
| Desktop GUI | Python / PySide6 |
| Compiler Support | Visual Studio 2026 Build Tools |
| Performance Measurement | CUDA Events |

---

## 20. Implementation

The project implementation consists of the following stages:

1. CPU double-precision reference implementation.
2. CUDA maximum-shifted Softmax implementation.
3. Online Softmax partial-state combination.
4. Welford-based LayerNorm implementation.
5. Warp-level and shared-memory reductions.
6. Unified reduction engine.
7. Numerical accuracy validation.
8. CUDA-event performance measurement.
9. Python/PySide6 desktop workbench.

The main CUDA executable is:

```text
unified_complete_project
```

---

## 21. Execution Steps

### Step 1 - Verify CUDA Installation

```bash
nvcc --version
```

### Step 2 - Verify NVIDIA GPU

```bash
nvidia-smi
```

### Step 3 - Verify Python

```bash
python --version
```

### Step 4 - Verify PySide6

```bash
pip show PySide6
```

### Step 5 - Build CUDA Executables

Compile the CUDA experiment programs using the configured NVCC and Visual Studio build environment.

### Step 6 - Launch CUDA Numerical Stability Workbench

Open the Python/PySide6 desktop application.

### Step 7 - Select an Experiment

Select an experiment from the sidebar:

- Main CUDA Execution
- Softmax
- LayerNorm
- Numerical Stability
- State Combination
- Unified Engine
- Matrix Execution
- Accuracy & Performance
- Source Files

### Step 8 - Enter Input Values

Enter the required matrix dimensions and input values in the editable input grid.

### Step 9 - Execute CUDA Program

Click the corresponding Run button.

The GUI launches the mapped compiled CUDA executable.

### Step 10 - View Results

The actual experiment output is displayed in the GUI output panel.

### Step 11 - Validate Accuracy

Compare the CUDA output against the CPU double-precision reference.

### Step 12 - Evaluate Performance

Inspect the CUDA-event execution-time measurements.

---

## 22. Experimental Configuration

### 22.1 Main Experimental Configuration

| Parameter | Value |
|---|---|
| GPU | NVIDIA GeForce RTX 5060 Ti |
| Compute Capability | 12.0 |
| CUDA Toolkit | 13.4 |
| GPU Input Precision | float32 |
| CPU Reference Precision | double |
| Warp Size | 32 |
| Main Block Size | 256 |
| Block Assignment | One block per row |
| Reduction Method | Warp shuffle and shared-memory tree |
| Timing Method | CUDA Events |

### 22.2 Test Input Configurations

| Experiment | Input Configuration |
|---|---|
| Vector experiments | 8-element vectors |
| Warp experiments | 32-element vectors |
| Matrix experiments | 4 × 32 |
| Block reduction | 4 × 128 |
| Main GUI execution | 2 × 4 matrix |
| User input | Editable matrix values |

---

## 23. Results and Observations

### 23.1 Main Unified Execution

The GUI was used to enter a 2 × 4 input matrix containing values from 1 to 8.

The main program displayed the input matrix, Softmax output, and LayerNorm output.

The execution status showed:

```text
COMPLETED
```

### 23.2 Softmax Results

For the input values from 1 to 8, the CUDA Softmax output was compared against the CPU reference.

First output element:

```text
0.000576613
```

Reported absolute error:

```text
0.000000000
```

### 23.3 LayerNorm Results

The parallel LayerNorm experiment reported:

```text
Mean     = 25.000000
Variance = 125.000000
```

Normalized output:

```text
[-1.341641, -0.447214, 0.447214, 1.341641]
```

### 23.4 State Combination Results

Softmax:

```text
Final Maximum = 8.000000
Exponential Sum = 1.581446
```

LayerNorm:

```text
Count = 4
Mean  = 25.000000
M2    = 500.000000
Variance = 125.000000
```

---

## 24. Numerical Accuracy Analysis

### 24.1 Standard vs Stable LayerNorm

| Metric | Result |
|---|---:|
| CPU Reference Variance | 0.01498055 |
| Standard LayerNorm Maximum Error | 61.67220924 |
| Welford Stable Maximum Error | 0.00266562 |

The standard variance formulation produced a large numerical error for the tested input.

Welford's algorithm significantly reduced the error.

### 24.2 Unified Block Reduction Results

For a 4 × 128 input matrix using four warps per block:

| Metric | Maximum Error |
|---|---:|
| Softmax | 0.0000000109 |
| LayerNorm | 0.0000001230 |

Configuration:
- Four warps per block.
- One CUDA kernel launch.
- Unified block reduction.

### 24.3 Unified Matrix Output Results

For a 4 × 32 input matrix:

| Metric | Maximum Error |
|---|---:|
| Softmax | 0.0000000109 |
| LayerNorm | 0.0000000624 |

Configuration:
- 4 × 32 input matrix.
- One CUDA kernel launch.
- Unified matrix execution.

These results demonstrate that the unified CUDA implementation produced outputs close to the CPU double-precision reference.

---

## 25. Performance Analysis

The project evaluates CUDA execution behavior using CUDA-event timing.

The performance evaluation focuses on:

1. Thread distribution across input elements.
2. Warp-level communication.
3. Shared-memory state combination.
4. Reduction overhead.
5. Kernel execution behavior.
6. Numerical accuracy.

The presentation does not provide final measured timing values for all experiments. Therefore, no numerical speedup or performance improvement is claimed here.

Performance should be evaluated using actual CUDA-event measurements and the corresponding experiment output.

---
## 26. Results Screenshots

This section contains screenshots documenting CUDA execution, matrix experiments, performance measurements, reduction comparisons, numerical accuracy, and command-line output.

**Screenshot folder:** `PGC-CourseProject-1/screenshots/`

### 26.1 Main Experimental Results

**Results - 1024 × 256**

![Results 1024x256](screenshots/01_Results_1024x256.png)

**Results - 2048 × 1024**

![Results 2048x1024](screenshots/02_Results_2048x1024.png)

**Results - 4096 × 4096**

![Results 4096x4096](screenshots/03_Results_4096x4096.png)

### 26.2 Performance CSV Output

The screenshot below shows the performance CSV output generated by the experiments.

![Performance CSV Output](screenshots/04_Performance_CSV_Output.png)

### 26.3 Matrix Execution - 1024 × 256

**Run 1**

![Matrix 1024x256 Run 1](screenshots/05_Matrix_1024x256_Run1.png)

**Run 2**

![Matrix 1024x256 Run 2](screenshots/06_Matrix_1024x256_Run2.png)

**Run 3**

![Matrix 1024x256 Run 3](screenshots/07_Matrix_1024x256_Run3.png)

### 26.4 Matrix Execution - 2048 × 1024

**Run 1**

![Matrix 2048x1024 Run 1](screenshots/08_Matrix_2048x1024_Run1.png)

**Run 2**

![Matrix 2048x1024 Run 2](screenshots/09_Matrix_2048x1024_Run2.png)

**Run 3**

![Matrix 2048x1024 Run 3](screenshots/10_Matrix_2048x1024_Run3.png)

### 26.5 Matrix Execution - 4096 × 4096

**Run 1**

![Matrix 4096x4096 Run 1](screenshots/11_Matrix_4096x4096_Run1.png)

**Run 2**

![Matrix 4096x4096 Run 2](screenshots/12_Matrix_4096x4096_Run2.png)

**Run 3**

![Matrix 4096x4096 Run 3](screenshots/13_Matrix_4096x4096_Run3.png)

### 26.6 Kernel Timings

This screenshot presents the kernel timing measurements from the CUDA experiments.

![Kernel Timings](screenshots/14_Kernal_Timings.png)

### 26.7 LayerNorm Shared-Memory vs Warp-Level Reduction

This experiment compares the LayerNorm reduction approaches.

![LayerNorm Shared Memory vs Warp-Level Reduction](screenshots/15_LayerNorm_SharedMemory_vs_WarpLevel_Reduction.png.png)

### 26.8 Reduction Performance Scaling

This screenshot illustrates the performance scaling measurements for the reduction experiments.

![Reduction Performance Scaling](screenshots/16_Reduction_Performance_Scaling.png)

### 26.9 Softmax Shared-Memory vs Warp-Level Reduction

This experiment compares the Softmax reduction approaches.

![Softmax Shared Memory vs Warp-Level Reduction](screenshots/17_Softmax_SharedMemory_vs_WarpLevel_Reduction.png)

### 26.10 Warp Reduction Speedup

This screenshot presents the measured warp-reduction speedup results.

![Warp Reduction Speedup](screenshots/18_Wrap_Reduction_Speedup.png)

### 26.11 Maximum Error Table

The following screenshot presents the numerical error comparison.

![Maximum Error Table](screenshots/19_Max_error_table.png)

### 26.12 Command-Line Execution Results

**CLI Output - 100 × 256**

![CLI Output 100x256](screenshots/20_CLI_Output_100x256.png)

**CLI Output - 100 × 150**

![CLI Output 100x150](screenshots/21_CLI_Output_100x150.png)

---

## 27. CUDA Numerical Stability Workbench

The project includes a desktop application developed using Python and PySide6.

The workbench provides an interface for selecting and executing different CUDA experiments.

### 27.1 GUI Features

- Sidebar-based experiment navigation.
- Editable matrix input grid.
- Separate experiment execution buttons.
- Compiled CUDA executable integration.
- Actual experiment output display.
- Accuracy and performance inspection.
- Source-file access section.

### 27.2 GUI Architecture

```text
              USER
               |
               v
       PYTHON / PYSIDE6 GUI
               |
               v
       SELECT EXPERIMENT
               |
               v
      MAPPED CUDA EXECUTABLE
               |
               v
          GPU EXECUTION
               |
               v
       ACTUAL EXPERIMENT OUTPUT
               |
               v
       DISPLAY RESULTS IN GUI
```

### 27.3 Important Design Point

The Python/PySide6 application is only the desktop frontend.

The actual numerical calculations and GPU execution are performed by the compiled CUDA executables.

Each experiment is mapped to its corresponding executable and launched using Python subprocess execution.

---

## 28. Limitations

- The experiment is evaluated using one GPU configuration.
- GPU input calculations use float32 precision.
- CPU reference calculations use double precision.
- Tested matrix configurations are limited to the selected experiment sizes.
- Execution time can vary depending on GPU utilization and system activity.
- Floating-point arithmetic can introduce small numerical differences.
- Warp-level communication is restricted to participating lanes within a warp.
- Block-level state combination requires appropriate synchronization.
- The project does not compare against every production-level optimized CUDA library.
- Final execution-time measurements should be documented from actual experiment output.

---

## 29. Troubleshooting

| Problem | Solution |
|---|---|
| `nvcc` not recognized | Verify CUDA Toolkit installation and PATH configuration |
| `nvidia-smi` not recognized | Verify NVIDIA GPU driver installation |
| CUDA compilation error | Check CUDA source code and compiler configuration |
| Visual Studio compiler error | Verify C++ build tools |
| PySide6 import error | Install PySide6 using pip |
| GUI does not launch | Check Python environment and GUI dependencies |
| CUDA executable not found | Verify executable path and build output |
| Invalid matrix input | Enter valid finite numerical values |
| Numerical validation failure | Check state-combination and reduction calculations |
| Unexpected execution time | Check GPU utilization and repeat measurements |
| Screenshot not displayed | Check filename, extension, and relative image path |

---

## 30. Conclusion

This project implements and evaluates numerically stable CUDA algorithms for Softmax and LayerNorm.

Maximum-shifted and online Softmax formulations were implemented using the partial state `(m, d)`.

LayerNorm was implemented using Welford's online mean and variance formulation with the partial state `(n, μ, M2)`.

Warp-level shuffle operations and shared-memory tree reduction were studied for combining partial results across CUDA threads.

A unified CUDA reduction-oriented framework was developed using one block per row, 256 threads per block, and operation-specific state-combination functions.

The experimental results demonstrated that:

- Maximum-shifted Softmax prevents exponential overflow for large input values.
- Online Softmax supports stable partial-state combination.
- Welford's algorithm significantly reduced numerical error compared with the standard variance formulation in the tested experiment.
- Warp-level reduction enables register-level communication between participating threads.
- Shared-memory tree reduction supports block-level state combination.
- CUDA outputs were validated against CPU double-precision reference calculations.
- The desktop workbench provides an interface for executing and inspecting individual experiments.

Overall, the project provides practical understanding of CUDA programming, numerical stability, GPU parallelism, warp-level communication, reduction algorithms, floating-point precision, and performance evaluation.

---

## 31. References

1. Jimmy Lei Ba, Jamie Ryan Kiros, Geoffrey E. Hinton, **Layer Normalization**, 2016.
2. Maxim Milakov and Natalia Gimelshein, **Online Normalizer Calculation for Softmax**, arXiv:1805.02867, 2018.
3. Tri Dao, Daniel Y. Fu, Stefano Ermon, Atri Rudra, Christopher Ré, **FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness**, 2022.
4. Wenjie Li, Dongxu Lyu, Gang Wang, Aokun Hu, Ningyi Xu, Guanghui He, **Hardware-Oriented Algorithms for Softmax and Layer Normalization of Large Language Models**, 2024.
5. Raehyeong Kim, Dayoung Lee, Jinyeol Kim, Joungmin Park, Seung Eun Lee, **Hardware Accelerator for Approximation-Based Softmax and Layer Normalization in Transformers**, 2025.
6. NVIDIA, **CUDA C++ Programming Guide**.
7. NVIDIA, **CUDA C++ Best Practices Guide**.

*Verify the bibliographic details of the research papers against their original publications before final submission.*

---

## 32. Authors

**Presented By:**

Krupa A
Monika
Srujana P
Srujana B

**Under the Guidance of:**

Srushti Ma'am

**Course:** Parallel and Distributed Computing

**Project Title:** Input-Distribution-Aware Numerical Stability Optimization for CUDA Softmax and LayerNorm

**Application Domain:** GPU Computing and Deep Learning

**Institution:** K.L.E. Technological University, Hubli

**Technologies Used:** CUDA C++, C++, NVIDIA CUDA Toolkit, Python, PySide6, Visual Studio Build Tools.

**Hardware:** NVIDIA GeForce RTX 5060 Ti (16 GB VRAM).

**Project Type:** Parallel and Distributed Computing Course Project.
