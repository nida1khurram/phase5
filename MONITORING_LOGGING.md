# Monitoring and Logging Configuration

This document describes the monitoring and logging setup for the Todo application in Phase V, including integration with Dapr, Kubernetes, and cloud platforms.

## Overview

The monitoring and logging setup includes:

1. **Application-level logging**: Structured logging within the application
2. **Infrastructure monitoring**: Monitoring of Kubernetes cluster and Dapr
3. **Application performance monitoring**: Metrics collection for application performance
4. **Alerting**: Configuration for alerting on critical issues
5. **Centralized logging**: Aggregation of logs from all components

## Application-Level Logging

### Python Application Logging

The Python backend uses Python's built-in logging module with structured logging:

```python
import logging
import json
from pythonjsonlogger import jsonlogger

# Configure structured logging
logger = logging.getLogger(__name__)
handler = logging.StreamHandler()
formatter = jsonlogger.JsonFormatter(
    '%(asctime)s %(name)s %(levelname)s %(message)s'
)
handler.setFormatter(formatter)
logger.addHandler(handler)
logger.setLevel(logging.INFO)
```

### Log Format

Logs follow a structured JSON format:

```json
{
  "asctime": "2023-01-01T00:00:00.000Z",
  "name": "src.services.task_service",
  "levelname": "INFO",
  "message": "Successfully created task with ID: 123",
  "user_id": 456,
  "task_id": 123
}
```

### Log Levels

- `DEBUG`: Detailed diagnostic information
- `INFO`: General information about application flow
- `WARNING`: Indication of potential issues
- `ERROR`: Error events that don't prevent application operation
- `CRITICAL`: Serious errors that may stop the application

## Kubernetes Monitoring

### Prometheus Configuration

Prometheus is used for metrics collection. The configuration includes:

1. **Node Exporter**: Collects metrics about Kubernetes nodes
2. **Kube State Metrics**: Exposes metrics about Kubernetes objects
3. **Application Metrics**: Custom metrics from the application
4. **Dapr Metrics**: Metrics from Dapr sidecars

#### Prometheus ConfigMap

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: prometheus-config
data:
  prometheus.yml: |
    global:
      scrape_interval: 15s
    scrape_configs:
    - job_name: 'kubernetes-nodes'
      kubernetes_sd_configs:
      - role: node
      relabel_configs:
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
    - job_name: 'dapr-apps'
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
```

### Grafana Dashboard

Grafana provides visualization of metrics with pre-built dashboards:

1. **Application Performance Dashboard**: Shows response times, error rates, and throughput
2. **Kubernetes Dashboard**: Shows cluster resource usage and pod status
3. **Dapr Dashboard**: Shows Dapr sidecar metrics and service-to-service communication
4. **Custom Dashboard**: Shows custom business metrics

## Dapr Monitoring

### Dapr Metrics

Dapr automatically exposes metrics for:

- Service invocation calls and latencies
- State store operations
- Pub/Sub message processing
- Actor operations (if used)
- Sidecar health

### Dapr Tracing

Dapr integrates with distributed tracing systems like Jaeger or Zipkin:

```yaml
apiVersion: dapr.io/v1alpha1
kind: Configuration
metadata:
  name: app-config
spec:
  tracing:
    samplingRate: "1"
    zipkin:
      endpointAddress: "http://zipkin.default.svc.cluster.local:9411/api/v2/spans"
```

## Centralized Logging

### ELK Stack Configuration

The ELK (Elasticsearch, Logstash, Kibana) stack is used for centralized logging:

#### Elasticsearch

Stores and indexes log data:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: elasticsearch
spec:
  replicas: 1
  selector:
    matchLabels:
      app: elasticsearch
  template:
    metadata:
      labels:
        app: elasticsearch
    spec:
      containers:
      - name: elasticsearch
        image: docker.elastic.co/elasticsearch/elasticsearch:8.11.0
        env:
        - name: discovery.type
          value: single-node
        - name: xpack.security.enabled
          value: "false"
        ports:
        - containerPort: 9200
```

#### Logstash

Processes and forwards logs:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: logstash
spec:
  replicas: 1
  selector:
    matchLabels:
      app: logstash
  template:
    metadata:
      labels:
        app: logstash
    spec:
      containers:
      - name: logstash
        image: docker.elastic.co/logstash/logstash:8.11.0
        ports:
        - containerPort: 5044
        volumeMounts:
        - name: logstash-config
          mountPath: /usr/share/logstash/pipeline/
      volumes:
      - name: logstash-config
        configMap:
          name: logstash-config
```

#### Kibana

Provides log visualization:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: kibana
spec:
  replicas: 1
  selector:
    matchLabels:
      app: kibana
  template:
    metadata:
      labels:
        app: kibana
    spec:
      containers:
      - name: kibana
        image: docker.elastic.co/kibana/kibana:8.11.0
        env:
        - name: ELASTICSEARCH_HOSTS
          value: "http://elasticsearch:9200"
        ports:
        - containerPort: 5601
```

### Fluentd Configuration

Fluentd collects logs from Kubernetes pods and forwards them to Elasticsearch:

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: fluentd-config
data:
  fluent.conf: |
    <source>
      @type tail
      path /var/log/containers/*.log
      pos_file /var/log/fluentd-containers.log.pos
      tag kubernetes.*
      format json
      time_format %Y-%m-%dT%H:%M:%S.%NZ
    </source>
    
    <match kubernetes.**>
      @type elasticsearch
      host elasticsearch
      port 9200
      logstash_format true
      flush_interval 5s
    </match>
```

## Alerting Configuration

### Alertmanager

Alertmanager handles alerts from Prometheus:

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: alertmanager-config
data:
  config.yml: |
    global:
      smtp_smarthost: 'localhost:587'
      smtp_from: 'alertmanager@example.com'
      smtp_auth_username: 'user'
      smtp_auth_password: 'password'
    
    route:
      group_by: ['alertname', 'cluster', 'service']
      group_wait: 30s
      group_interval: 5m
      repeat_interval: 12h
      receiver: 'default-receiver'
    
    receivers:
    - name: 'default-receiver'
      email_configs:
      - to: 'admin@example.com'
        send_resolved: true
```

### Alert Rules

Common alert rules include:

- High error rate (>5% of requests)
- High latency (p95 > 1s)
- Low availability (<95%)
- Resource exhaustion (CPU > 80%, Memory > 80%)
- Dapr sidecar failures
- Database connection issues

## Cloud Platform Integration

### DigitalOcean Monitoring

For DOKS, integrate with DigitalOcean's monitoring:

1. Enable DigitalOcean monitoring agent
2. Configure metrics scraping
3. Set up alerts through DigitalOcean's dashboard

### Google Cloud Monitoring

For GKE, integrate with Google Cloud Operations Suite:

1. Enable Cloud Monitoring API
2. Install Ops Agent on nodes
3. Configure custom metrics export
4. Set up alerting policies

### Azure Monitor

For AKS, integrate with Azure Monitor:

1. Enable Container Insights
2. Configure log analytics workspace
3. Set up action groups for alerts
4. Create alert rules for critical metrics

## Implementation in Kubernetes

### Monitoring Stack Deployment

Deploy the monitoring stack to Kubernetes:

```bash
# Deploy Prometheus
kubectl apply -f monitoring/prometheus/

# Deploy Grafana
kubectl apply -f monitoring/grafana/

# Deploy ELK stack
kubectl apply -f monitoring/elk/

# Deploy Fluentd
kubectl apply -f monitoring/fluentd/

# Deploy Alertmanager
kubectl apply -f monitoring/alertmanager/
```

### Service Monitors

Use ServiceMonitors to configure Prometheus scraping:

```yaml
apiVersion: monitoring.coreos.com/v1
kind: ServiceMonitor
metadata:
  name: todo-backend-monitor
  labels:
    app: todo-backend
spec:
  selector:
    matchLabels:
      app: todo-backend
  endpoints:
  - port: http
    interval: 30s
    path: /metrics
```

## Security Considerations

### Authentication and Authorization

- Secure access to monitoring dashboards
- Use RBAC for monitoring components
- Encrypt data in transit and at rest

### Data Privacy

- Mask sensitive information in logs
- Implement log retention policies
- Comply with data protection regulations

## Best Practices

### Monitoring

- Monitor both infrastructure and application metrics
- Set up alerts for critical issues
- Use dashboards for operational awareness
- Implement synthetic monitoring for user experience

### Logging

- Use structured logging consistently
- Include correlation IDs for traceability
- Implement log rotation and archival
- Monitor log patterns for anomalies

### Alerting

- Avoid alert fatigue with proper grouping
- Set appropriate thresholds
- Use escalation policies
- Test alerting configurations regularly