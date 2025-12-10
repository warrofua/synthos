# Running Synthos with llama.cpp (Local LLM)

## Setup for M4 Mac (16GB RAM)

### 1. Model - Already Configured! ✅

You have **Qwen3 Vision-Language 8B (Q4_K_M)** in the project root:
- File: `Qwen3VL-8B-Instruct-Q4_K_M.gguf` (4.7GB)
- Model: Qwen3 8B with vision capabilities
- Quantization: Q4_K_M (perfect for 16GB RAM)
- Ready to use!

### 2. Start llama.cpp Server

**Terminal 1** (keep this running):
```bash
./start_llama_server.sh
```

Wait for: `llama server listening at http://0.0.0.0:8080`

### 3. Run Synthos CLI

**Terminal 2**:
```bash
python3 synthos_cli.py
```

## Quick Test

In the Synthos CLI:
```
list                          # See your existing entities
load Vera                     # Load an existing entity
perceive Hello consciousness  # Test perception
reflect                       # Test reflection
```

## Model Recommendations for 16GB RAM

| Model | Size | Speed | Quality | Best For |
|-------|------|-------|---------|----------|
| Qwen 2.5 7B Q4 | ~4GB | Medium | High | Reasoning, meta-reflection |
| Llama 3.2 8B Q4 | ~4.5GB | Medium | High | General conversation |
| Mistral 7B Q4 | ~4GB | Fast | Good | Quick responses |
| Phi-3 Mini Q4 | ~2GB | Very Fast | Medium | Testing, low RAM |

## Performance Tips

- **Use Q4_K_M quantization** - best balance of quality/speed for 16GB
- **Enable Metal** - llama.cpp uses `-ngl 99` to offload all layers to GPU
- **Context size** - 4096 is good balance, 8192+ may slow down
- **Flash attention** - use `--flash-attn` flag for speed boost

## Troubleshooting

**"Connection refused"**:
- Check llama-server is running: `curl http://localhost:8080/health`
- Check port: `lsof -i :8080`

**"Out of memory"**:
- Try smaller model (Phi-3 Mini)
- Reduce context: `-c 2048`
- Use more aggressive quantization (Q3_K_M)

**Slow responses**:
- Ensure Metal is enabled (check llama-server output for "BLAS = 1")
- Reduce context size
- Try Mistral 7B (faster than Qwen/Llama)

## Current Configuration

Synthos is configured to connect to:
- **URL**: `http://localhost:8080/v1`
- **Compatible with**: Any OpenAI-compatible endpoint
- **Model name**: Not required (llama.cpp ignores this)
