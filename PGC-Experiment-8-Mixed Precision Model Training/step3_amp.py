from lab_common import train_model, save_result

if __name__ == "__main__":
    print("Starting Automatic Mixed Precision training...")
    result = train_model(batch_size=128, use_amp=True)
    save_result(result)
