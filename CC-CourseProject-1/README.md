@'
# Performance Comparison of Shared-Memory and Warp-Level CUDA Reductions for Softmax and Layer Normalization

## 1. Introduction

Softmax and Layer Normalization are important mathematical operations used in deep learning and Transformer architectures.

Softmax converts input values into a probability distribution, while Layer Normalization normalizes values using their mean and variance.

Both operations involve reduction computations. Their performance depends on efficient parallel execution, memory access and thread synchronization.

This project investigates two CUDA reduction approaches: conventional shared-memory block reductions and warp-level shuffle reductions.

## 2. Literature Review

Five research papers were studied to understand existing optimization techniques and identify a suitable research problem.

### Paper 1: Online Normalizer Calculation for Softmax (2018)
Authors: Maxim Milakov and Natalia Gimelshein.

This paper introduces an online algorithm for calculating Softmax normalization using running statistics.

Learning: Efficient Softmax computation can reduce unnecessary operations and improve performance.

### Paper 2: Layer Normalization (2016)
Authors: Jimmy Lei Ba, Jamie Ryan Kiros and Geoffrey E. Hinton.

This paper introduces Layer Normalization, which normalizes activations using the mean and variance of features within a layer.

Learning: Mean and variance calculations are fundamental operations in LayerNorm.

### Paper 3: Hardware-Oriented Algorithms for Softmax and Layer Normalization of Large Language Models (2024)
Authors: Wenjie Li et al.

This research investigates hardware-oriented algorithms for improving Softmax and LayerNorm computation in large language models.

Learning: Hardware characteristics and implementation choices influence computational performance.

### Paper 4: Hardware Accelerator for Approximation-Based Softmax and Layer Normalization in Transformers (2025)
Authors: Raehyeong Kim et al.

This paper explores approximation-based hardware acceleration for Softmax and LayerNorm in Transformer architectures.

Learning: Hardware-specific optimization techniques can improve computational efficiency.

### Paper 5: FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness (2022)
Authors: Tri Dao et al.

This paper introduces IO-aware attention algorithms that reduce data movement between GPU memory levels.

Learning: Memory access and data movement are important factors in GPU performance.

## 3. Research Gap and Motivation

The five reviewed papers explore several directions, including online Softmax algorithms, LayerNorm optimization, hardware-oriented computation, approximation-based acceleration and memory-efficient attention.

These studies motivated us to investigate a focused implementation-level comparison of CUDA reduction strategies.

Our project examines how conventional shared-memory block reductions and warp-level shuffle reductions perform when applied to both Softmax and Layer Normalization across different input matrix sizes.

The comparison focuses on execution time and numerical accuracy under the same experimental environment.

This is a focused research gap identified from our selected literature review, not a claim that no previous research has investigated related techniques.

## 4. Problem Statement

Different CUDA reduction strategies can influence the execution performance and numerical accuracy of mathematical operations used in deep learning.

Although shared-memory-based reductions and warp-level shuffle reductions provide different approaches to parallel computation, their comparative performance for Softmax and Layer Normalization may vary depending on input dimensions and workload characteristics.

Therefore, this project aims to implement and compare shared-memory-based and warp-level CUDA reduction techniques for Softmax and Layer Normalization, evaluating their execution time and numerical accuracy across different input matrix sizes on an NVIDIA GPU.

## 5. Objectives

1. Study the working principles of Softmax and Layer Normalization.
2. Understand shared-memory and warp-level CUDA reduction techniques.
3. Implement shared-memory-based CUDA reduction kernels.
4. Implement warp-level reduction kernels using CUDA shuffle instructions.
5. Compare both implementations for Softmax and LayerNorm.
6. Measure execution time across different matrix dimensions.
7. Evaluate numerical accuracy against CPU reference implementations.
8. Identify how input size affects the performance of each reduction strategy.

## 6. Proposed Methodology

### 6.1 CPU Reference Implementation

CPU implementations of Softmax and LayerNorm are used as reference implementations to verify the numerical accuracy of GPU outputs.

### 6.2 Shared-Memory CUDA Reduction

The conventional CUDA implementation uses shared memory to store intermediate reduction values. Threads cooperate within a block, using synchronization between reduction stages.

### 6.3 Warp-Level CUDA Reduction

The warp-level implementation uses NVIDIA warp shuffle instructions, particularly __shfl_down_sync, to perform reductions within a warp.

Shared memory is used to combine partial results from different warps within a block.

## 7. Mathematical Operations

### 7.1 Softmax

For an input vector:

p(i) = exp(x(i) - max(x)) / sum(exp(x(j) - max(x)))

Subtracting the maximum input value improves numerical stability.

Each output row should approximately sum to 1.

### 7.2 Layer Normalization

Mean:

mu = (1/N) * sum(x(i))

Population variance:

sigma^2 = (1/N) * sum((x(i) - mu)^2)

Normalized output:

y(i) = (x(i) - mu) / sqrt(sigma^2 + epsilon)

The implementation uses epsilon = 1e-5 and population variance. Learnable gamma and beta parameters are not included.

## 8. Experimental Setup

| Component | Configuration |
|---|---|
| GPU | NVIDIA GeForce RTX 5060 Ti |
| Compute Capability | 12.0 |
| CUDA Toolkit | 13.4 |
| Programming Language | CUDA C++ |
| Compiler | NVCC |
| Block Size | 256 threads |
| Warps per Block | 8 |
| Random Seed | 42 |
| Accuracy Tolerance | 2e-4 |

### Input Matrix Sizes

- 1024 x 256
- 2048 x 1024
- 4096 x 4096

Each matrix size is tested five times, resulting in 15 main benchmark executions.

An additional irregular matrix size of 100 x 150 is tested for correctness.

## 9. Performance Measurement Methodology

- Five warm-up CUDA kernel launches.
- Thirty measured launches using CUDA events.
- Average kernel execution time is recorded.
- Host-to-device and device-to-host transfers are excluded from GPU kernel timing.
- CPU reference execution time is measured separately.
- Input is generated using a fixed random seed.
- Maximum absolute error is calculated against CPU reference outputs.

The comparison focuses on kernel execution time rather than complete end-to-end application performance.

## 10. Experimental Results

The following values represent average execution time across five benchmark runs.

| Matrix Size | Kernel | Average Time (ms) |
|---|---|---:|
| 1024 x 256 | Softmax Shared | 0.014732 |
| 1024 x 256 | Softmax Warp | 0.010151 |
| 1024 x 256 | LayerNorm Shared | 0.015386 |
| 1024 x 256 | LayerNorm Warp | 0.010237 |
| 2048 x 1024 | Softmax Shared | 0.029854 |
| 2048 x 1024 | Softmax Warp | 0.020709 |
| 2048 x 1024 | LayerNorm Shared | 0.027238 |
| 2048 x 1024 | LayerNorm Warp | 0.019114 |
| 4096 x 4096 | Softmax Shared | 0.352377 |
| 4096 x 4096 | Softmax Warp | 0.352855 |
| 4096 x 4096 | LayerNorm Shared | 0.350550 |
| 4096 x 4096 | LayerNorm Warp | 0.350666 |

### 10.1 Performance Analysis

For 1024 x 256:
- Softmax warp-level improvement: approximately 31.1%.
- LayerNorm warp-level improvement: approximately 33.5%.

For 2048 x 1024:
- Softmax warp-level improvement: approximately 30.6%.
- LayerNorm warp-level improvement: approximately 29.8%.

For 4096 x 4096:
- Both implementations show nearly identical performance.
- Warp-level reduction is marginally slower for both operations.

### 10.2 Discussion

The results indicate that warp-level reductions perform better for the smaller and medium-sized matrices tested.

However, for the largest matrix, the performance difference becomes negligible.

This demonstrates that the effectiveness of a CUDA reduction strategy depends on input dimensions and workload characteristics.

## 11. Numerical Accuracy and Correctness Validation

The maximum absolute error is calculated by comparing CUDA outputs with CPU reference outputs.

Required maximum error tolerance: 2e-4.

All 15 main benchmark runs passed the numerical accuracy requirement.

Additional correctness checks include:

- Softmax output row-sum validation.
- LayerNorm output comparison against CPU reference.
- Irregular matrix dimension validation using a 100 x 150 matrix.

Both shared-memory and warp-level implementations passed the displayed correctness checks.

Console output is formatted to six decimal places, so displayed zeros do not necessarily represent mathematically exact zero error.

## 12. Performance Graphs

Four performance graphs are generated using Python and Matplotlib.

Location: report/graphs/

1. softmax_comparison.png - Softmax execution time comparison.
2. layernorm_comparison.png - LayerNorm execution time comparison.
3. warp_speedup.png - Warp-level reduction speedup comparison.
4. overall_performance.png - Overall performance across matrix sizes.

## 13. Conclusion

This project implemented and compared shared-memory-based and warp-level CUDA reduction techniques for Softmax and Layer Normalization.

The experimental results show that warp-level shuffle reductions provide better execution performance for the two smaller matrix sizes tested.

For the largest matrix, both approaches exhibit nearly identical execution times.

Both implementations satisfy the specified numerical accuracy tolerance and pass additional correctness checks.

The project demonstrates that selecting an appropriate CUDA reduction strategy requires considering input dimensions, execution overhead and numerical accuracy.

## 14. Future Work

- Test additional matrix dimensions and workloads.
- Compare different CUDA block sizes and warp configurations.
- Investigate memory bandwidth and GPU occupancy.
- Evaluate optimized reduction algorithms.
- Extend the comparison to larger Transformer workloads.
- Investigate the effect of different GPU architectures.

## 15. Project Structure

```text
Warp_Level_CUDA_Reductions_9/
|-- bin/
|   |-- warp_reductions.exe
|-- src/
|   |-- main.cu
|-- tests/
|-- results/
|   |-- performance.csv
|   |-- input.bin
|   |-- softmax_reference.bin
|   |-- layernorm_reference.bin
|-- report/
|   |-- evidence/
|   |-- graphs/
|   |-- review_notes.md
|-- build.ps1
|-- run.ps1
|-- run_evidence.ps1
|-- generate_graphs.py
|-- README.md