#!/usr/bin/env python3
"""
MySQL Scaling Webinar Setup Script
Automates the setup process for running the demos
"""

import os
import sys
import subprocess
import mysql.connector
import redis
from pathlib import Path

class MySQLScalingSetup:
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.mysql_config = {
            'host': 'localhost',
            'user': 'root',
            'password': 'password',  # Update this
            'database': 'mysql_scaling_demo'
        }
        self.redis_config = {
            'host': 'localhost',
            'port': 6379,
            'db': 0
        }
    
    def check_python_version(self):
        """Check if Python version is compatible"""
        print("🐍 Checking Python version...")
        if sys.version_info < (3, 8):
            print("❌ Python 3.8 or higher is required")
            print(f"   Current version: {sys.version}")
            return False
        print(f"✅ Python {sys.version.split()[0]} is compatible")
        return True
    
    def install_dependencies(self):
        """Install Python dependencies"""
        print("\n📦 Installing Python dependencies...")
        try:
            subprocess.run([
                sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'
            ], check=True, cwd=self.project_root)
            print("✅ Dependencies installed successfully")
            return True
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to install dependencies: {e}")
            return False
    
    def check_mysql_connection(self):
        """Check MySQL connection and setup database"""
        print("\n🗄️ Checking MySQL connection...")
        try:
            # Test connection
            conn = mysql.connector.connect(
                host=self.mysql_config['host'],
                user=self.mysql_config['user'],
                password=self.mysql_config['password']
            )
            cursor = conn.cursor()
            
            # Create database if it doesn't exist
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {self.mysql_config['database']}")
            cursor.execute(f"USE {self.mysql_config['database']}")
            
            print("✅ MySQL connection successful")
            print(f"✅ Database '{self.mysql_config['database']}' ready")
            
            cursor.close()
            conn.close()
            return True
            
        except mysql.connector.Error as e:
            print(f"❌ MySQL connection failed: {e}")
            print("   Please ensure MySQL is running and credentials are correct")
            return False
    
    def check_redis_connection(self):
        """Check Redis connection"""
        print("\n🔴 Checking Redis connection...")
        try:
            r = redis.Redis(**self.redis_config)
            r.ping()
            print("✅ Redis connection successful")
            return True
        except redis.RedisError as e:
            print(f"❌ Redis connection failed: {e}")
            print("   Please ensure Redis is running")
            return False
    
    def create_demo_tables(self):
        """Create demo tables for the demos"""
        print("\n🏗️ Creating demo tables...")
        try:
            conn = mysql.connector.connect(**self.mysql_config)
            cursor = conn.cursor()
            
            # Create users table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INT PRIMARY KEY AUTO_INCREMENT,
                    name VARCHAR(100) NOT NULL,
                    email VARCHAR(100) UNIQUE NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    status ENUM('active', 'inactive', 'suspended') DEFAULT 'active'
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
                    FOREIGN KEY (user_id) REFERENCES users(id)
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
                    FOREIGN KEY (order_id) REFERENCES orders(id)
                )
            """)
            
            # Create demo_data table for connection pooling demo
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS demo_data (
                    id INT PRIMARY KEY AUTO_INCREMENT,
                    value VARCHAR(255) NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Create products table for caching demo
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS products (
                    id INT PRIMARY KEY AUTO_INCREMENT,
                    name VARCHAR(255) NOT NULL,
                    category VARCHAR(100) NOT NULL,
                    price DECIMAL(10,2) NOT NULL,
                    stock_quantity INT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
                )
            """)
            
            conn.commit()
            print("✅ Demo tables created successfully")
            
            cursor.close()
            conn.close()
            return True
            
        except mysql.connector.Error as e:
            print(f"❌ Failed to create demo tables: {e}")
            return False
    
    def insert_sample_data(self):
        """Insert sample data for demos"""
        print("\n📊 Inserting sample data...")
        try:
            conn = mysql.connector.connect(**self.mysql_config)
            cursor = conn.cursor()
            
            # Insert sample users
            users_data = [
                ('John Doe', 'john@example.com'),
                ('Jane Smith', 'jane@example.com'),
                ('Bob Johnson', 'bob@example.com'),
                ('Alice Brown', 'alice@example.com'),
                ('Charlie Wilson', 'charlie@example.com')
            ]
            
            for name, email in users_data:
                cursor.execute("""
                    INSERT IGNORE INTO users (name, email) VALUES (%s, %s)
                """, (name, email))
            
            # Insert sample orders
            cursor.execute("SELECT id FROM users LIMIT 5")
            user_ids = [row[0] for row in cursor.fetchall()]
            
            for user_id in user_ids:
                for i in range(10):  # 10 orders per user
                    cursor.execute("""
                        INSERT IGNORE INTO orders (user_id, total, status, created_at)
                        VALUES (%s, %s, %s, DATE_SUB(NOW(), INTERVAL %s DAY))
                    """, (user_id, 100.00 + (i * 10), 'completed', i))
            
            # Insert sample payments
            cursor.execute("SELECT id FROM orders LIMIT 50")
            order_ids = [row[0] for row in cursor.fetchall()]
            
            payment_methods = ['credit_card', 'paypal', 'bank_transfer']
            for order_id in order_ids:
                cursor.execute("""
                    INSERT IGNORE INTO payments (order_id, amount, payment_method, created_at)
                    VALUES (%s, %s, %s, NOW())
                """, (order_id, 100.00, payment_methods[order_id % 3]))
            
            # Insert demo data for connection pooling
            for i in range(1000):
                cursor.execute("""
                    INSERT IGNORE INTO demo_data (value) VALUES (%s)
                """, (f"demo_value_{i}",))
            
            # Insert sample products
            products_data = [
                ('Laptop Pro', 'Electronics', 1299.99, 50),
                ('Gaming Mouse', 'Electronics', 79.99, 200),
                ('Wireless Headphones', 'Electronics', 199.99, 100),
                ('Office Chair', 'Furniture', 299.99, 30),
                ('Desk Lamp', 'Furniture', 49.99, 75)
            ]
            
            for name, category, price, stock in products_data:
                cursor.execute("""
                    INSERT IGNORE INTO products (name, category, price, stock_quantity)
                    VALUES (%s, %s, %s, %s)
                """, (name, category, price, stock))
            
            conn.commit()
            print("✅ Sample data inserted successfully")
            
            cursor.close()
            conn.close()
            return True
            
        except mysql.connector.Error as e:
            print(f"❌ Failed to insert sample data: {e}")
            return False
    
    def create_config_file(self):
        """Create configuration file for demos"""
        print("\n⚙️ Creating configuration file...")
        config_content = f"""# MySQL Scaling Webinar Configuration

# MySQL Configuration
MYSQL_HOST = '{self.mysql_config['host']}'
MYSQL_USER = '{self.mysql_config['user']}'
MYSQL_PASSWORD = '{self.mysql_config['password']}'
MYSQL_DATABASE = '{self.mysql_config['database']}'

# Redis Configuration
REDIS_HOST = '{self.redis_config['host']}'
REDIS_PORT = {self.redis_config['port']}
REDIS_DB = {self.redis_config['db']}

# Demo Configuration
DEMO_DATA_SIZE = 1000
DEMO_QUERY_COUNT = 100
DEMO_THREAD_COUNT = 10
"""
        
        config_file = self.project_root / 'config.py'
        with open(config_file, 'w') as f:
            f.write(config_content)
        
        print("✅ Configuration file created: config.py")
        return True
    
    def run_quick_test(self):
        """Run a quick test to verify everything works"""
        print("\n🧪 Running quick test...")
        try:
            # Test MySQL
            conn = mysql.connector.connect(**self.mysql_config)
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM users")
            user_count = cursor.fetchone()[0]
            print(f"✅ MySQL test: {user_count} users found")
            cursor.close()
            conn.close()
            
            # Test Redis
            r = redis.Redis(**self.redis_config)
            r.set('test_key', 'test_value')
            test_value = r.get('test_key')
            if test_value == b'test_value':
                print("✅ Redis test: Key-value operations working")
            r.delete('test_key')
            
            print("✅ All tests passed!")
            return True
            
        except Exception as e:
            print(f"❌ Quick test failed: {e}")
            return False
    
    def print_next_steps(self):
        """Print next steps for the user"""
        print("\n🎉 Setup completed successfully!")
        print("\n📋 Next steps:")
        print("1. Run the query optimization demo:")
        print("   python demos/query_optimization_demo.py")
        print("\n2. Run the connection pooling demo:")
        print("   python demos/connection_pooling_demo.py")
        print("\n3. Run the Redis caching demo:")
        print("   python demos/redis_caching_demo.py")
        print("\n4. Read the presentation materials:")
        print("   open MySQL_Scaling_Presentation.md")
        print("\n5. Explore the case studies:")
        print("   open case_studies/")
        print("\n6. Check the architecture diagrams:")
        print("   open architecture_diagrams/")
        print("\n7. Review the cost analysis:")
        print("   open cost_analysis/")
        print("\n💡 Tip: Update the database credentials in config.py if needed")
    
    def run_setup(self):
        """Run the complete setup process"""
        print("🚀 MySQL Scaling Webinar Setup")
        print("=" * 50)
        
        steps = [
            ("Python Version", self.check_python_version),
            ("Dependencies", self.install_dependencies),
            ("MySQL Connection", self.check_mysql_connection),
            ("Redis Connection", self.check_redis_connection),
            ("Demo Tables", self.create_demo_tables),
            ("Sample Data", self.insert_sample_data),
            ("Configuration", self.create_config_file),
            ("Quick Test", self.run_quick_test)
        ]
        
        for step_name, step_func in steps:
            if not step_func():
                print(f"\n❌ Setup failed at step: {step_name}")
                print("Please fix the issue and run the setup again")
                return False
        
        self.print_next_steps()
        return True

def main():
    """Main function"""
    setup = MySQLScalingSetup()
    
    # Check if running from correct directory
    if not (Path.cwd() / 'requirements.txt').exists():
        print("❌ Please run this script from the project root directory")
        print("   cd mysql-scaling-webinar")
        print("   python setup.py")
        sys.exit(1)
    
    success = setup.run_setup()
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
