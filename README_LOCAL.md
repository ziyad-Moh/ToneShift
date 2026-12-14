
# ToneShift - Standalone Local Application

## Overview

ToneShift transforms Arabic and English workplace messages
into professional emails while preserving essential facts.

The standalone application contains the recovered runtime,
the trained QLoRA adapter, FastAPI backend, Streamlit
frontend, and selected multi-turn conversation safeguards.

## Selected Architecture

- Base model: Qwen/Qwen3-4B
- Fine-tuning: QLoRA
- Quantization: 4-bit NF4
- Main workflow: V10
- Multi-turn workflow: V3
- Missing-information detector: V4
- Semantic revision: V6
- Controlled generation: V5
- Backend: FastAPI
- Frontend: Streamlit

## Hardware Requirements

The evaluated implementation uses CUDA-compatible
4-bit bitsandbytes model loading.

The original training environment used two Tesla T4 GPUs.

A compatible NVIDIA CUDA environment is recommended.
Actual minimum VRAM requirements on a single GPU have
not yet been independently established.

CPU-only and Apple Silicon execution have not been
verified for the evaluated NF4 configuration.

Changing the model format or quantization requires
additional compatibility and quality evaluation.

## Installation

Create a dedicated Python virtual environment.

Install a PyTorch build compatible with the local
operating system, NVIDIA driver, and CUDA environment.

The requirements-observed.txt file records the package
versions observed in the original Kaggle environment.
It is an environment record, not a universally verified
cross-platform installation lockfile.

Install compatible versions of the remaining dependencies.

The Qwen3-4B base model must be available locally or
downloadable from Hugging Face. The trained adapter is
included in the application package.

## Structural Test

Run:

    python launch_toneshift.py --structural-only

This starts the backend and frontend without loading
the language model. Email generation is disabled.

## Full Application

Run:

    python launch_toneshift.py

The launcher initializes the trained model, starts
the FastAPI backend, and opens the Streamlit service.

Open the following address in a web browser:

    http://127.0.0.1:8501

To change the ports:

    python launch_toneshift.py --api-port 8001 --frontend-port 8502

To use another adapter location:

    python launch_toneshift.py --adapter-path /path/to/adapter

## Application Workflow

1. Enter an Arabic or English workplace message.
2. Answer clarification questions when essential facts
   are missing.
3. Explicitly confirm proposed clarification answers.
4. Review the generated professional email.
5. Request stylistic or factual revisions.
6. Confirm or reject proposed factual changes.
7. Review the final email before using it.

## Safety and Limitations

The application is a research prototype.

Automated validation does not guarantee factual accuracy.
All generated emails require human review.

The application does not automatically send emails.

Conversation memory is temporary and is not designed
for persistent production storage.

The API binds to localhost and uses a runtime-generated
authentication token.

Structural backend and HTTP frontend tests do not
establish successful model inference or visual usability.

Physical local execution, fresh model loading, complete
standalone inference, and independent human evaluation
must be verified separately.
