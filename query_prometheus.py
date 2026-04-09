#!/usr/bin/env python3
import requests, time, sys, urllib.parse

PROMETHEUS = "http://localhost:9090"

def query_promql(promql):
    """Query Prometheus with proper URL encoding"""
    url = f"{PROMETHEUS}/api/v1/query"
    params = {"query": promql}
    try:
        resp = requests.get(url, params=params, timeout=10)
        if resp.status_code != 200:
            print(f"HTTP {resp.status_code}: {resp.text[:200]}", file=sys.stderr)
            return None
        data = resp.json()
        if data.get("status") != "success":
            print(f"Prometheus error: {data.get('error')}", file=sys.stderr)
            return None
        return data["data"]["result"]
    except Exception as e:
        print(f"Request failed: {e}", file=sys.stderr)
        return None

# Use label matcher syntax (avoids colon escaping issues)
metrics = {
    "Peak requests": 'max_over_time({__name__="vllm:num_requests_running"}[5m])',
    "Peak GPU cache %": 'max_over_time({__name__="vllm:gpu_cache_usage_perc"}[5m])',
    "Avg throughput (tok/s)": 'avg_over_time(rate({__name__="vllm:generation_tokens_total"}[10s])[5m:])'
}

print("🔍 Querying Prometheus (label-matcher syntax)...")
for label, promql in metrics.items():
    results = query_promql(promql)
    if results and results[0].get("value"):
        value = float(results[0]["value"][1])
        print(f"{label}: {value:.1f}")
    else:
        print(f"{label}: No data (try running load test while querying)")