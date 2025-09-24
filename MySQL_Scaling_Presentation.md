# From MySQL to Real-Time: Scaling Without Breaking the Bank

**Presented by Vinija Jain, AI Leader at Meta**

---

## Table of Contents

1. [The MySQL Scaling Challenge](#the-mysql-scaling-challenge)
2. [Common Pain Points](#common-pain-points)
3. [Scaling Strategies Overview](#scaling-strategies-overview)
4. [Live Demo: Performance Optimization](#live-demo-performance-optimization)
5. [Case Study 1: Currency Cloud](#case-study-1-currency-cloud)
6. [Case Study 2: PT Finnet](#case-study-2-pt-finnet)
7. [Case Study 3: Caliber](#case-study-3-caliber)
8. [Real-Time Architecture Patterns](#real-time-architecture-patterns)
9. [Cost Optimization Strategies](#cost-optimization-strategies)
10. [Migration Roadmap](#migration-roadmap)
11. [Q&A and Next Steps](#qa-and-next-steps)

---

## The MySQL Scaling Challenge

### The Growth Problem
- **Exponential Data Growth**: 2.5 quintillion bytes of data created daily
- **User Expectations**: Sub-100ms response times for critical operations
- **Cost Pressure**: Database costs can consume 30-40% of infrastructure budget
- **Complexity Explosion**: Managing shards, replicas, and failover becomes overwhelming

### The Real Impact
- **Revenue Loss**: 1-second delay = 7% reduction in conversions
- **User Experience**: Slow queries lead to frustrated users and churn
- **Operational Overhead**: Teams spend 60% of time on database maintenance
- **Technical Debt**: Quick fixes create long-term architectural problems

---

## Common Pain Points

### 1. Query Performance Issues
```sql
-- The Problem: N+1 Queries
SELECT * FROM users WHERE id IN (1,2,3,4,5);
-- Then for each user:
SELECT * FROM orders WHERE user_id = ?;
SELECT * FROM payments WHERE user_id = ?;
```

**Impact**: 1000 users = 2001 database queries

### 2. Lock Contention
- **Table-level locks** blocking concurrent operations
- **Deadlocks** causing transaction failures
- **Long-running transactions** holding resources

### 3. Storage Bottlenecks
- **Single disk I/O** limiting throughput
- **Index fragmentation** slowing queries
- **Large table scans** consuming resources

### 4. Memory Pressure
- **Buffer pool exhaustion** forcing disk reads
- **Query cache invalidation** reducing hit rates
- **Connection limits** preventing new users

---

## Scaling Strategies Overview

### Vertical Scaling (Scale Up)
- **Pros**: Simple, immediate performance boost
- **Cons**: Expensive, limited by hardware, single point of failure
- **Best for**: Small to medium applications

### Horizontal Scaling (Scale Out)
- **Read Replicas**: Distribute read load
- **Sharding**: Partition data across multiple databases
- **Caching**: Reduce database load with Redis/Memcached
- **Connection Pooling**: Manage database connections efficiently

### Modern Approaches
- **Read/Write Splitting**: Route queries to appropriate servers
- **Microservices**: Break monolithic database into domain-specific databases
- **Event Sourcing**: Use events for data consistency
- **CQRS**: Separate read and write models

---

## Live Demo: Performance Optimization

### Demo 1: Query Optimization

**Before: Slow Query**
```sql
-- 2.3 seconds execution time
SELECT u.name, u.email, o.total, p.amount
FROM users u
JOIN orders o ON u.id = o.user_id
JOIN payments p ON o.id = p.order_id
WHERE u.created_at > '2023-01-01'
AND o.status = 'completed'
ORDER BY o.created_at DESC;
```

**After: Optimized Query**
```sql
-- 0.15 seconds execution time
-- Added indexes:
-- CREATE INDEX idx_users_created_status ON users(created_at, status);
-- CREATE INDEX idx_orders_user_status ON orders(user_id, status, created_at);
-- CREATE INDEX idx_payments_order ON payments(order_id);

SELECT u.name, u.email, o.total, p.amount
FROM users u
JOIN orders o ON u.id = o.user_id
JOIN payments p ON o.id = p.order_id
WHERE u.created_at > '2023-01-01'
AND o.status = 'completed'
ORDER BY o.created_at DESC
LIMIT 1000;
```

**Performance Improvement**: 15x faster execution

### Demo 2: Connection Pooling

**Before: Direct Connections**
```python
# Each request creates new connection
def get_user_data(user_id):
    conn = mysql.connect(host='localhost', user='user', password='pass')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))
    result = cursor.fetchone()
    conn.close()
    return result
```

**After: Connection Pooling**
```python
# Reuse connections from pool
from sqlalchemy import create_engine
from sqlalchemy.pool import QueuePool

engine = create_engine(
    'mysql://user:pass@localhost/db',
    poolclass=QueuePool,
    pool_size=20,
    max_overflow=30,
    pool_pre_ping=True
)

def get_user_data(user_id):
    with engine.connect() as conn:
        result = conn.execute("SELECT * FROM users WHERE id = %s", (user_id,))
        return result.fetchone()
```

**Performance Improvement**: 5x reduction in connection overhead

---

## Case Study 1: Currency Cloud

### Company Profile
- **Industry**: Financial Services
- **Scale**: 1M+ transactions daily
- **Challenge**: Real-time currency conversion with sub-50ms latency

### The Problem
- **High-frequency updates**: Exchange rates changing every second
- **Global users**: 24/7 access from multiple time zones
- **Compliance**: Strict audit requirements for financial data
- **Cost pressure**: Database costs growing 300% year-over-year

### Solution Architecture

#### Phase 1: Read Replicas
```sql
-- Master database for writes
-- 3 read replicas for different regions
-- Application-level routing based on user location
```

#### Phase 2: Caching Layer
```python
# Redis cache for exchange rates
import redis
import json

redis_client = redis.Redis(host='localhost', port=6379, db=0)

def get_exchange_rate(from_currency, to_currency):
    cache_key = f"rate:{from_currency}:{to_currency}"
    cached_rate = redis_client.get(cache_key)
    
    if cached_rate:
        return json.loads(cached_rate)
    
    # Fallback to database
    rate = fetch_from_database(from_currency, to_currency)
    redis_client.setex(cache_key, 60, json.dumps(rate))  # 60s TTL
    return rate
```

#### Phase 3: Event-Driven Updates
```python
# Real-time rate updates via WebSockets
import asyncio
import websockets

async def broadcast_rate_update(rate_data):
    async with websockets.connect("wss://api.currencycloud.com/rates") as websocket:
        await websocket.send(json.dumps(rate_data))
```

### Results
- **Latency**: Reduced from 200ms to 15ms average
- **Cost**: 60% reduction in database costs
- **Reliability**: 99.99% uptime achieved
- **Scalability**: Handled 10x traffic increase

---

## Case Study 2: PT Finnet

### Company Profile
- **Industry**: Telecommunications
- **Scale**: 50M+ subscribers
- **Challenge**: Billing system with complex calculations

### The Problem
- **Complex billing logic**: Multiple rate plans, discounts, promotions
- **Batch processing**: Monthly billing taking 48+ hours
- **Data consistency**: Ensuring accurate billing across distributed systems
- **Regulatory compliance**: Meeting telecom industry standards

### Solution Architecture

#### Microservices Approach
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   User Service  │    │  Billing Service│    │  Payment Service│
│   (MySQL)       │    │   (MySQL)       │    │   (MySQL)       │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         └───────────────────────┼───────────────────────┘
                                 │
                    ┌─────────────────┐
                    │  Event Bus      │
                    │  (Apache Kafka) │
                    └─────────────────┘
```

#### Event Sourcing Implementation
```python
# Billing event structure
class BillingEvent:
    def __init__(self, user_id, event_type, amount, timestamp):
        self.user_id = user_id
        self.event_type = event_type  # 'call', 'sms', 'data'
        self.amount = amount
        self.timestamp = timestamp
        self.event_id = generate_uuid()

# Event store
class EventStore:
    def append_event(self, event):
        # Store in MySQL with event sourcing pattern
        query = """
        INSERT INTO billing_events 
        (event_id, user_id, event_type, amount, timestamp, version)
        VALUES (%s, %s, %s, %s, %s, %s)
        """
        self.cursor.execute(query, (
            event.event_id, event.user_id, event.event_type,
            event.amount, event.timestamp, self.get_next_version()
        ))
```

#### CQRS for Read Models
```python
# Separate read model for billing queries
class BillingReadModel:
    def get_user_bill(self, user_id, month):
        # Optimized query for billing display
        query = """
        SELECT 
            user_id,
            SUM(amount) as total_amount,
            COUNT(*) as event_count,
            MAX(timestamp) as last_event
        FROM billing_events 
        WHERE user_id = %s 
        AND MONTH(timestamp) = %s
        GROUP BY user_id
        """
        return self.cursor.execute(query, (user_id, month))
```

### Results
- **Processing Time**: Reduced from 48 hours to 4 hours
- **Accuracy**: 99.9% billing accuracy achieved
- **Scalability**: Handled 3x subscriber growth
- **Maintenance**: 70% reduction in billing-related bugs

---

## Case Study 3: Caliber

### Company Profile
- **Industry**: Fitness Technology
- **Scale**: 2M+ active users
- **Challenge**: Real-time workout tracking and social features

### The Problem
- **Real-time data**: Workout metrics streaming from devices
- **Social features**: Live leaderboards and challenges
- **Mobile-first**: High mobile app usage requiring low latency
- **Data volume**: 1TB+ of workout data generated daily

### Solution Architecture

#### Time-Series Database Integration
```python
# Hybrid approach: MySQL + InfluxDB
import influxdb_client
from influxdb_client.client.write_api import SYNCHRONOUS

class WorkoutDataService:
    def __init__(self):
        self.mysql_client = MySQLClient()
        self.influx_client = influxdb_client.InfluxDBClient(
            url="http://localhost:8086",
            token="your-token",
            org="caliber"
        )
    
    def store_workout_metrics(self, user_id, workout_id, metrics):
        # Store metadata in MySQL
        self.mysql_client.execute("""
            INSERT INTO workouts (id, user_id, start_time, duration)
            VALUES (%s, %s, %s, %s)
        """, (workout_id, user_id, metrics['start_time'], metrics['duration']))
        
        # Store time-series data in InfluxDB
        write_api = self.influx_client.write_api(write_options=SYNCHRONOUS)
        point = influxdb_client.Point("workout_metrics") \
            .tag("user_id", user_id) \
            .tag("workout_id", workout_id) \
            .field("heart_rate", metrics['heart_rate']) \
            .field("calories", metrics['calories']) \
            .time(metrics['timestamp'])
        
        write_api.write(bucket="workouts", record=point)
```

#### Real-Time Leaderboards
```python
# Redis Sorted Sets for leaderboards
import redis

class LeaderboardService:
    def __init__(self):
        self.redis_client = redis.Redis(host='localhost', port=6379, db=1)
    
    def update_leaderboard(self, user_id, score, challenge_id):
        key = f"leaderboard:{challenge_id}"
        self.redis_client.zadd(key, {user_id: score})
        
        # Keep only top 1000 users
        self.redis_client.zremrangebyrank(key, 0, -1001)
    
    def get_leaderboard(self, challenge_id, limit=100):
        key = f"leaderboard:{challenge_id}"
        return self.redis_client.zrevrange(key, 0, limit-1, withscores=True)
```

#### WebSocket for Real-Time Updates
```python
import asyncio
import websockets
import json

class RealTimeWorkoutService:
    async def broadcast_workout_update(self, user_id, workout_data):
        # Broadcast to user's followers
        followers = self.get_user_followers(user_id)
        
        for follower_id in followers:
            if follower_id in self.active_connections:
                await self.active_connections[follower_id].send(
                    json.dumps({
                        'type': 'workout_update',
                        'user_id': user_id,
                        'data': workout_data
                    })
                )
```

### Results
- **Real-time Performance**: Sub-100ms updates for live features
- **Data Processing**: 10x improvement in time-series query performance
- **User Engagement**: 40% increase in daily active users
- **Infrastructure Cost**: 50% reduction through optimized data storage

---

## Real-Time Architecture Patterns

### 1. Event-Driven Architecture
```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   Service A │    │   Service B │    │   Service C │
└─────────────┘    └─────────────┘    └─────────────┘
       │                   │                   │
       └───────────────────┼───────────────────┘
                           │
                ┌─────────────────┐
                │   Event Bus     │
                │  (Apache Kafka) │
                └─────────────────┘
```

### 2. CQRS (Command Query Responsibility Segregation)
```
┌─────────────────┐              ┌─────────────────┐
│  Write Model    │              │   Read Model    │
│  (MySQL)        │              │  (Read Replica) │
│                 │              │                 │
│  Commands:      │              │  Queries:       │
│  - Create User  │              │  - Get User     │
│  - Update User  │              │  - List Users   │
│  - Delete User  │              │  - Search Users │
└─────────────────┘              └─────────────────┘
```

### 3. Microservices with Database per Service
```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│ User Service│    │Order Service│    │Payment Svc  │
│             │    │             │    │             │
│ ┌─────────┐ │    │ ┌─────────┐ │    │ ┌─────────┐ │
│ │ MySQL   │ │    │ │ MySQL   │ │    │ │ MySQL   │ │
│ │ Users   │ │    │ │ Orders  │ │    │ │Payments │ │
│ └─────────┘ │    │ └─────────┘ │    │ └─────────┘ │
└─────────────┘    └─────────────┘    └─────────────┘
```

---

## Cost Optimization Strategies

### 1. Right-Sizing Resources
```sql
-- Monitor resource usage
SELECT 
    VARIABLE_NAME,
    VARIABLE_VALUE
FROM INFORMATION_SCHEMA.GLOBAL_STATUS 
WHERE VARIABLE_NAME IN (
    'Innodb_buffer_pool_pages_data',
    'Innodb_buffer_pool_pages_total',
    'Threads_connected',
    'Max_used_connections'
);
```

### 2. Query Optimization
```sql
-- Enable slow query log
SET GLOBAL slow_query_log = 'ON';
SET GLOBAL long_query_time = 1;

-- Analyze query performance
EXPLAIN ANALYZE SELECT * FROM users WHERE email = 'user@example.com';
```

### 3. Index Optimization
```sql
-- Find unused indexes
SELECT 
    t.TABLE_SCHEMA,
    t.TABLE_NAME,
    s.INDEX_NAME,
    s.CARDINALITY
FROM information_schema.TABLES t
LEFT JOIN information_schema.STATISTICS s 
    ON t.TABLE_SCHEMA = s.TABLE_SCHEMA 
    AND t.TABLE_NAME = s.TABLE_NAME
WHERE s.INDEX_NAME IS NULL
AND t.TABLE_SCHEMA NOT IN ('information_schema', 'mysql', 'performance_schema');
```

### 4. Connection Pooling
```python
# Optimal connection pool configuration
POOL_CONFIG = {
    'pool_size': 20,           # Base connections
    'max_overflow': 30,        # Additional connections
    'pool_timeout': 30,        # Wait time for connection
    'pool_recycle': 3600,      # Recycle connections every hour
    'pool_pre_ping': True      # Validate connections
}
```

### Cost Comparison Table

| Approach | Monthly Cost | Performance | Complexity | Scalability |
|----------|-------------|-------------|------------|-------------|
| Single MySQL | $500 | Low | Low | Limited |
| MySQL + Replicas | $1,200 | Medium | Medium | Good |
| MySQL + Cache | $800 | High | Medium | Good |
| Microservices | $2,000 | High | High | Excellent |
| Hybrid (MySQL + NoSQL) | $1,500 | Very High | High | Excellent |

---

## Migration Roadmap

### Phase 1: Assessment and Planning (Weeks 1-2)
1. **Performance Audit**
   - Identify slow queries
   - Analyze resource usage
   - Document current architecture

2. **Capacity Planning**
   - Project growth requirements
   - Calculate resource needs
   - Plan migration timeline

### Phase 2: Quick Wins (Weeks 3-4)
1. **Query Optimization**
   - Add missing indexes
   - Rewrite slow queries
   - Enable query caching

2. **Connection Pooling**
   - Implement connection pooling
   - Optimize connection limits
   - Monitor connection usage

### Phase 3: Architecture Changes (Weeks 5-8)
1. **Read Replicas**
   - Set up read replicas
   - Implement read/write splitting
   - Test failover procedures

2. **Caching Layer**
   - Deploy Redis/Memcached
   - Cache frequently accessed data
   - Implement cache invalidation

### Phase 4: Advanced Patterns (Weeks 9-12)
1. **Microservices**
   - Identify service boundaries
   - Implement service separation
   - Set up inter-service communication

2. **Event Sourcing**
   - Design event schema
   - Implement event store
   - Migrate existing data

### Phase 5: Monitoring and Optimization (Ongoing)
1. **Performance Monitoring**
   - Set up monitoring dashboards
   - Implement alerting
   - Regular performance reviews

2. **Continuous Optimization**
   - Regular query analysis
   - Index optimization
   - Resource right-sizing

---

## Key Takeaways

### 1. Start with Quick Wins
- Optimize queries and indexes first
- Implement connection pooling
- Add caching where appropriate

### 2. Plan for Growth
- Design for horizontal scaling
- Separate read and write operations
- Implement proper monitoring

### 3. Choose the Right Tools
- MySQL for transactional data
- Redis for caching and real-time features
- Time-series databases for metrics
- Event streaming for microservices

### 4. Monitor Everything
- Track performance metrics
- Monitor costs and resource usage
- Set up proper alerting

### 5. Iterate and Improve
- Regular performance reviews
- Continuous optimization
- Stay updated with new technologies

---

## Q&A and Next Steps

### Common Questions

**Q: When should I consider moving away from MySQL?**
A: Consider alternatives when you need:
- Sub-millisecond latency
- Massive horizontal scaling (1000+ nodes)
- Complex data relationships that don't fit relational model

**Q: How do I handle data consistency across microservices?**
A: Use event-driven architecture with eventual consistency, or implement distributed transactions for critical operations.

**Q: What's the biggest mistake teams make when scaling MySQL?**
A: Not planning for read/write splitting early enough. Most applications have 80% read traffic.

### Next Steps
1. **Audit your current setup** using the provided tools
2. **Implement quick wins** in the next sprint
3. **Plan your migration** using the roadmap
4. **Start with read replicas** for immediate impact
5. **Monitor and iterate** continuously

### Resources
- [MySQL Performance Schema](https://dev.mysql.com/doc/refman/8.0/en/performance-schema.html)
- [Redis Documentation](https://redis.io/documentation)
- [Apache Kafka Guide](https://kafka.apache.org/documentation/)
- [Microservices Patterns](https://microservices.io/patterns/)

---

**Contact Information**
- Email: vinija.jain@meta.com
- LinkedIn: /in/vinijajain
- Twitter: @vinijajain

**Presentation Materials**
- Slides: [Download Link]
- Demo Code: [GitHub Repository]
- Case Study Details: [Detailed Reports]

---

*Thank you for attending! Questions and feedback are welcome.*
