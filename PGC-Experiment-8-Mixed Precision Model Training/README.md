# Experiment 8 – Mixed Precision Model Training Using PyTorch AMP

A Deep Learning laboratory experiment implementing **Mixed Precision Model Training** using PyTorch and Automatic Mixed Precision (AMP).

The experiment compares two training approaches:

1. Full Precision (FP32) Training
2. Automatic Mixed Precision (AMP) Training

It also evaluates the effect of different batch sizes on training performance using the CIFAR-10 dataset.

The experiment compares training time, GPU memory usage, model accuracy and batch-size performance while maintaining the same neural network architecture and dataset.

---

# Table of Contents

- [1. Problem Statement](#1-problem-statement)
- [2. Objectives](#2-objectives)
- [3. Components and Configuration](#3-components-and-configuration)
- [4. Problem Definition](#4-problem-definition)
- [5. System Architecture](#5-system-architecture)
- [6. Overall Execution Flow](#6-overall-execution-flow)
- [7. Part A – Environment and GPU Verification](#7-part-a--environment-and-gpu-verification)
  - 7.1 Prerequisites
  - 7.2 Python Setup
  - 7.3 PyTorch and CUDA Verification
- [8. Part B – FP32 Model Training](#8-part-b--fp32-model-training)
  - 8.1 Configuration
  - 8.2 Source Code
  - 8.3 Compilation and Execution
- [9. Part C – Automatic Mixed Precision Training](#9-part-c--automatic-mixed-precision-training)
  - 9.1 Introduction to AMP
  - 9.2 Autocast
  - 9.3 GradScaler
  - 9.4 Source Code
  - 9.5 Execution
- [10. Part D – Batch Size Comparison](#10-part-d--batch-size-comparison)
- [11. Results](#11-results)
- [12. Performance Analysis](#12-performance-analysis)
  - [12.6 Experimental Screenshots](#126-experimental-screenshots)
- [13. Troubleshooting](#13-troubleshooting)
- [14. Conclusion](#14-conclusion)
- [15. Author](#15-author)

---

# 1. Problem Statement

Deep learning models require significant computational resources and GPU memory, especially when training on large datasets.

Traditional Full Precision (FP32) training uses 32-bit floating-point numbers for computations.

Mixed Precision Training combines different numerical precisions, such as FP16 and FP32, to improve computational efficiency and reduce GPU memory consumption.

For this experiment, a Convolutional Neural Network (CNN) is trained using the CIFAR-10 image classification dataset.

The model is trained using:

- Full Precision (FP32)
- Automatic Mixed Precision (AMP)

The performance of both approaches is compared based on training time, GPU memory consumption and model accuracy.

---

# 2. Objectives

The objectives of this experiment are:

1. To understand Full Precision (FP32) training.
2. To understand Mixed Precision Training.
3. To implement Automatic Mixed Precision using PyTorch.
4. To understand the working of autocast.
5. To understand the purpose of GradScaler.
6. To train a CNN using the CIFAR-10 dataset.
7. To compare FP32 and AMP training performance.
8. To measure GPU memory consumption.
9. To study the effect of different batch sizes.
10. To generate performance comparison graphs.

---

# 3. Components and Configuration

## 3.1 Hardware Requirements

| Component | Configuration |
|---|---|
| Host System | Windows 10/11 |
| Operating System | Ubuntu through WSL2 |
| Processor | Multi-core CPU |
| RAM | Sufficient memory for training |
| GPU | NVIDIA CUDA-compatible GPU |
| GPU Memory | Sufficient for selected batch size |

## 3.2 Software Requirements

| Software | Purpose |
|---|---|
| Windows | Host operating system |
| WSL2 | Linux environment |
| Ubuntu | Python execution environment |
| Python | Programming language |
| PyTorch | Deep learning framework |
| Torchvision | Dataset and image transformations |
| CUDA | GPU acceleration |
| Matplotlib | Performance graphs |
| Pandas | Results analysis |
| Git | Version control |
| GitHub | Source code repository |

## 3.3 Dataset

**CIFAR-10 Dataset**

CIFAR-10 is an image classification dataset containing:

- 60,000 colour images.
- 50,000 training images.
- 10,000 testing images.
- 10 different image classes.
- Image dimensions of 32 × 32 pixels.
- 3 colour channels (RGB).

The ten classes are:

1. Airplane
2. Automobile
3. Bird
4. Cat
5. Deer
6. Dog
7. Frog
8. Horse
9. Ship
10. Truck

---

# 4. Problem Definition

The experiment uses the CIFAR-10 dataset to train a CNN model.

The same model architecture and dataset are used for both FP32 and AMP training.

### FP32 Training

- Uses 32-bit floating-point precision.
- Performs computations using full precision.
- Generally requires more GPU memory.

### AMP Training

- Uses a combination of lower and full precision.
- Uses autocast to select suitable numerical precision.
- Uses GradScaler to reduce gradient underflow during FP16 training.
- Can improve GPU training efficiency.

The following performance metrics are measured:

- Training time
- Peak GPU memory usage
- Test accuracy
- Batch-size performance

---

# 5. System Architecture

The experiment uses two training approaches.

```text
             CIFAR-10 Dataset
                     |
                     v
              Data Preprocessing
                     |
                     v
                CNN Model
                     |
             +-------+-------+
             |               |
             v               v
        FP32 Training    AMP Training
             |               |
             v               v
       Full Precision     Autocast
                             |
                             v
                         GradScaler
             |               |
             +-------+-------+
                     |
                     v
              Model Evaluation
                     |
                     v
             Performance Metrics
                     |
                     v
              Results Comparison
                     |
                     v
              Comparison Graphs
```

## 5.1 FP32 Architecture

```text
CIFAR-10 Dataset
       |
       v
Data Loader
       |
       v
CNN Model
       |
       v
FP32 Forward Pass
       |
       v
Loss Calculation
       |
       v
Backward Propagation
       |
       v
Optimizer Update
       |
       v
Model Evaluation
```

## 5.2 AMP Architecture

```text
CIFAR-10 Dataset
       |
       v
Data Loader
       |
       v
CNN Model
       |
       v
Autocast Context
       |
       v
Mixed Precision Forward Pass
       |
       v
Loss Calculation
       |
       v
GradScaler
       |
       v
Backward Propagation
       |
       v
Optimizer Update
       |
       v
Model Evaluation
```

---

# 6. Overall Execution Flow

```text
WSL2 Ubuntu
     |
     v
Python Environment Setup
     |
     v
PyTorch Installation
     |
     v
GPU and CUDA Verification
     |
     v
CIFAR-10 Dataset Loading
     |
     v
CNN Model Creation
     |
     +-------------------+
     |                   |
     v                   v
 FP32 Training       AMP Training
     |                   |
     +---------+---------+
               |
               v
       Performance Measurement
               |
               v
        Batch Size Comparison
               |
               v
          Results CSV
               |
               v
       Performance Graphs
               |
               v
        Final Comparison
```

---

# 7. Part A – Environment and GPU Verification

## 7.1 Prerequisites

Requirements:

- Windows 10/11
- WSL2
- Ubuntu
- Python 3
- PyTorch
- NVIDIA GPU for CUDA-based experiments
- Internet connection for downloading CIFAR-10

## 7.2 Python Setup

Open WSL Ubuntu.

Navigate to the experiment directory:

```bash
cd ~/5th-sem-labs/"PGC-Experiment-8-Mixed Precision Model Training"
```

Create a virtual environment:

```bash
python3 -m venv .venv
```

Activate it:

```bash
source .venv/bin/activate
```

Install the required libraries:

```bash
pip install -r requirements.txt
```

## 7.3 PyTorch and CUDA Verification

Check PyTorch and CUDA availability:

```bash
python3 step0_check.py
```

The program checks:

- PyTorch version
- CUDA availability
- GPU device name
- CUDA version

**Note:** CUDA training requires a supported NVIDIA GPU and a correctly configured WSL GPU environment.

---

# 8. Part B – FP32 Model Training

FP32 stands for 32-bit floating-point precision.

In this approach, the model performs training using full precision.

## 8.1 Configuration

| Parameter | Value |
|---|---|
| Dataset | CIFAR-10 |
| Model | Simple CNN |
| Precision | FP32 |
| Batch Size | 128 |
| Epochs | 3 |
| Optimizer | Adam |
| Loss Function | Cross Entropy Loss |

## 8.2 Source Code

The FP32 training source code is available in:

```text
step2_fp32.py
lab_common.py
```

The program performs:

1. CIFAR-10 dataset loading.
2. Image preprocessing.
3. CNN model creation.
4. Forward propagation.
5. Loss calculation.
6. Backward propagation.
7. Optimizer update.
8. Model evaluation.
9. Performance measurement.

## 8.3 Compilation and Execution

Python programs do not require separate compilation.

Execute:

```bash
python3 step2_fp32.py
```

The program records:

- Training time
- Peak GPU memory usage
- Test accuracy

The results are saved in:

```text
results.csv
```

---

# 9. Part C – Automatic Mixed Precision Training

Automatic Mixed Precision (AMP) improves training efficiency by using different numerical precisions during computation.

It is supported by PyTorch.

## 9.1 Introduction to AMP

AMP combines lower precision and full precision operations.

It can reduce GPU memory usage and improve training performance on compatible GPUs.

## 9.2 Autocast

Autocast automatically selects the appropriate floating-point precision for operations.

Example:

```python
with torch.amp.autocast(device_type="cuda"):
    outputs = model(images)
    loss = criterion(outputs, labels)
```

Advantages:

- Automatically selects precision.
- Reduces manual precision conversion.
- Can improve GPU performance.
- Reduces memory consumption for suitable operations.

## 9.3 GradScaler

GradScaler is used with FP16 mixed precision training.

It scales the loss before backward propagation to help prevent gradient underflow.

Example:

```python
scaler.scale(loss).backward()
scaler.step(optimizer)
scaler.update()
```

Advantages:

- Helps prevent gradient underflow.
- Maintains numerical stability.
- Supports mixed precision training.

## 9.4 Source Code

The AMP source code is available in:

```text
step3_see_autocast.py
step3_amp.py
lab_common.py
```

## 9.5 Execution

First, demonstrate autocast:

```bash
python3 step3_see_autocast.py
```

Then perform AMP training:

```bash
python3 step3_amp.py
```

The program uses:

- Autocast
- GradScaler
- CNN model
- CIFAR-10 dataset

The performance results are saved in `results.csv`.

---

# 10. Part D – Batch Size Comparison

Batch size is the number of training samples processed before updating the model parameters.

The experiment compares different batch sizes.

## 10.1 Batch Size Configuration

| Batch Size | Training Mode |
|---|---|
| 32 | FP32 and AMP |
| 64 | FP32 and AMP |
| 128 | FP32 and AMP |
| 256 | FP32 and AMP |

## 10.2 Source Code

The source code is available in:

```text
step4_batch_sweep.py
lab_common.py
```

The program:

1. Selects different batch sizes.
2. Performs FP32 training.
3. Performs AMP training.
4. Measures training time.
5. Measures peak GPU memory.
6. Calculates test accuracy.
7. Saves results in CSV format.

## 10.3 Execution

```bash
python3 step4_batch_sweep.py
```

The results are stored in:

```text
results.csv
```

---

# 11. Results

The experiment compares FP32 and AMP training.

The following metrics are recorded:

| Metric | Description |
|---|---|
| Training Time | Time required to train the model |
| GPU Memory | Peak GPU memory allocated |
| Accuracy | Percentage of correctly classified test images |
| Batch Size | Number of images processed per batch |

## 11.1 Results Table

**Actual values will be filled after running the experiment.**

| Training Mode | Batch Size | Training Time | GPU Memory | Accuracy |
|---|---:|---:|---:|---:|
| FP32 | 128 | Pending | Pending | Pending |
| AMP | 128 | Pending | Pending | Pending |

## 11.2 Batch Size Results

| Batch Size | FP32 Time | AMP Time | FP32 Memory | AMP Memory |
|---|---|---|---|---|
| 32 | Pending | Pending | Pending | Pending |
| 64 | Pending | Pending | Pending | Pending |
| 128 | Pending | Pending | Pending | Pending |
| 256 | Pending | Pending | Pending | Pending |

---

# 12. Performance Analysis

## 12.1 Training Time Comparison

Training time measures the total time required to train the model.

A lower training time indicates faster execution.

## 12.2 GPU Memory Comparison

GPU memory consumption indicates the amount of GPU memory required during training.

Mixed precision can reduce memory consumption by using lower-precision representations for suitable operations.

## 12.3 Accuracy Comparison

Accuracy measures the percentage of correctly classified images.

Formula:

```text
Accuracy = (Correct Predictions / Total Predictions) × 100
```

## 12.4 Performance Graphs

The comparison program is available in:

```text
step5_compare.py
```

Execute:

```bash
python3 step5_compare.py
```

The program generates:

```text
training_time.png
gpu_memory.png
accuracy.png
```

These graphs compare the performance of FP32 and AMP for different batch sizes.

## 12.5 Observations

The following observations will be recorded after execution:

1. Difference in FP32 and AMP training time.
2. Difference in GPU memory consumption.
3. Difference in model accuracy.
4. Effect of increasing batch size.
5. Overall performance of mixed precision training.

---

## 12.6 Experimental Screenshots

The following screenshots document the environment verification, FP32 baseline training, Automatic Mixed Precision (AMP) training, batch-size experiments, and performance comparisons.

### 1. GPU and Environment Verification

**NVIDIA GPU Status**

![NVIDIA SMI Status](screenshots/01_nvidia_smi_status.png)

**Step 0 – Environment Check**

![Environment Check](screenshots/02_step0_env_check.png)

**Common Lab Setup**

![Common Lab Setup](screenshots/03_lab_common_setup.png)

### 2. FP32 and AMP Training

**FP32 Baseline Training**

![FP32 Baseline](screenshots/04_step2_fp32_baseline.png)

**AMP Baseline Training**

![AMP Baseline](screenshots/05_step3_amp_baseline.png)

### 3. Batch-Size Experiments

**Batch-Size Sweep: 32–256**

![Batch Sweep 32 to 256](screenshots/06_step4_batch_sweep_32_256.png)

**FP32 vs AMP Comparison: Batch Sizes 32–256**

![Comparison 32 to 256](screenshots/07_step5_compare_32_256.png)

**Performance Comparison Chart: Batch Sizes 32–256**

![Comparison Chart 32 to 256](screenshots/08_comparison_chart_32_256.png)

**Batch-Size Sweep: 512–2048**

![Batch Sweep 512 to 2048](screenshots/09_step4_batch_sweep_512_2048.png)

**FP32 vs AMP Comparison: All Batch Sizes**

![Comparison All Batch Sizes](screenshots/10_step5_compare_all_batches.png)

**Performance Comparison Chart: All Batch Sizes**

![Comparison Chart All Batch Sizes](screenshots/11_comparison_chart_all_batches.png)

These screenshots provide visual evidence of the environment checks, training runs, batch-size sweeps, and generated comparisons. The numerical results should be interpreted using the actual output produced by the experiment on the machine used for testing.

---

# 13. Troubleshooting

| Problem | Solution |
|---|---|
| Python not found | Install Python 3 |
| pip not found | Install python3-pip |
| PyTorch import error | Install requirements |
| CUDA unavailable | Verify NVIDIA driver and WSL GPU support |
| GPU not detected | Check GPU visibility from Windows and WSL |
| Out of memory | Reduce batch size |
| Dataset download fails | Check internet connection |
| Matplotlib error | Install matplotlib |
| Pandas error | Install pandas |
| CUDA training error | Verify PyTorch CUDA compatibility |

---

# 14. Conclusion

This experiment demonstrates Mixed Precision Model Training using PyTorch and Automatic Mixed Precision.

A CNN model is trained using the CIFAR-10 dataset with two approaches:

- Full Precision (FP32)
- Automatic Mixed Precision (AMP)

The experiment evaluates training time, GPU memory usage and model accuracy.

Different batch sizes are also compared to understand their effect on training performance.

The experiment demonstrates how mixed precision can improve computational efficiency and reduce memory requirements while maintaining model accuracy on compatible hardware.

---

# 15. Author

**Krupa Akki**

B.E. Computer Science and Engineering (Artificial Intelligence)

K.L.E. Technological University, Hubli

---

# Repository Structure

```text
PGC-Experiment-8-Mixed Precision Model Training/
│
├── README.md
├── requirements.txt
├── .gitignore
│
├── step0_check.py
├── lab_common.py
├── step2_fp32.py
├── step3_see_autocast.py
├── step3_amp.py
├── step4_batch_sweep.py
├── step5_compare.py
│
├── results.csv              (Generated after execution)
├── training_time.png        (Generated after execution)
├── gpu_memory.png           (Generated after execution)
├── accuracy.png             (Generated after execution)
│
├── data/                    (Downloaded CIFAR-10 dataset)
│
└── screenshots/             (Experiment screenshots)
```

---

**Note:** Source code has been prepared, but training results, CSV data and graphs must be generated by executing the experiment. No measured results are claimed in this documentation.
