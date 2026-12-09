from lab_common import train_model, save_result

if __name__ == "__main__":
    print("Starting FP32 training...")
    result = train_model(batch_size=128, use_amp=False)
    save_result(result)
