# Performance Testing Guide

## What is Performance Testing?
Performance testing evaluates how a system performs under various conditions, focusing on responsiveness, stability, scalability, and resource usage.

## Types of Performance Testing

### 1. Load Testing
Tests system behavior under expected load conditions:
- Simulates typical user count
- Validates response times
- Checks resource utilization
- Identifies bottlenecks

**Example:** 100 concurrent users browsing products, adding to cart, and checking out.

### 2. Stress Testing
Pushes system beyond normal operational capacity:
- Finds breaking points
- Tests error handling under stress
- Validates recovery mechanisms
- Identifies maximum capacity

**Example:** Gradually increasing users from 100 to 10,000 to find when system fails.

### 3. Spike Testing
Tests sudden large increases in load:
- Simulates flash sales or viral events
- Tests auto-scaling behavior
- Validates rate limiting
- Checks system recovery

**Example:** Instant jump from 100 to 5,000 users within 10 seconds.

### 4. Endurance Testing (Soak Testing)
Runs tests for extended periods:
- Detects memory leaks
- Identifies degradation over time
- Tests resource cleanup
- Validates connection pooling

**Example:** Run 500 concurrent users for 24-48 hours.

### 5. Scalability Testing
Determines system's ability to scale:
- Vertical scaling (more powerful hardware)
- Horizontal scaling (more instances)
- Database scaling
- Cache effectiveness

## Key Performance Metrics

### Response Time
Time from request to response:
- **Target**: P95 < 500ms for web apps
- **Measurement**: Track percentiles (P50, P95, P99)
- **Latency budget**: Allocate time across services

```python
def test_response_time():
    import time
    start = time.time()
    response = client.get("/api/products")
    latency = time.time() - start

    assert response.status_code == 200
    assert latency < 0.5  # 500ms threshold
```

### Throughput
Requests handled per second:
- **Measurement**: Requests/second, Transactions/second
- **Target**: Based on business requirements
- **Monitoring**: Track trends over time

### Error Rate
Percentage of failed requests:
- **Target**: < 0.1% for production
- **Types**: 4xx (client errors), 5xx (server errors)
- **Monitoring**: Alert on spikes

### Resource Utilization
System resource consumption:
- **CPU**: Should stay below 80% under load
- **Memory**: Watch for leaks and OOM errors
- **Disk I/O**: Monitor read/write speeds
- **Network**: Bandwidth usage

### Concurrent Users
Number of simultaneous users:
- **Active users**: Currently using the system
- **Peak users**: Maximum simultaneous users
- **Think time**: Delay between user actions

## Performance Testing Tools

### Apache JMeter
Popular open-source tool:
```xml
<ThreadGroup>
  <numThreads>100</numThreads>
  <rampUp>10</rampUp>
  <duration>300</duration>
</ThreadGroup>
```

### Gatling
Scala-based, excellent reporting:
```scala
scenario("Load Test")
  .exec(http("Get Products")
    .get("/api/products"))
  .inject(
    rampUsers(1000) during (60 seconds)
  )
```

### K6
Modern, developer-friendly:
```javascript
export default function() {
  let response = http.get('https://api.example.com/products');
  check(response, {
    'status is 200': (r) => r.status === 200,
    'response time < 500ms': (r) => r.timings.duration < 500,
  });
}
```

### Locust
Python-based, code-driven:
```python
class WebsiteUser(HttpUser):
    wait_time = between(1, 3)

    @task
    def get_products(self):
        self.client.get("/api/products")

    @task(3)  # 3x more frequent
    def get_product_details(self):
        self.client.get("/api/products/123")
```

## Database Performance Testing

### Query Performance
Optimize slow queries:
```sql
-- Add indexes
CREATE INDEX idx_user_email ON users(email);

-- Analyze query plans
EXPLAIN ANALYZE SELECT * FROM orders WHERE user_id = 123;
```

### Connection Pooling
Reuse database connections:
```python
# Configure pool size based on load
engine = create_engine(
    DATABASE_URL,
    pool_size=20,
    max_overflow=10
)
```

### N+1 Query Problem
Avoid multiple queries in loops:
```python
# Bad - N+1 queries
users = User.query.all()
for user in users:
    orders = Order.query.filter_by(user_id=user.id).all()

# Good - Single query with join
users = User.query.options(joinedload(User.orders)).all()
```

## API Performance Optimization

### Caching
Reduce backend load:
```python
from functools import lru_cache

@lru_cache(maxsize=128)
def get_product_details(product_id):
    return db.query(Product).filter_by(id=product_id).first()
```

### Pagination
Limit response sizes:
```python
@app.get("/products")
def get_products(page: int = 1, page_size: int = 20):
    offset = (page - 1) * page_size
    products = db.query(Product).offset(offset).limit(page_size).all()
    return products
```

### Compression
Reduce payload sizes:
```python
from fastapi.middleware.gzip import GZipMiddleware
app.add_middleware(GZipMiddleware, minimum_size=1000)
```

### Asynchronous Processing
Don't block on slow operations:
```python
@app.post("/process")
async def process_data(data: dict):
    # Queue for background processing
    task_queue.put(data)
    return {"status": "queued", "task_id": task_id}
```

## Performance Testing Best Practices

### 1. Test in Production-Like Environment
Use infrastructure similar to production:
- Same hardware specs
- Same network topology
- Realistic data volumes
- Production-like configurations

### 2. Define Clear SLAs
Set measurable targets:
- Response time: P95 < 500ms
- Throughput: 1000 requests/second
- Availability: 99.9% uptime
- Error rate: < 0.1%

### 3. Ramp Up Gradually
Don't start at peak load:
```python
# Good ramp-up strategy
# 0-5min: 100 users
# 5-10min: 300 users
# 10-15min: 500 users
# 15-30min: 1000 users (peak)
```

### 4. Monitor Everything
Collect metrics during tests:
- Application metrics (response times, throughput)
- System metrics (CPU, memory, disk, network)
- Database metrics (connections, query times)
- Cache hit rates

### 5. Analyze Bottlenecks
Use profiling tools:
- Python: cProfile, py-spy
- Java: JProfiler, VisualVM
- Node.js: clinic.js, 0x
- Database: Query analyzers

## Continuous Performance Testing

### Integrate with CI/CD
Run performance tests regularly:
```yaml
performance-test:
  stage: test
  script:
    - k6 run --vus 100 --duration 5m performance-test.js
  only:
    - main
```

### Performance Budgets
Fail builds if performance degrades:
```python
def test_api_performance_budget():
    import statistics
    latencies = []

    for _ in range(100):
        start = time.time()
        client.get("/api/products")
        latencies.append(time.time() - start)

    p95 = statistics.quantiles(latencies, n=20)[18]  # 95th percentile
    assert p95 < 0.5, f"P95 latency {p95:.3f}s exceeds budget of 0.5s"
```

### Trend Analysis
Track performance metrics over time:
- Compare against baselines
- Detect gradual degradation
- Identify performance regressions
- Correlate with code changes
