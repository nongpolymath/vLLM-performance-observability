#!/usr/bin/env python3
import requests, json, time, sys

PROMETHEUS = "http://localhost:9090" 

def query(q):
    try:
        r = requests.get(f"{PROMETHEUS}/api/v1/query", params={"query": q}, timeout=10)
        if r.status_code == 200 and r.json().get("status") == "success":
            results = r.json()["data"]["result"]
            return [float(res["value"][1]) for res in results if res["value"][1]]
    except: pass
    return []

print("Capturing vLLM metrics from Prometheus...")
print(f"   Endpoint: {PROMETHEUS}\n")

# Trigger a quick request to ensure metrics are emitted
requests.post("http://localhost:8000/v1/chat/completions", 
             json={"model": "TheBloke/TinyLlama-1.1B-Chat-v1.0-GPTQ", 
                   "messages": [{"role": "user", "content": "ping"}], 
                   "max_tokens": 2}, timeout=5)
time.sleep(6)  # Wait for scrape

# Query metrics
metrics = {
    "Peak requests running": f"max_over_time(vllm:num_requests_running[5m])",
    "Peak GPU cache %": f"max_over_time(vllm:gpu_cache_usage_perc[5m])",
    "Avg throughput (tok/s)": f"avg_over_time(rate(vllm:generation_tokens_total[10s])[5m:])"
}

for label, promql in metrics.items():
    values = query(promql)
    if values:
        print(f"{label}: {max(values):.1f}")
    else:
        print(f"{label}: No data (ensure load test is running)")

print("\n Tip: Run benchmark_vllm.py while capturing for peak values.")