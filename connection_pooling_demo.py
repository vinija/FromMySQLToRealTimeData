#!/usr/bin/env python3
"""
MySQL Connection Pooling Demo
Demonstrates the benefits of connection pooling vs direct connections
"""

import mysql.connector
import time
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import contextmanager
from typing import List, Dict, Any
import statistics

class ConnectionPoolingDemo:
    def __init__(self, host: str, user: str, password: str, database: str):
        self.config = {
            'host': host,
            'user': user,
            'password': password,
            'database': database,
            'autocommit': True
        }
        self.pool_config = {
            **self.config,
            'pool_name': 'mysql_pool',
            'pool_size': 10,
            'pool_reset_session': True,
            'pool_pre_ping': True
        }
    
    def setup_demo_data(self):
        """Create demo table and insert sample data"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Create demo table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS demo_data (
                    id INT PRIMARY KEY AUTO_INCREMENT,
                    value VARCHAR(255) NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    INDEX idx_value (value)
                )
            """)
            
            # Insert sample data
            cursor.execute("DELETE FROM demo_data")  # Clear existing data
            
            for i in range(1000):
                cursor.execute("""
                    INSERT INTO demo_data (value) VALUES (%s)
                """, (f"demo_value_{i}",))
            
            conn.commit()
    
    @contextmanager
    def get_connection(self):
        """Get a direct database connection"""
        conn = mysql.connector.connect(**self.config)
        try:
            yield conn
        finally:
            conn.close()
    
    @contextmanager
    def get_pooled_connection(self):
        """Get a connection from the pool"""
        conn = mysql.connector.connect(**self.pool_config)
        try:
            yield conn
        finally:
            conn.close()
    
    def execute_query_direct(self, query: str, params: tuple = None) -> Any:
        """Execute query using direct connection"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            return cursor.fetchall()
    
    def execute_query_pooled(self, query: str, params: tuple = None) -> Any:
        """Execute query using pooled connection"""
        with self.get_pooled_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            return cursor.fetchall()
    
    def benchmark_direct_connections(self, num_queries: int, num_threads: int) -> Dict[str, Any]:
        """Benchmark direct connections"""
        print(f"🔗 Testing {num_queries} queries with {num_threads} threads using DIRECT connections...")
        
        def worker(thread_id: int, queries_per_thread: int) -> List[float]:
            thread_times = []
            for i in range(queries_per_thread):
                start_time = time.time()
                self.execute_query_direct("SELECT COUNT(*) FROM demo_data WHERE value LIKE %s", (f"%{i}%",))
                end_time = time.time()
                thread_times.append(end_time - start_time)
            return thread_times
        
        start_time = time.time()
        all_times = []
        
        with ThreadPoolExecutor(max_workers=num_threads) as executor:
            queries_per_thread = num_queries // num_threads
            futures = [
                executor.submit(worker, i, queries_per_thread) 
                for i in range(num_threads)
            ]
            
            for future in as_completed(futures):
                all_times.extend(future.result())
        
        total_time = time.time() - start_time
        
        return {
            'total_time': total_time,
            'queries_per_second': num_queries / total_time,
            'avg_query_time': statistics.mean(all_times),
            'median_query_time': statistics.median(all_times),
            'p95_query_time': sorted(all_times)[int(len(all_times) * 0.95)],
            'p99_query_time': sorted(all_times)[int(len(all_times) * 0.99)]
        }
    
    def benchmark_pooled_connections(self, num_queries: int, num_threads: int) -> Dict[str, Any]:
        """Benchmark pooled connections"""
        print(f"🏊 Testing {num_queries} queries with {num_threads} threads using POOLED connections...")
        
        def worker(thread_id: int, queries_per_thread: int) -> List[float]:
            thread_times = []
            for i in range(queries_per_thread):
                start_time = time.time()
                self.execute_query_pooled("SELECT COUNT(*) FROM demo_data WHERE value LIKE %s", (f"%{i}%",))
                end_time = time.time()
                thread_times.append(end_time - start_time)
            return thread_times
        
        start_time = time.time()
        all_times = []
        
        with ThreadPoolExecutor(max_workers=num_threads) as executor:
            queries_per_thread = num_queries // num_threads
            futures = [
                executor.submit(worker, i, queries_per_thread) 
                for i in range(num_threads)
            ]
            
            for future in as_completed(futures):
                all_times.extend(future.result())
        
        total_time = time.time() - start_time
        
        return {
            'total_time': total_time,
            'queries_per_second': num_queries / total_time,
            'avg_query_time': statistics.mean(all_times),
            'median_query_time': statistics.median(all_times),
            'p95_query_time': sorted(all_times)[int(len(all_times) * 0.95)],
            'p99_query_time': sorted(all_times)[int(len(all_times) * 0.99)]
        }
    
    def test_connection_limits(self):
        """Test connection limits and resource usage"""
        print("🔍 Testing connection limits...")
        
        # Test direct connections
        print("Testing direct connections...")
        direct_connections = []
        max_direct = 0
        
        try:
            for i in range(100):  # Try to create many connections
                conn = mysql.connector.connect(**self.config)
                direct_connections.append(conn)
                max_direct = i + 1
        except mysql.connector.Error as e:
            print(f"   Direct connections failed at {max_direct + 1}: {e}")
        finally:
            for conn in direct_connections:
                conn.close()
        
        # Test pooled connections
        print("Testing pooled connections...")
        pooled_connections = []
        max_pooled = 0
        
        try:
            for i in range(100):  # Try to create many connections
                conn = mysql.connector.connect(**self.pool_config)
                pooled_connections.append(conn)
                max_pooled = i + 1
        except mysql.connector.Error as e:
            print(f"   Pooled connections failed at {max_pooled + 1}: {e}")
        finally:
            for conn in pooled_connections:
                conn.close()
        
        print(f"   Max direct connections: {max_direct}")
        print(f"   Max pooled connections: {max_pooled}")
    
    def monitor_connection_usage(self):
        """Monitor current connection usage"""
        print("📊 Current connection usage:")
        
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Get connection statistics
            cursor.execute("SHOW STATUS LIKE 'Threads_connected'")
            threads_connected = cursor.fetchone()[1]
            
            cursor.execute("SHOW STATUS LIKE 'Max_used_connections'")
            max_used_connections = cursor.fetchone()[1]
            
            cursor.execute("SHOW VARIABLES LIKE 'max_connections'")
            max_connections = cursor.fetchone()[1]
            
            print(f"   Current connections: {threads_connected}")
            print(f"   Max used connections: {max_used_connections}")
            print(f"   Max allowed connections: {max_connections}")
            
            # Get process list
            cursor.execute("SHOW PROCESSLIST")
            processes = cursor.fetchall()
            
            print(f"   Active processes: {len(processes)}")
            
            # Show connection details
            print("\n   Connection details:")
            for process in processes[:10]:  # Show first 10 processes
                process_id, user, host, db, command, time, state, info = process
                print(f"     ID: {process_id}, User: {user}, Host: {host}, DB: {db}, Command: {command}")
    
    def run_performance_comparison(self):
        """Run comprehensive performance comparison"""
        print("🚀 MySQL Connection Pooling Performance Comparison")
        print("=" * 60)
        
        # Setup demo data
        print("Setting up demo data...")
        self.setup_demo_data()
        
        # Test scenarios
        test_scenarios = [
            {'queries': 100, 'threads': 1, 'name': 'Single Thread'},
            {'queries': 100, 'threads': 5, 'name': '5 Threads'},
            {'queries': 100, 'threads': 10, 'name': '10 Threads'},
            {'queries': 500, 'threads': 20, 'name': 'High Load (20 Threads)'}
        ]
        
        results = []
        
        for scenario in test_scenarios:
            print(f"\n📊 Testing: {scenario['name']}")
            print("-" * 40)
            
            # Test direct connections
            direct_results = self.benchmark_direct_connections(
                scenario['queries'], 
                scenario['threads']
            )
            
            # Test pooled connections
            pooled_results = self.benchmark_pooled_connections(
                scenario['queries'], 
                scenario['threads']
            )
            
            # Calculate improvement
            qps_improvement = pooled_results['queries_per_second'] / direct_results['queries_per_second']
            avg_time_improvement = direct_results['avg_query_time'] / pooled_results['avg_query_time']
            
            print(f"Direct connections:")
            print(f"  Queries/sec: {direct_results['queries_per_second']:.2f}")
            print(f"  Avg query time: {direct_results['avg_query_time']:.4f}s")
            print(f"  P95 query time: {direct_results['p95_query_time']:.4f}s")
            
            print(f"Pooled connections:")
            print(f"  Queries/sec: {pooled_results['queries_per_second']:.2f}")
            print(f"  Avg query time: {pooled_results['avg_query_time']:.4f}s")
            print(f"  P95 query time: {pooled_results['p95_query_time']:.4f}s")
            
            print(f"Improvement:")
            print(f"  QPS improvement: {qps_improvement:.2f}x")
            print(f"  Avg time improvement: {avg_time_improvement:.2f}x")
            
            results.append({
                'scenario': scenario['name'],
                'direct': direct_results,
                'pooled': pooled_results,
                'qps_improvement': qps_improvement,
                'time_improvement': avg_time_improvement
            })
        
        # Summary
        print("\n" + "=" * 60)
        print("📈 SUMMARY")
        print("=" * 60)
        
        avg_qps_improvement = statistics.mean([r['qps_improvement'] for r in results])
        avg_time_improvement = statistics.mean([r['time_improvement'] for r in results])
        
        print(f"Average QPS improvement: {avg_qps_improvement:.2f}x")
        print(f"Average query time improvement: {avg_time_improvement:.2f}x")
        
        # Connection limits test
        print("\n" + "=" * 60)
        self.test_connection_limits()
        
        # Monitor usage
        print("\n" + "=" * 60)
        self.monitor_connection_usage()
        
        return results

def main():
    """Main function to run the demo"""
    # Configuration - update these values for your MySQL instance
    demo = ConnectionPoolingDemo(
        host='localhost',
        user='root',
        password='password',
        database='mysql_scaling_demo'
    )
    
    try:
        results = demo.run_performance_comparison()
        print("\n✅ Connection pooling demo completed!")
        
        # Save results to file
        import json
        with open('/Users/vinija/Desktop/SSWebinar/demos/connection_pooling_results.json', 'w') as f:
            json.dump(results, f, indent=2, default=str)
        print("Results saved to connection_pooling_results.json")
        
    except mysql.connector.Error as e:
        print(f"❌ Database error: {e}")
        print("Please ensure MySQL is running and credentials are correct.")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
