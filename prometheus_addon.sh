# Update prometheus.yml to use host.docker.internal
cat > prometheus.yml << EOF
global:
  scrape_interval: 5s
scrape_configs:
  - job_name: 'vllm'
    static_configs:
      - targets: ['host.docker.internal:8000']
EOF

# 2. Clean up old container
docker stop prometheus 2>/dev/null && docker rm prometheus 2>/dev/null || true

# Run container WITHOUT --network host (use port forwarding)
docker run -d --name prometheus \
  -p 9090:9090 \
  -v $(pwd)/prometheus.yml:/etc/prometheus/prometheus.yml \
  prom/prometheus:latest