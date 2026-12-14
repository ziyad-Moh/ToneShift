
import sys
import platform
import importlib.metadata

from pathlib import Path


def main():

    print("=" * 60)
    print("ToneShift Local Environment Check")
    print("=" * 60)

    print("Python:", sys.version)
    print("Platform:", platform.platform())

    required = [
        "torch",
        "transformers",
        "peft",
        "accelerate",
        "bitsandbytes",
        "langgraph",
        "streamlit",
        "fastapi",
        "uvicorn"
    ]

    missing = []

    for package in required:

        try:

            version = importlib.metadata.version(
                package
            )

            print(f"[PASS] {package}: {version}")

        except importlib.metadata.PackageNotFoundError:

            missing.append(package)

            print(f"[FAIL] Missing package: {package}")

    if missing:
        return 1

    import torch

    if not torch.cuda.is_available():

        print("[FAIL] CUDA is unavailable.")

        print(
            "The evaluated NF4 configuration "
            "requires a compatible CUDA runtime."
        )

        return 1

    print("[PASS] CUDA available")

    for index in range(torch.cuda.device_count()):

        properties = torch.cuda.get_device_properties(
            index
        )

        print(
            "GPU:",
            properties.name,
            "| VRAM:",
            round(
                properties.total_memory / 1024**3,
                2
            ),
            "GiB"
        )

    if len(sys.argv) > 1:

        adapter = Path(sys.argv[1])

        required_files = [
            "adapter_config.json",
            "adapter_model.safetensors"
        ]

        for filename in required_files:

            if not (adapter / filename).is_file():

                print(
                    "[FAIL] Missing adapter file:",
                    filename
                )

                return 1

        print("[PASS] Adapter files available")

    print(
        "Environment check completed. "
        "Successful model loading and full application "
        "execution must still be tested."
    )

    return 0


if __name__ == "__main__":

    raise SystemExit(main())
