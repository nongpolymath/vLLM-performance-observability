#!/usr/bin/env python3
import time, requests, statistics, concurrent.futures, json

URL = "http://localhost:8000/v1/chat/completions"
MODEL = "TheBloke/TinyLlama-1.1B-Chat-v1.0-GPTQ"

def make_request(req_id):
    start = time.time()
    try:
        resp = requests.post(URL, json={
            "model": MODEL,
            "messages": [{"role": "user", "content": f"Req {req_id}: Explain AI in 1 sentence."}],
            "max_tokens": 32,
            "temperature": 0.1
        }, timeout=90)
        data = resp.json()
        if "error" in data:
            return {"req_id": req_id, "status": "error", "msg": data["error"]["message"]}
        tokens = data["usage"]["completion_tokens"]
        return {"req_id": req_id, "status": "ok", "latency_ms": (time.time()-start)*1000, "tokens": tokens}
    except Exception as e:
        return {"req_id": req_id, "status": "fail", "error": str(e)}

def test_concurrency(workers):
    print(f"\nConcurrency: {workers} simultaneous requests")
    wall_start = time.time()
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as ex:
        futures = [ex.submit(make_request, i) for i in range(workers)]
        results = [f.result() for f in concurrent.futures.as_completed(futures)]
    wall_time = time.time() - wall_start
    
    success = [r for r in results if r["status"] == "ok"]
    if not success:
        print(f"All {workers} requests failed")
        return
    
    latencies = [r["latency_ms"] for r in success]
    total_tokens = sum(r["tokens"] for r in success)
    print(f"Completed: {len(success)}/{workers}")
    print(f"Avg latency: {statistics.mean(latencies):.0f}ms | P99: {sorted(latencies)[int(0.99*len(latencies))]:.0f}ms")
    print(f"Aggregate throughput: {total_tokens/wall_time:.1f} tok/s")
    print(f"Wall time for all requests: {wall_time:.2f}s")
    return latencies, wall_time

for w in [1, 3, 5]:
    test_concurrency(w)
    time.sleep(2)  # Let VRAM settle