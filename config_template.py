# MySQL Scaling Webinar Configuration Template
# Copy this file to config.py and update the values

# MySQL Configuration
MYSQL_HOST = 'localhost'
MYSQL_USER = 'root'
MYSQL_PASSWORD = 'your_password_here'
MYSQL_DATABASE = 'mysql_scaling_demo'

# Redis Configuration
REDIS_HOST = 'localhost'
REDIS_PORT = 6379
REDIS_DB = 0

# InfluxDB Configuration (optional, for Caliber case study)
INFLUXDB_URL = 'http://localhost:8086'
INFLUXDB_TOKEN = 'your_token_here'
INFLUXDB_ORG = 'caliber'
INFLUXDB_BUCKET = 'workouts'

# Demo Configuration
DEMO_DATA_SIZE = 1000
DEMO_QUERY_COUNT = 100
DEMO_THREAD_COUNT = 10

# Performance Monitoring
ENABLE_MONITORING = True
LOG_LEVEL = 'INFO'
LOG_FILE = 'logs/demo.log'

# Cache Configuration
CACHE_TTL = 300  # 5 minutes
CACHE_MAX_SIZE = 10000

# Connection Pool Configuration
POOL_SIZE = 20
MAX_OVERFLOW = 30
POOL_TIMEOUT = 30
POOL_RECYCLE = 3600
