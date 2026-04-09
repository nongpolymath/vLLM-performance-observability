# vLLM Concurrency & Scaling Validation — RTX 3050 4GB

## Environment
- GPU: NVIDIA RTX 3050 4GB, WSL2 Ubuntu 22.04, CUDA 12.9
- Model: TheBloke/TinyLlama-1.1B-Chat-v1.0-GPTQ (4-bit GPTQ)
- vLLM flags: `--gpu-memory-utilization 0.75 --enforce-eager --quantization gptq --max-model-len 1024`

## Benchmark Results (5 runs each, 32-token output)
| Concurrency | Avg Latency | P99 Latency | Aggregate Throughput | Scaling Efficiency |
|-------------|-------------|-------------|---------------------|-------------------|
| 1 request   | 901 ms      | 901 ms      | 35.5 tok/s          | 1.0x (baseline)   |
| 3 requests  | 688 ms      | 689 ms      | 139.0 tok/s         | 3.9x              |
| 5 requests  | 771 ms      | 774 ms      | 206.3 tok/s         | 5.8x              |

## Key Insights
**Continuous batching works**: 5.8x throughput gain with *reduced* average latency (901ms → 771ms)  
**Compute-bound scaling**: GPU utilization stayed high (85-95%); VRAM usage remained stable (~2.9GB)  
**Production implication**: For small models on consumer hardware, prioritize GPU utilization monitoring over KV cache alerts  

## Observability Validation
- Instrumented vLLM's native `/metrics` endpoint with Prometheus  
- Validated metric emission under load: `vllm:num_requests_running`, `vllm:gpu_cache_usage_perc`, `vllm:generation_tokens_total`  
- Derived alerting thresholds: `gpu_cache_usage_perc > 85%` → OOM risk; `num_requests_running > 10` → scale out  

## Test Strategy Framework (4 Layers)
1. **Correctness**: Parity testing vs. reference HuggingFace pipeline on curated prompts  
2. **Performance**: Concurrency scaling + resource profiling ← *this validation*  
3. **Failure modes**: OOM injection, context truncation, malformed inputs, model weight corruption  
4. **Observability**: Real-time metric correlation + alerting threshold derivation + structured logging