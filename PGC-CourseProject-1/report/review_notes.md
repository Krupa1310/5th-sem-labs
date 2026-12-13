# Review Notes

## Problem statement
Reduction operations such as maximum, sum, mean, and variance are central to Softmax and LayerNorm. This project investigates whether warp-level reductions can reduce synchronization and shared-memory overhead compared with a conventional block-wide shared-memory reduction.

## Key concepts to explain
- A CUDA warp contains 32 threads.
- `__shfl_down_sync` allows threads in a warp to exchange register values without using shared memory.
- A block contains multiple warps. This project first reduces within each warp, then combines the eight warp partial results.
- Softmax requires a maximum reduction for numerical stability and a sum reduction for normalization.
- LayerNorm requires a sum reduction for mean and a second sum reduction for variance.
- The same input and test dimensions are used for the basic and warp-level kernels.

## Do not fill in fabricated results
Copy actual timing and error values from `results/performance.csv` after running the program. Discuss which implementation is faster for each tested shape; warp-level reductions are not guaranteed to win for every size or GPU.
