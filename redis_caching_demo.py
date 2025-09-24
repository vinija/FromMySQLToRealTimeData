#!/usr/bin/env python3
"""
Redis Caching Demo
Demonstrates the benefits of Redis caching for MySQL queries
"""

import mysql.connector
import redis
import time
import json
import hashlib
from contextlib import contextmanager
from typing import Any, Dict, List, Optional
import statistics

class RedisCachingDemo:
    def __init__(self, mysql_config: Dict[str, str], redis_config: Dict[str, str]):
        self.mysql_config = mysql_config
        self.redis_config = redis_config
        self.redis_client = redis.Redis(**redis_config)
        self.cache_hits = 0
        self.cache_misses = 0
    
    @contextmanager
    def get_mysql_connection(self):
        """Get MySQL connection"""
        conn = mysql.connector.connect(**self.mysql_config)
        try:
            yield conn
        finally:
            conn.close()
    
    def generate_cache_key(self, query: str, params: tuple = None) -> str:
        """Generate a cache key for a query"""
        key_data = f"{query}:{params or ''}"
        return f"mysql_cache:{hashlib.md5(key_data.encode()).hexdigest()}"
    
    def get_from_cache(self, cache_key: str) -> Optional[Any]:
        """Get data from Redis cache"""
        try:
            cached_data = self.redis_client.get(cache_key)
            if cached_data:
                self.cache_hits += 1
                return json.loads(cached_data)
            else:
                self.cache_misses += 1
                return None
        except redis.RedisError as e:
            print(f"Redis error: {e}")
            self.cache_misses += 1
            return None
    
    def set_cache(self, cache_key: str, data: Any, ttl: int = 300) -> bool:
        """Set data in Redis cache"""
        try:
            self.redis_client.setex(cache_key, ttl, json.dumps(data, default=str))
            return True
        except redis.RedisError as e:
            print(f"Redis error: {e}")
            return False
    
    def execute_query_with_cache(self, query: str, params: tuple = None, 
                                cache_ttl: int = 300, use_cache: bool = True) -> Dict[str, Any]:
        """Execute query with optional caching"""
        cache_key = self.generate_cache_key(query, params)
        start_time = time.time()
        
        # Try to get from cache first
        if use_cache:
            cached_result = self.get_from_cache(cache_key)
            if cached_result is not None:
                end_time = time.time()
                return {
                    'data': cached_result,
                    'execution_time': end_time - start_time,
                    'from_cache': True,
                    'cache_key': cache_key
                }
        
        # Execute query from database
        with self.get_mysql_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            result = cursor.fetchall()
        
        end_time = time.time()
        
        # Cache the result
        if use_cache:
            self.set_cache(cache_key, result, cache_ttl)
        
        return {
            'data': result,
            'execution_time': end_time - start_time,
            'from_cache': False,
            'cache_key': cache_key
        }
    
    def setup_demo_data(self):
        """Create demo tables and insert sample data"""
        with self.get_mysql_connection() as conn:
            cursor = conn.cursor()
            
            # Create products table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS products (
                    id INT PRIMARY KEY AUTO_INCREMENT,
                    name VARCHAR(255) NOT NULL,
                    category VARCHAR(100) NOT NULL,
                    price DECIMAL(10,2) NOT NULL,
                    stock_quantity INT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                    INDEX idx_category (category),
                    INDEX idx_price (price),
                    INDEX idx_name (name)
                )
            """)
            
            # Create orders table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS orders (
                    id INT PRIMARY KEY AUTO_INCREMENT,
                    user_id INT NOT NULL,
                    product_id INT NOT NULL,
                    quantity INT NOT NULL,
                    total_amount DECIMAL(10,2) NOT NULL,
                    status ENUM('pending', 'completed', 'cancelled') DEFAULT 'pending',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (product_id) REFERENCES products(id),
                    INDEX idx_user_id (user_id),
                    INDEX idx_product_id (product_id),
                    INDEX idx_status (status),
                    INDEX idx_created_at (created_at)
                )
            """)
            
            # Insert sample data
            self._insert_sample_data(cursor)
            conn.commit()
    
    def _insert_sample_data(self, cursor):
        """Insert sample data for demo"""
        # Insert products
        products_data = [
            ('Laptop Pro', 'Electronics', 1299.99, 50),
            ('Gaming Mouse', 'Electronics', 79.99, 200),
            ('Wireless Headphones', 'Electronics', 199.99, 100),
            ('Office Chair', 'Furniture', 299.99, 30),
            ('Desk Lamp', 'Furniture', 49.99, 75),
            ('Coffee Maker', 'Appliances', 89.99, 40),
            ('Blender', 'Appliances', 129.99, 25),
            ('Running Shoes', 'Sports', 149.99, 60),
            ('Yoga Mat', 'Sports', 39.99, 80),
            ('Water Bottle', 'Sports', 19.99, 150)
        ]
        
        for name, category, price, stock in products_data:
            cursor.execute("""
                INSERT INTO products (name, category, price, stock_quantity)
                VALUES (%s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE 
                name = VALUES(name),
                category = VALUES(category),
                price = VALUES(price),
                stock_quantity = VALUES(stock_quantity)
            """, (name, category, price, stock))
        
        # Insert orders
        cursor.execute("SELECT id FROM products")
        product_ids = [row[0] for row in cursor.fetchall()]
        
        for i in range(1000):  # 1000 orders
            product_id = product_ids[i % len(product_ids)]
            quantity = (i % 5) + 1  # 1-5 quantity
            cursor.execute("""
                SELECT price FROM products WHERE id = %s
            """, (product_id,))
            price = cursor.fetchone()[0]
            total_amount = price * quantity
            
            cursor.execute("""
                INSERT INTO orders (user_id, product_id, quantity, total_amount, status, created_at)
                VALUES (%s, %s, %s, %s, %s, DATE_SUB(NOW(), INTERVAL %s HOUR))
            """, (i % 100, product_id, quantity, total_amount, 'completed', i % 24))
    
    def demo_simple_caching(self):
        """Demonstrate basic caching functionality"""
        print("🔄 Basic Caching Demo")
        print("-" * 30)
        
        # Query to cache
        query = "SELECT * FROM products WHERE category = %s ORDER BY price DESC LIMIT 10"
        params = ('Electronics',)
        
        # First execution (cache miss)
        print("First execution (cache miss):")
        result1 = self.execute_query_with_cache(query, params, use_cache=True)
        print(f"  Execution time: {result1['execution_time']:.4f}s")
        print(f"  From cache: {result1['from_cache']}")
        print(f"  Results: {len(result1['data'])} rows")
        
        # Second execution (cache hit)
        print("\nSecond execution (cache hit):")
        result2 = self.execute_query_with_cache(query, params, use_cache=True)
        print(f"  Execution time: {result2['execution_time']:.4f}s")
        print(f"  From cache: {result2['from_cache']}")
        print(f"  Results: {len(result2['data'])} rows")
        
        # Performance improvement
        improvement = result1['execution_time'] / result2['execution_time']
        print(f"\nPerformance improvement: {improvement:.1f}x faster")
    
    def demo_complex_query_caching(self):
        """Demonstrate caching for complex queries"""
        print("\n🔍 Complex Query Caching Demo")
        print("-" * 40)
        
        # Complex query with joins and aggregations
        query = """
            SELECT 
                p.category,
                COUNT(o.id) as order_count,
                SUM(o.total_amount) as total_revenue,
                AVG(o.total_amount) as avg_order_value,
                MAX(o.created_at) as last_order_date
            FROM products p
            JOIN orders o ON p.id = o.product_id
            WHERE o.status = 'completed'
            AND o.created_at >= DATE_SUB(NOW(), INTERVAL 7 DAY)
            GROUP BY p.category
            ORDER BY total_revenue DESC
        """
        
        # Execute without cache
        print("Without cache:")
        start_time = time.time()
        result_no_cache = self.execute_query_with_cache(query, use_cache=False)
        no_cache_time = time.time() - start_time
        print(f"  Execution time: {no_cache_time:.4f}s")
        print(f"  Results: {len(result_no_cache['data'])} rows")
        
        # Execute with cache
        print("\nWith cache:")
        start_time = time.time()
        result_with_cache = self.execute_query_with_cache(query, use_cache=True)
        with_cache_time = time.time() - start_time
        print(f"  Execution time: {with_cache_time:.4f}s")
        print(f"  From cache: {result_with_cache['from_cache']}")
        print(f"  Results: {len(result_with_cache['data'])} rows")
        
        # Show cache statistics
        print(f"\nCache statistics:")
        print(f"  Cache hits: {self.cache_hits}")
        print(f"  Cache misses: {self.cache_misses}")
        if self.cache_hits + self.cache_misses > 0:
            hit_rate = self.cache_hits / (self.cache_hits + self.cache_misses) * 100
            print(f"  Hit rate: {hit_rate:.1f}%")
    
    def demo_cache_invalidation(self):
        """Demonstrate cache invalidation strategies"""
        print("\n🗑️ Cache Invalidation Demo")
        print("-" * 35)
        
        # Query to cache
        query = "SELECT COUNT(*) as total_orders FROM orders WHERE status = 'completed'"
        
        # Get initial count
        result1 = self.execute_query_with_cache(query, use_cache=True)
        print(f"Initial count: {result1['data'][0][0]}")
        
        # Simulate data update
        print("Simulating data update...")
        with self.get_mysql_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO orders (user_id, product_id, quantity, total_amount, status)
                VALUES (999, 1, 1, 1299.99, 'completed')
            """)
            conn.commit()
        
        # Query again (should get cached result)
        result2 = self.execute_query_with_cache(query, use_cache=True)
        print(f"Count after update (cached): {result2['data'][0][0]}")
        print(f"From cache: {result2['from_cache']}")
        
        # Invalidate cache and query again
        print("Invalidating cache...")
        cache_key = self.generate_cache_key(query)
        self.redis_client.delete(cache_key)
        
        result3 = self.execute_query_with_cache(query, use_cache=True)
        print(f"Count after cache invalidation: {result3['data'][0][0]}")
        print(f"From cache: {result3['from_cache']}")
    
    def demo_cache_patterns(self):
        """Demonstrate different caching patterns"""
        print("\n🎯 Caching Patterns Demo")
        print("-" * 30)
        
        # Pattern 1: Query result caching
        print("1. Query Result Caching:")
        query = "SELECT * FROM products WHERE price > %s ORDER BY price DESC"
        params = (100,)
        
        result = self.execute_query_with_cache(query, params, ttl=60)
        print(f"   Cached query results for 60 seconds")
        print(f"   Execution time: {result['execution_time']:.4f}s")
        
        # Pattern 2: Aggregated data caching
        print("\n2. Aggregated Data Caching:")
        agg_query = """
            SELECT 
                DATE(created_at) as order_date,
                COUNT(*) as daily_orders,
                SUM(total_amount) as daily_revenue
            FROM orders 
            WHERE created_at >= DATE_SUB(NOW(), INTERVAL 30 DAY)
            GROUP BY DATE(created_at)
            ORDER BY order_date DESC
        """
        
        agg_result = self.execute_query_with_cache(agg_query, ttl=300)  # 5 minutes
        print(f"   Cached aggregated data for 5 minutes")
        print(f"   Execution time: {agg_result['execution_time']:.4f}s")
        print(f"   Results: {len(agg_result['data'])} days")
        
        # Pattern 3: User-specific caching
        print("\n3. User-Specific Caching:")
        user_query = "SELECT * FROM orders WHERE user_id = %s ORDER BY created_at DESC LIMIT 10"
        user_params = (1,)
        
        user_result = self.execute_query_with_cache(user_query, user_params, ttl=120)
        print(f"   Cached user-specific data for 2 minutes")
        print(f"   Execution time: {user_result['execution_time']:.4f}s")
        print(f"   Results: {len(user_result['data'])} orders")
    
    def benchmark_caching_performance(self, num_iterations: int = 100):
        """Benchmark caching performance"""
        print(f"\n📊 Caching Performance Benchmark ({num_iterations} iterations)")
        print("-" * 55)
        
        queries = [
            ("SELECT * FROM products WHERE category = %s", ('Electronics',)),
            ("SELECT COUNT(*) FROM orders WHERE status = %s", ('completed',)),
            ("SELECT * FROM products WHERE price BETWEEN %s AND %s", (50, 200)),
            ("SELECT p.name, COUNT(o.id) FROM products p LEFT JOIN orders o ON p.id = o.product_id GROUP BY p.id", None),
            ("SELECT * FROM orders WHERE created_at >= DATE_SUB(NOW(), INTERVAL 1 DAY)", None)
        ]
        
        # Test without cache
        print("Testing without cache...")
        no_cache_times = []
        for i in range(num_iterations):
            query, params = queries[i % len(queries)]
            result = self.execute_query_with_cache(query, params, use_cache=False)
            no_cache_times.append(result['execution_time'])
        
        # Test with cache
        print("Testing with cache...")
        with_cache_times = []
        for i in range(num_iterations):
            query, params = queries[i % len(queries)]
            result = self.execute_query_with_cache(query, params, use_cache=True)
            with_cache_times.append(result['execution_time'])
        
        # Calculate statistics
        no_cache_avg = statistics.mean(no_cache_times)
        with_cache_avg = statistics.mean(with_cache_times)
        improvement = no_cache_avg / with_cache_avg
        
        print(f"\nResults:")
        print(f"  Without cache - Avg: {no_cache_avg:.4f}s, P95: {sorted(no_cache_times)[int(len(no_cache_times) * 0.95)]:.4f}s")
        print(f"  With cache - Avg: {with_cache_avg:.4f}s, P95: {sorted(with_cache_times)[int(len(with_cache_times) * 0.95)]:.4f}s")
        print(f"  Performance improvement: {improvement:.1f}x faster")
        print(f"  Cache hit rate: {self.cache_hits / (self.cache_hits + self.cache_misses) * 100:.1f}%")
    
    def run_full_demo(self):
        """Run the complete caching demo"""
        print("🚀 Redis Caching for MySQL Demo")
        print("=" * 50)
        
        # Test Redis connection
        try:
            self.redis_client.ping()
            print("✅ Redis connection successful")
        except redis.RedisError as e:
            print(f"❌ Redis connection failed: {e}")
            return
        
        # Setup demo data
        print("\nSetting up demo data...")
        self.setup_demo_data()
        
        # Run demos
        self.demo_simple_caching()
        self.demo_complex_query_caching()
        self.demo_cache_invalidation()
        self.demo_cache_patterns()
        self.benchmark_caching_performance()
        
        print("\n✅ Caching demo completed!")
        
        # Show final cache statistics
        print(f"\nFinal cache statistics:")
        print(f"  Total cache hits: {self.cache_hits}")
        print(f"  Total cache misses: {self.cache_misses}")
        if self.cache_hits + self.cache_misses > 0:
            hit_rate = self.cache_hits / (self.cache_hits + self.cache_misses) * 100
            print(f"  Overall hit rate: {hit_rate:.1f}%")

def main():
    """Main function to run the demo"""
    # MySQL configuration
    mysql_config = {
        'host': 'localhost',
        'user': 'root',
        'password': 'password',
        'database': 'mysql_scaling_demo',
        'autocommit': True
    }
    
    # Redis configuration
    redis_config = {
        'host': 'localhost',
        'port': 6379,
        'db': 0,
        'decode_responses': True
    }
    
    demo = RedisCachingDemo(mysql_config, redis_config)
    
    try:
        demo.run_full_demo()
    except mysql.connector.Error as e:
        print(f"❌ MySQL error: {e}")
    except redis.RedisError as e:
        print(f"❌ Redis error: {e}")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
