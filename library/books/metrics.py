from prometheus_client import Counter, Histogram

# Счетчики запросов
request_counter = Counter(
    'http_requests_total',
    'Total HTTP Requests',
    ['method', 'endpoint', 'status']
)

# Гистограмма задержек
latency_histogram = Histogram(
    'http_request_duration_seconds',
    'HTTP request latency',
    ['method', 'endpoint', 'status'],
    buckets=[0.1, 0.5, 1.0, 2.0, 5.0]
)
