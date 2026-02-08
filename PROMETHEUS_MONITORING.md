# Prometheus Configuration for Todo App

This document provides sample configurations for setting up Prometheus monitoring for the Todo application.

## Prometheus Configuration File

Create a `prometheus.yml` file with the following configuration:

```yaml
global:
  scrape_interval: 15s
  evaluation_interval: 15s

rule_files:
  - "alert_rules.yml"

alerting:
  alertmanagers:
  - static_configs:
    - targets:
      - alertmanager:9093

scrape_configs:
  - job_name: 'prometheus'
    static_configs:
    - targets: ['localhost:9090']

  - job_name: 'todo-backend'
    kubernetes_sd_configs:
    - role: pod
    relabel_configs:
    - source_labels: [__meta_kubernetes_pod_label_app]
      action: keep
      regex: todo-backend
    - source_labels: [__meta_kubernetes_pod_annotation_prometheus_io_scrape]
      action: drop
      regex: false
    - source_labels: [__address__, __meta_kubernetes_pod_annotation_prometheus_io_port]
      action: replace
      regex: ([^:]+)(?::\d+)?;(\d+)
      replacement: $1:$2
      target_label: __address__

  - job_name: 'todo-frontend'
    kubernetes_sd_configs:
    - role: pod
    relabel_configs:
    - source_labels: [__meta_kubernetes_pod_label_app]
      action: keep
      regex: todo-frontend
    - source_labels: [__meta_kubernetes_pod_annotation_prometheus_io_scrape]
      action: drop
      regex: false
    - source_labels: [__address__, __meta_kubernetes_pod_annotation_prometheus_io_port]
      action: replace
      regex: ([^:]+)(?::\d+)?;(\d+)
      replacement: $1:$2
      target_label: __address__

  - job_name: 'dapr-sidecars'
    kubernetes_sd_configs:
    - role: pod
    relabel_configs:
    - source_labels: [__meta_kubernetes_pod_annotation_dapr_io_enabled]
      action: keep
      regex: "true"
    - source_labels: [__address__]
      action: replace
      regex: ([^:]+)(?::\d+)?  
      replacement: $1:9090
      target_label: __address__

  - job_name: 'kubernetes-nodes'
    kubernetes_sd_configs:
    - role: node
    scheme: https
    tls_config:
      ca_file: /var/run/secrets/kubernetes.io/serviceaccount/ca.crt
    bearer_token_file: /var/run/secrets/kubernetes.io/serviceaccount/token
    relabel_configs:
    - action: labelmap
      regex: __meta_kubernetes_node_label_(.+)
    - target_label: __address__
      replacement: kubernetes.default.svc:443
    - source_labels: [__meta_kubernetes_node_name]
      regex: (.+)
      target_label: __metrics_path__
      replacement: /api/v1/nodes/${1}/proxy/metrics

  - job_name: 'kubernetes-pods'
    kubernetes_sd_configs:
    - role: pod
    relabel_configs:
    - source_labels: [__meta_kubernetes_pod_annotation_prometheus_io_scrape]
      action: keep
      regex: true
    - source_labels: [__address__, __meta_kubernetes_pod_annotation_prometheus_io_port]
      action: replace
      regex: ([^:]+)(?::\d+)?;(\d+)
      replacement: $1:$2
      target_label: __address__
    - action: labelmap
      regex: __meta_kubernetes_pod_label_(.+)
    - source_labels: [__meta_kubernetes_namespace]
      target_label: kubernetes_namespace
    - source_labels: [__meta_kubernetes_pod_name]
      target_label: kubernetes_pod_name
```

## Alert Rules Configuration

Create an `alert_rules.yml` file with the following alert rules:

```yaml
groups:
- name: todo-app.rules
  rules:
  - alert: HighErrorRate
    expr: rate(todo_backend_http_requests_total{status=~"5.."}[5m]) / rate(todo_backend_http_requests_total[5m]) > 0.05
    for: 2m
    labels:
      severity: critical
    annotations:
      summary: "High error rate on {{ $labels.instance }}"
      description: "{{ $value | humanizePercentage }} of requests are failing on {{ $labels.instance }}"

  - alert: HighLatency
    expr: histogram_quantile(0.95, rate(todo_backend_http_request_duration_seconds_bucket[5m])) > 1
    for: 5m
    labels:
      severity: warning
    annotations:
      summary: "High latency on {{ $labels.instance }}"
      description: "95th percentile of requests are taking more than 1s on {{ $labels.instance }}"

  - alert: BackendDown
    expr: up{job="todo-backend"} == 0
    for: 1m
    labels:
      severity: critical
    annotations:
      summary: "Backend is down"
      description: "Backend instance {{ $labels.instance }} has been down for more than 1 minute"

  - alert: DaprSidecarDown
    expr: up{job="dapr-sidecars"} == 0
    for: 1m
    labels:
      severity: critical
    annotations:
      summary: "Dapr sidecar is down"
      description: "Dapr sidecar on instance {{ $labels.instance }} has been down for more than 1 minute"

  - alert: HighMemoryUsage
    expr: (container_memory_usage_bytes{container="todo-backend"} / container_spec_memory_limit_bytes{container="todo-backend"}) * 100 > 80
    for: 5m
    labels:
      severity: warning
    annotations:
      summary: "High memory usage on {{ $labels.pod }}"
      description: "Memory usage is above 80% on pod {{ $labels.pod }}"

  - alert: HighCPUUsage
    expr: (rate(container_cpu_usage_seconds_total{container="todo-backend"}[5m]) / container_spec_cpu_quota{container="todo-backend"} * 100) > 80
    for: 5m
    labels:
      severity: warning
    annotations:
      summary: "High CPU usage on {{ $labels.pod }}"
      description: "CPU usage is above 80% on pod {{ $labels.pod }}"
```

## Grafana Dashboard JSON

Create a sample Grafana dashboard for the Todo application:

```json
{
  "dashboard": {
    "id": null,
    "title": "Todo Application Dashboard",
    "tags": ["todo", "dapr", "kubernetes"],
    "timezone": "browser",
    "panels": [
      {
        "id": 1,
        "title": "Request Rate",
        "type": "graph",
        "targets": [
          {
            "expr": "sum(rate(todo_backend_http_requests_total[5m])) by (method)",
            "legendFormat": "{{method}}"
          }
        ],
        "yAxes": [
          {
            "label": "Requests/sec",
            "format": "reqps"
          }
        ]
      },
      {
        "id": 2,
        "title": "Error Rate",
        "type": "graph",
        "targets": [
          {
            "expr": "sum(rate(todo_backend_http_requests_total{status=~\"5..\"}[5m]))",
            "legendFormat": "Errors"
          }
        ],
        "yAxes": [
          {
            "label": "Errors/sec",
            "format": "reqps"
          }
        ]
      },
      {
        "id": 3,
        "title": "Response Time (p95)",
        "type": "graph",
        "targets": [
          {
            "expr": "histogram_quantile(0.95, sum(rate(todo_backend_http_request_duration_seconds_bucket[5m])) by (le))",
            "legendFormat": "p95"
          }
        ],
        "yAxes": [
          {
            "label": "Duration",
            "format": "s"
          }
        ]
      },
      {
        "id": 4,
        "title": "Active Users",
        "type": "singlestat",
        "targets": [
          {
            "expr": "count(count by (user_id) (todo_backend_active_sessions))",
            "legendFormat": "Active Users"
          }
        ]
      },
      {
        "id": 5,
        "title": "Dapr Service Invocations",
        "type": "graph",
        "targets": [
          {
            "expr": "sum(rate(dapr_sidecar_service_invocation_requests_total[5m]))",
            "legendFormat": "Service Invocations"
          }
        ],
        "yAxes": [
          {
            "label": "Invocations/sec",
            "format": "reqps"
          }
        ]
      },
      {
        "id": 6,
        "title": "Kubernetes Pod Status",
        "type": "stat",
        "targets": [
          {
            "expr": "sum(kube_pod_status_ready{namespace=\"default\",pod=~\"todo-.*\"})",
            "legendFormat": "Ready Pods"
          }
        ],
        "colorMode": "value",
        "valueName": "current",
        "fieldConfig": {
          "defaults": {
            "thresholds": {
              "steps": [
                {
                  "color": "red",
                  "value": null
                },
                {
                  "color": "green",
                  "value": 1
                }
              ]
            }
          }
        }
      }
    ],
    "time": {
      "from": "now-6h",
      "to": "now"
    },
    "refresh": "5s"
  }
}
```

## Application Metrics Endpoint

To expose custom application metrics, you can add a `/metrics` endpoint to your FastAPI application:

```python
# In your main.py or a separate metrics module
from fastapi import FastAPI
from prometheus_client import make_asgi_app, Counter, Histogram
import time

# Create metrics
REQUEST_COUNT = Counter(
    'todo_backend_http_requests_total',
    'Total HTTP requests',
    ['method', 'endpoint', 'status']
)

REQUEST_TIME = Histogram(
    'todo_backend_http_request_duration_seconds',
    'HTTP request duration',
    ['method', 'endpoint']
)

ACTIVE_SESSIONS = Gauge(
    'todo_backend_active_sessions',
    'Number of active user sessions',
    ['user_id']
)

# Mount the metrics endpoint
app.mount("/metrics", make_asgi_app())

# Middleware to collect metrics
@app.middleware("http")
async def metrics_middleware(request, call_next):
    start_time = time.time()
    
    response = await call_next(request)
    
    REQUEST_COUNT.labels(
        method=request.method,
        endpoint=request.url.path,
        status=response.status_code
    ).inc()
    
    REQUEST_TIME.labels(
        method=request.method,
        endpoint=request.url.path
    ).observe(time.time() - start_time)
    
    return response
```

## Kubernetes Manifests for Monitoring Stack

Create Kubernetes manifests to deploy the monitoring stack:

### Prometheus Deployment

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: prometheus
  labels:
    app: prometheus
spec:
  replicas: 1
  selector:
    matchLabels:
      app: prometheus
  template:
    metadata:
      labels:
        app: prometheus
    spec:
      containers:
      - name: prometheus
        image: prom/prometheus:latest
        args:
          - '--config.file=/etc/prometheus/prometheus.yml'
          - '--storage.tsdb.path=/prometheus/'
        ports:
        - containerPort: 9090
        volumeMounts:
        - name: prometheus-config-volume
          mountPath: /etc/prometheus/
        - name: prometheus-storage-volume
          mountPath: /prometheus/
      volumes:
      - name: prometheus-config-volume
        configMap:
          defaultMode: 420
          name: prometheus-config
      - name: prometheus-storage-volume
        emptyDir: {}
---
apiVersion: v1
kind: Service
metadata:
  name: prometheus-service
spec:
  selector:
    app: prometheus
  ports:
    - protocol: TCP
      port: 9090
      targetPort: 9090
  type: ClusterIP
---
apiVersion: v1
kind: ConfigMap
metadata:
  name: prometheus-config
data:
  prometheus.yml: |
    # Paste the prometheus.yml content here
```

This configuration enables comprehensive monitoring of the Todo application, including custom application metrics, Dapr metrics, and Kubernetes infrastructure metrics.