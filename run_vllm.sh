#!/bin/bash

python -m vllm.entrypoints.openai.api_server \
    --model Qwen/Qwen3-Coder-30B-A3B-Instruct \
    --port 8000 \
    --max-model-len 2048 \
    --gpu-memory-utilization 0.90 \
    --enforce-eager