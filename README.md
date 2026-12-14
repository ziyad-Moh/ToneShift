# ToneShift

## AI-Powered Bilingual Workplace Email Transformation

ToneShift is an academic NLP system that transforms Arabic
and English workplace messages into professional emails
while attempting to preserve meaning and essential facts.

The system supports clarification, explicit confirmation,
email revision, fact verification, and multi-turn interaction.

## Team

- Khalaf Mesfer Aldoosri
- Abdulrahman Ibrahim Aljabir
- Abdulkhaliq Mohammed Alghamdi
- Ziyad Alshamrani

KAUST Academy - Artificial Intelligence Diploma

## System Architecture

1. User input
2. Information analysis
3. Clarification and confirmation
4. Qwen3-4B with QLoRA adapter
5. Fact and structure verification
6. Professional email generation
7. Multi-turn revision

Technologies: LangGraph, FastAPI, Streamlit, PyTorch,
Transformers, PEFT, and bitsandbytes.

## Model and Fine-Tuning

- Base model: Qwen/Qwen3-4B
- Fine-tuning method: QLoRA
- Quantization: 4-bit NF4
- LoRA rank: 16
- LoRA alpha: 32
- LoRA dropout: 0.05
- Training examples: 20
- Validation examples: 5
- Training epochs: 3
- Trainable parameters: 33,030,144
- Training environment: Kaggle Tesla T4 GPUs

## Hugging Face Model

https://huggingface.co/Ziyad-Moh/ToneShift-Qwen3-4B

The adapter repository is private.
Authorized access is required to download the adapter.
Model weights are excluded from GitHub.

## Preliminary Evaluation

The candidate golden test set contains 20 bilingual examples.
Results are provisional and require independent human review.

| Model | Fact F1 (%) | Overall Success (%) |
|---|---:|---:|
| Qwen3-4B Base | 84.48 | 60 |
| Qwen3-4B Fine-Tuned | 70.48 | 30 |
| Qwen3-8B Teacher | 58.95 | 20 |
| ToneShift V10 | 66.00 | 40 |

The fine-tuned model did not outperform the base model
in this preliminary evaluation.

Additional development results:

- Multi-turn success: 5/6 scenarios (83.33%).
- Adversarial diagnostic success: 7/10 cases (70%).
- Fresh Kaggle standalone inference: 39/39 checks.

These results represent different evaluation protocols
and must not be interpreted as a single accuracy score.

## Local Deployment

Requirements:

- Compatible Python environment.
- CUDA-enabled NVIDIA GPU.
- Authorized access to the trained adapter.

Install observed dependencies:

    pip install -r requirements-observed.txt

Download the authorized adapter files from Hugging Face
and place them inside the adapter directory.

Check the environment:

    python check_environment.py

Launch the application:

    python launch_toneshift.py --adapter-path ./adapter

See README_LOCAL.md for additional instructions.

Standalone inference was verified in a fresh Kaggle process.
Physical local-machine execution remains pending.

## Repository Structure

- toneshift_runtime.py: NLP and LangGraph workflow.
- model_loader.py: Base model and adapter loading.
- standalone_backend.py: FastAPI backend.
- launch_toneshift.py: Application launcher.
- frontend/: Streamlit user interface.
- requirements-observed.txt: Observed dependencies.
- standalone_config.json: Application configuration.
- check_environment.py: Environment diagnostics.

## Limitations

- Small fine-tuning dataset.
- Preliminary AI-assisted evaluation.
- Independent human verification remains pending.
- Dataset provenance and permissions require review.
- Automated validation may produce incorrect approvals.
- GPU memory and inference latency constraints.
- Human review is recommended before sending emails.

## Sources and Attribution

Base model: https://huggingface.co/Qwen/Qwen3-4B

The upstream Qwen3-4B model uses Apache License 2.0.
This does not establish the license of the entire project.

Raw datasets and model weights are not distributed here.
AI-assisted development and evaluation tools were used.

## Project Status

Academic research prototype.
Not validated for production deployment.
