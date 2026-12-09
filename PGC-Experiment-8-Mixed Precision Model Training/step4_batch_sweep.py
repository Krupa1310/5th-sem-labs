from lab_common import train_model, save_result

if __name__ == "__main__":
    batch_sizes = [32, 64, 128, 256]

    for batch_size in batch_sizes:
        for use_amp in [False, True]:
            mode = "AMP" if use_amp else "FP32"
            print(f"\nRunning {mode}, batch size {batch_size}")

            result = train_model(
                batch_size=batch_size,
                use_amp=use_amp
            )
            save_result(result)
