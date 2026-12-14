
import os

from pathlib import Path

import torch

from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    BitsAndBytesConfig
)

from peft import PeftModel


def load_toneshift_model(adapter_path):

    adapter_path = Path(adapter_path)

    if not adapter_path.is_dir():

        raise FileNotFoundError(
            f"Adapter directory not found: {adapter_path}"
        )

    if not torch.cuda.is_available():

        raise RuntimeError(
            "The evaluated NF4 runtime requires a compatible "
            "CUDA environment. CPU and Apple Silicon "
            "alternatives require separate validation."
        )

    import json

    config = json.loads(
        (adapter_path / "adapter_config.json")
        .read_text(encoding="utf-8")
    )

    base_model_id = config.get(
        "base_model_name_or_path",
        "Qwen/Qwen3-4B"
    )

    # Credentials, if required, are supplied externally.
    hf_token = os.environ.get("HF_TOKEN") or None

    quantization_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_use_double_quant=True,
        bnb_4bit_compute_dtype=torch.float16
    )

    tokenizer = AutoTokenizer.from_pretrained(
        str(adapter_path),
        token=hf_token,
        trust_remote_code=False
    )

    base_model = AutoModelForCausalLM.from_pretrained(
        base_model_id,
        quantization_config=quantization_config,
        device_map="auto",
        dtype=torch.float16,
        token=hf_token,
        trust_remote_code=False
    )

    model = PeftModel.from_pretrained(
        base_model,
        str(adapter_path),
        is_trainable=False
    )

    model.eval()

    return model, tokenizer
