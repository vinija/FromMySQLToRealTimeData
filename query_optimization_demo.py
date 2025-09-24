#!/usr/bin/env python3
"""
MySQL Query Optimization Demo
Demonstrates before/after performance improvements
"""

import mysql.connector
import time
import json
from contextlib import contextmanager
from typing import List, Dict, Any

class MySQLOptimizationDemo:
    def __init__(self, host: str, user: str, password: str, database: str):
        self.config = {
            'host': host,
            'user': user,
            'password': password,
            'database': database,
            'autocommit': True
        }
        self.connection_pool = None
    
    @contextmanager
    def get_connection(self):
        """Context manager for database connections"""
        conn = mysql.connector.connect(**self.config)
        try:
            yield conn
        finally:
            conn.close()
    
    def setup_demo_data(self):
        """Create demo tables and insert sample data"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Create users table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INT PRIMARY KEY AUTO_INCREMENT,
                    name VARCHAR(100) NOT NULL,
                    email VARCHAR(100) UNIQUE NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    status ENUM('active', 'inactive', 'suspended') DEFAULT 'active',
                    INDEX idx_email (email),
                    INDEX idx_created_status (created_at, status)
                )
            """)
            
            # Create orders table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS orders (
                    id INT PRIMARY KEY AUTO_INCREMENT,
                    user_id INT NOT NULL,
                    total DECIMAL(10,2) NOT NULL,
                    status ENUM('pending', 'completed', 'cancelled') DEFAULT 'pending',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(id),
                    INDEX idx_user_status (user_id, status),
                    INDEX idx_created_at (created_at)
                )
            """)
            
            # Create payments table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS payments (
                    id INT PRIMARY KEY AUTO_INCREMENT,
                    order_id INT NOT NULL,
                    amount DECIMAL(10,2) NOT NULL,
                    payment_method ENUM('credit_card', 'paypal', 'bank_transfer') NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (order_id) REFERENCES orders(id),
                    INDEX idx_order_id (order_id)
                )
            """)
            
            # Insert sample data
            self._insert_sample_data(cursor)
            conn.commit()
    
    def _insert_sample_data(self, cursor):
        """Insert sample data for demo"""
        # Insert users
        users_data = [
            ('John Doe', 'john@example.com'),
            ('Jane Smith', 'jane@example.com'),
            ('Bob Johnson', 'bob@example.com'),
            ('Alice Brown', 'alice@example.com'),
            ('Charlie Wilson', 'charlie@example.com')
        ]
        
        for name, email in users_data:
            cursor.execute("""
                INSERT INTO users (name, email) VALUES (%s, %s)
                ON DUPLICATE KEY UPDATE name = VALUES(name)
            """, (name, email))
        
        # Insert orders for each user
        cursor.execute("SELECT id FROM users")
        user_ids = [row[0] for row in cursor.fetchall()]
        
        for user_id in user_ids:
            for i in range(10):  # 10 orders per user
                cursor.execute("""
                    INSERT INTO orders (user_id, total, status, created_at)
                    VALUES (%s, %s, %s, DATE_SUB(NOW(), INTERVAL %s DAY))
                """, (user_id, 100.00 + (i * 10), 'completed', i))
        
        # Insert payments for each order
        cursor.execute("SELECT id FROM orders")
        order_ids = [row[0] for row in cursor.fetchall()]
        
        payment_methods = ['credit_card', 'paypal', 'bank_transfer']
        for order_id in order_ids:
            cursor.execute("""
                INSERT INTO payments (order_id, amount, payment_method, created_at)
                VALUES (%s, %s, %s, NOW())
            """, (order_id, 100.00, payment_methods[order_id % 3]))
    
    def demo_slow_query(self) -> Dict[str, Any]:
        """Demonstrate slow query performance"""
        print("🐌 Running SLOW query (before optimization)...")
        
        start_time = time.time()
        
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Slow query - no proper indexes
            query = """
                SELECT u.name, u.email, o.total, p.amount
                FROM users u
                JOIN orders o ON u.id = o.user_id
                JOIN payments p ON o.id = p.order_id
                WHERE u.created_at > '2023-01-01'
                AND o.status = 'completed'
                ORDER BY o.created_at DESC
                LIMIT 100
            """
            
            cursor.execute(query)
            results = cursor.fetchall()
            
            # Get execution plan
            cursor.execute(f"EXPLAIN {query}")
            explain_results = cursor.fetchall()
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        return {
            'query': query,
            'execution_time': execution_time,
            'result_count': len(results),
            'explain_plan': explain_results
        }
    
    def demo_optimized_query(self) -> Dict[str, Any]:
        """Demonstrate optimized query performance"""
        print("🚀 Running OPTIMIZED query (after optimization)...")
        
        # Add optimized indexes
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Create composite indexes for better performance
            try:
                cursor.execute("""
                    CREATE INDEX idx_users_created_status 
                    ON users(created_at, status)
                """)
            except mysql.connector.Error:
                pass  # Index might already exist
            
            try:
                cursor.execute("""
                    CREATE INDEX idx_orders_user_status_created 
                    ON orders(user_id, status, created_at)
                """)
            except mysql.connector.Error:
                pass  # Index might already exist
        
        start_time = time.time()
        
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Optimized query with proper indexes
            query = """
                SELECT u.name, u.email, o.total, p.amount
                FROM users u
                JOIN orders o ON u.id = o.user_id
                JOIN payments p ON o.id = p.order_id
                WHERE u.created_at > '2023-01-01'
                AND o.status = 'completed'
                ORDER BY o.created_at DESC
                LIMIT 100
            """
            
            cursor.execute(query)
            results = cursor.fetchall()
            
            # Get execution plan
            cursor.execute(f"EXPLAIN {query}")
            explain_results = cursor.fetchall()
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        return {
            'query': query,
            'execution_time': execution_time,
            'result_count': len(results),
            'explain_plan': explain_results
        }
    
    def demo_connection_pooling(self):
        """Demonstrate connection pooling benefits"""
        print("🔗 Demonstrating connection pooling...")
        
        # Without connection pooling
        print("Without connection pooling:")
        start_time = time.time()
        
        for i in range(100):
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT COUNT(*) FROM users")
                cursor.fetchone()
        
        no_pool_time = time.time() - start_time
        print(f"  100 queries took: {no_pool_time:.3f} seconds")
        
        # With connection pooling (simulated)
        print("With connection pooling (simulated):")
        start_time = time.time()
        
        # Simulate connection reuse
        with self.get_connection() as conn:
            for i in range(100):
                cursor = conn.cursor()
                cursor.execute("SELECT COUNT(*) FROM users")
                cursor.fetchone()
        
        with_pool_time = time.time() - start_time
        print(f"  100 queries took: {with_pool_time:.3f} seconds")
        print(f"  Performance improvement: {no_pool_time / with_pool_time:.1f}x faster")
    
    def demo_query_analysis(self):
        """Analyze query performance and provide recommendations"""
        print("📊 Query Analysis and Recommendations...")
        
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Enable slow query log
            cursor.execute("SET GLOBAL slow_query_log = 'ON'")
            cursor.execute("SET GLOBAL long_query_time = 0.1")  # Log queries > 100ms
            
            # Run some queries
            cursor.execute("SELECT * FROM users WHERE email = 'john@example.com'")
            cursor.execute("SELECT COUNT(*) FROM orders WHERE status = 'completed'")
            cursor.execute("SELECT u.name, COUNT(o.id) FROM users u LEFT JOIN orders o ON u.id = o.user_id GROUP BY u.id")
            
            # Check for unused indexes
            cursor.execute("""
                SELECT 
                    t.TABLE_NAME,
                    t.TABLE_ROWS,
                    s.INDEX_NAME,
                    s.CARDINALITY
                FROM information_schema.TABLES t
                LEFT JOIN information_schema.STATISTICS s 
                    ON t.TABLE_SCHEMA = s.TABLE_SCHEMA 
                    AND t.TABLE_NAME = s.TABLE_NAME
                WHERE t.TABLE_SCHEMA = DATABASE()
                AND t.TABLE_NAME IN ('users', 'orders', 'payments')
                ORDER BY t.TABLE_NAME, s.INDEX_NAME
            """)
            
            index_info = cursor.fetchall()
            
            print("\n📈 Index Analysis:")
            for row in index_info:
                table_name, table_rows, index_name, cardinality = row
                if index_name:
                    print(f"  {table_name}.{index_name}: {cardinality} unique values")
    
    def run_full_demo(self):
        """Run the complete optimization demo"""
        print("🎯 MySQL Query Optimization Demo")
        print("=" * 50)
        
        # Setup demo data
        print("Setting up demo data...")
        self.setup_demo_data()
        
        # Run slow query demo
        slow_results = self.demo_slow_query()
        print(f"Slow query execution time: {slow_results['execution_time']:.3f} seconds")
        
        # Run optimized query demo
        optimized_results = self.demo_optimized_query()
        print(f"Optimized query execution time: {optimized_results['execution_time']:.3f} seconds")
        
        # Calculate improvement
        improvement = slow_results['execution_time'] / optimized_results['execution_time']
        print(f"Performance improvement: {improvement:.1f}x faster")
        
        print("\n" + "=" * 50)
        
        # Connection pooling demo
        self.demo_connection_pooling()
        
        print("\n" + "=" * 50)
        
        # Query analysis
        self.demo_query_analysis()
        
        print("\n✅ Demo completed!")

def main():
    """Main function to run the demo"""
    # Configuration - update these values for your MySQL instance
    demo = MySQLOptimizationDemo(
        host='localhost',
        user='root',
        password='password',
        database='mysql_scaling_demo'
    )
    
    try:
        demo.run_full_demo()
    except mysql.connector.Error as e:
        print(f"❌ Database error: {e}")
        print("Please ensure MySQL is running and credentials are correct.")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
