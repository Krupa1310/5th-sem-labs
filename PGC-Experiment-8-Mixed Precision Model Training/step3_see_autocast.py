import torch

print("PyTorch Automatic Mixed Precision demonstration")

if torch.cuda.is_available():
    device = "cuda"
    x = torch.randn(1000, 1000, device=device)

    with torch.amp.autocast(device_type="cuda"):
        y = x @ x

    print("Input dtype:", x.dtype)
    print("Output dtype under autocast:", y.dtype)
else:
    print("CUDA is unavailable. Autocast demonstration requires a GPU.")
