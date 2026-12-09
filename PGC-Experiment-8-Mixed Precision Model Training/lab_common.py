import csv
import os
import time

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader
from torchvision import datasets, transforms


RESULTS_FILE = "results.csv"
EPOCHS = 3


class SimpleCNN(nn.Module):
    def __init__(self):
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv2d(3, 32, 3, padding=1),
            nn.ReLU(),
            nn.MaxPool2d(2),
            nn.Conv2d(32, 64, 3, padding=1),
            nn.ReLU(),
            nn.MaxPool2d(2)
        )
        self.classifier = nn.Sequential(
            nn.Flatten(),
            nn.Linear(64 * 8 * 8, 128),
            nn.ReLU(),
            nn.Linear(128, 10)
        )

    def forward(self, x):
        return self.classifier(self.features(x))


def get_loaders(batch_size):
    transform = transforms.Compose([
        transforms.ToTensor(),
        transforms.Normalize(
            (0.4914, 0.4822, 0.4465),
            (0.2470, 0.2435, 0.2616)
        )
    ])

    train_data = datasets.CIFAR10(
        root="./data", train=True, download=True,
        transform=transform
    )
    test_data = datasets.CIFAR10(
        root="./data", train=False, download=True,
        transform=transform
    )

    train_loader = DataLoader(
        train_data, batch_size=batch_size, shuffle=True,
        num_workers=2, pin_memory=torch.cuda.is_available()
    )
    test_loader = DataLoader(
        test_data, batch_size=batch_size, shuffle=False,
        num_workers=2, pin_memory=torch.cuda.is_available()
    )
    return train_loader, test_loader


def train_model(batch_size=128, use_amp=False, epochs=EPOCHS):
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA GPU is required for this experiment.")

    device = torch.device("cuda")
    train_loader, test_loader = get_loaders(batch_size)

    model = SimpleCNN().to(device)
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=0.001)
    scaler = torch.amp.GradScaler("cuda", enabled=use_amp)

    torch.cuda.reset_peak_memory_stats()
    torch.cuda.synchronize()
    start = time.time()

    for epoch in range(epochs):
        model.train()
        total_loss = 0.0

        for images, labels in train_loader:
            images = images.to(device, non_blocking=True)
            labels = labels.to(device, non_blocking=True)
            optimizer.zero_grad(set_to_none=True)

            with torch.amp.autocast(
                device_type="cuda", enabled=use_amp
            ):
                outputs = model(images)
                loss = criterion(outputs, labels)

            scaler.scale(loss).backward()
            scaler.step(optimizer)
            scaler.update()
            total_loss += loss.item()

        print(
            f"Epoch {epoch + 1}/{epochs}, "
            f"Loss: {total_loss / len(train_loader):.4f}"
        )

    torch.cuda.synchronize()
    training_time = time.time() - start
    peak_memory = torch.cuda.max_memory_allocated() / (1024 ** 2)

    model.eval()
    correct = 0
    total = 0

    with torch.no_grad():
        for images, labels in test_loader:
            images = images.to(device, non_blocking=True)
            labels = labels.to(device, non_blocking=True)

            with torch.amp.autocast(
                device_type="cuda", enabled=use_amp
            ):
                outputs = model(images)

            predictions = outputs.argmax(dim=1)
            total += labels.size(0)
            correct += (predictions == labels).sum().item()

    accuracy = 100.0 * correct / total

    return {
        "mode": "AMP" if use_amp else "FP32",
        "batch_size": batch_size,
        "epochs": epochs,
        "time_seconds": round(training_time, 2),
        "peak_memory_mb": round(peak_memory, 2),
        "accuracy": round(accuracy, 2)
    }


def save_result(result):
    fields = [
        "mode", "batch_size", "epochs",
        "time_seconds", "peak_memory_mb", "accuracy"
    ]

    file_exists = os.path.exists(RESULTS_FILE)

    with open(RESULTS_FILE, "a", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields)

        if not file_exists:
            writer.writeheader()

        writer.writerow(result)

    print("Saved result:", result)
