#!/bin/bash
# Start llama.cpp server for Synthos
# Optimized for M4 Mac with 16GB RAM

# Get the project root directory (parent of scripts/)
PROJECT_ROOT="$(cd "$(dirname "$0")/.." && pwd)"

# Use the Qwen3 Vision-Language model from local vlm files directory
MODEL="${MODEL:-$PROJECT_ROOT/local vlm files/Qwen3VL-8B-Instruct-Q4_K_M.gguf}"
MMPROJ="${MMPROJ:-$PROJECT_ROOT/local vlm files/mmproj-Qwen3VL-8B-Instruct-F16.gguf}"

echo "Starting llama.cpp server for Synthos..."
echo "Model: $MODEL"
echo "MMProj: $MMPROJ"
echo "Server will be at: http://localhost:8080"
echo ""
echo "Press Ctrl+C to stop"
echo ""

# Start server with optimal settings for M4
# Context size increased to 16384 for vision + text processing
llama-server \
  --model "${MODEL}" \
  --mmproj "${MMPROJ}" \
  --host 0.0.0.0 \
  --port 8080 \
  --ctx-size 16384 \
  --n-gpu-layers 99 \
  --threads 8 \
  --batch-size 512 \
  --flash-attn on \
  --verbose
