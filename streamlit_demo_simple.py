#!/usr/bin/env python3
"""
MySQL Scaling Webinar - Simple Streamlit Demo (No Database Required)
A simplified demo application that works without database connections
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import time
import random
from datetime import datetime, timedelta

# Page configuration
st.set_page_config(
    page_title="MySQL Scaling Demo",
    page_icon="🗄️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .demo-section {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
    .metric-card {
        background-color: white;
        padding: 1rem;
        border-radius: 0.5rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        text-align: center;
    }
    .success-metric {
        color: #28a745;
        font-weight: bold;
    }
    .warning-metric {
        color: #ffc107;
        font-weight: bold;
    }
    .danger-metric {
        color: #dc3545;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

def main():
    # Header
    st.markdown('<h1 class="main-header">🗄️ MySQL Scaling Demo</h1>', unsafe_allow_html=True)
    st.markdown('<h2 style="text-align: center; color: #666;">From Single Instance to Real-Time Architecture</h2>', unsafe_allow_html=True)
    
    # Sidebar
    st.sidebar.title("🎯 Demo Navigation")
    demo_section = st.sidebar.selectbox(
        "Choose Demo Section",
        [
            "📊 Performance Overview",
            "🔍 Query Optimization",
            "🏊 Connection Pooling", 
            "⚡ Redis Caching",
            "🏗️ Architecture Evolution",
            "💰 Cost Analysis",
            "📈 Case Studies",
            "🎮 Interactive Demos"
        ]
    )
    
    # Main content based on selection
    if demo_section == "📊 Performance Overview":
        show_performance_overview()
    elif demo_section == "🔍 Query Optimization":
        show_query_optimization()
    elif demo_section == "🏊 Connection Pooling":
        show_connection_pooling()
    elif demo_section == "⚡ Redis Caching":
        show_redis_caching()
    elif demo_section == "🏗️ Architecture Evolution":
        show_architecture_evolution()
    elif demo_section == "💰 Cost Analysis":
        show_cost_analysis()
    elif demo_section == "📈 Case Studies":
        show_case_studies()
    elif demo_section == "🎮 Interactive Demos":
        show_interactive_demos()

def show_performance_overview():
    """Show performance overview dashboard"""
    st.header("📊 Performance Overview")
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="Response Time Improvement",
            value="20x",
            delta="1,900ms → 95ms"
        )
    
    with col2:
        st.metric(
            label="Throughput Increase",
            value="100x",
            delta="1K → 100K QPS"
        )
    
    with col3:
        st.metric(
            label="Cost Reduction",
            value="60%",
            delta="$150K → $60K"
        )
    
    with col4:
        st.metric(
            label="Uptime Improvement",
            value="99.99%",
            delta="+0.49%"
        )
    
    # Response time comparison
    st.subheader("🚀 Response Time Comparison")
    
    # Generate sample data
    single_mysql = [500, 600, 700, 800, 900, 1000, 1200, 1500, 2000, 2500]
    with_replicas = [150, 180, 200, 220, 250, 300, 350, 400, 500, 600]
    with_cache = [50, 60, 70, 80, 90, 100, 120, 150, 200, 250]
    hybrid_arch = [20, 25, 30, 35, 40, 45, 50, 60, 80, 100]
    
    fig = go.Figure()
    
    fig.add_trace(go.Box(
        y=single_mysql,
        name='Single MySQL',
        marker_color='red',
        boxpoints='outliers'
    ))
    
    fig.add_trace(go.Box(
        y=with_replicas,
        name='With Read Replicas',
        marker_color='orange',
        boxpoints='outliers'
    ))
    
    fig.add_trace(go.Box(
        y=with_cache,
        name='With Redis Cache',
        marker_color='blue',
        boxpoints='outliers'
    ))
    
    fig.add_trace(go.Box(
        y=hybrid_arch,
        name='Hybrid Architecture',
        marker_color='green',
        boxpoints='outliers'
    ))
    
    fig.update_layout(
        title="Query Response Time Distribution (ms)",
        yaxis_title="Response Time (ms)",
        showlegend=True,
        height=500
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Throughput scaling
    st.subheader("📈 Throughput Scaling")
    
    users = [10000, 50000, 100000, 500000, 1000000]
    single_qps = [1000, 2000, 3000, 4000, 5000]
    scaled_qps = [10000, 50000, 100000, 500000, 1000000]
    
    fig2 = go.Figure()
    
    fig2.add_trace(go.Scatter(
        x=users,
        y=single_qps,
        mode='lines+markers',
        name='Single MySQL',
        line=dict(color='red', width=3)
    ))
    
    fig2.add_trace(go.Scatter(
        x=users,
        y=scaled_qps,
        mode='lines+markers',
        name='Scaled Architecture',
        line=dict(color='green', width=3)
    ))
    
    fig2.update_layout(
        title="Throughput vs User Load",
        xaxis_title="Concurrent Users",
        yaxis_title="Queries Per Second (QPS)",
        height=400
    )
    
    st.plotly_chart(fig2, use_container_width=True)

def show_query_optimization():
    """Show query optimization demo"""
    st.header("🔍 Query Optimization Demo")
    
    st.markdown("""
    ### The Problem: Slow Queries
    Many applications suffer from poorly optimized queries that can take seconds to execute.
    Let's see how proper indexing and query optimization can dramatically improve performance.
    """)
    
    # Query examples
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("❌ Before: Slow Query")
        st.code("""
-- 2.3 seconds execution time
SELECT u.name, u.email, o.total, p.amount
FROM users u
JOIN orders o ON u.id = o.user_id
JOIN payments p ON o.id = p.order_id
WHERE u.created_at > '2023-01-01'
AND o.status = 'completed'
ORDER BY o.created_at DESC;
        """, language="sql")
        
        st.markdown("**Issues:**")
        st.markdown("- No proper indexes")
        st.markdown("- Complex joins without optimization")
        st.markdown("- Full table scans")
    
    with col2:
        st.subheader("✅ After: Optimized Query")
        st.code("""
-- 0.15 seconds execution time
-- Added indexes:
CREATE INDEX idx_users_created_status 
ON users(created_at, status);

CREATE INDEX idx_orders_user_status 
ON orders(user_id, status, created_at);

SELECT u.name, u.email, o.total, p.amount
FROM users u
JOIN orders o ON u.id = o.user_id
JOIN payments p ON o.id = p.order_id
WHERE u.created_at > '2023-01-01'
AND o.status = 'completed'
ORDER BY o.created_at DESC
LIMIT 1000;
        """, language="sql")
        
        st.markdown("**Improvements:**")
        st.markdown("- Proper composite indexes")
        st.markdown("- Query result limiting")
        st.markdown("- Optimized join order")
    
    # Performance comparison
    st.subheader("📊 Performance Results")
    
    performance_data = {
        'Metric': ['Execution Time', 'CPU Usage', 'Memory Usage', 'Rows Examined'],
        'Before': ['2.3s', '95%', '90%', '1,000,000'],
        'After': ['0.15s', '45%', '60%', '1,000'],
        'Improvement': ['15x faster', '53% less', '33% less', '1000x less']
    }
    
    df = pd.DataFrame(performance_data)
    st.dataframe(df, use_container_width=True)
    
    # Interactive demo
    st.subheader("🎮 Interactive Demo")
    
    if st.button("Run Query Optimization Demo", type="primary"):
        with st.spinner("Running query optimization demo..."):
            # Simulate query execution
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            # Simulate slow query
            status_text.text("Running slow query...")
            for i in range(100):
                progress_bar.progress(i)
                time.sleep(0.02)
            
            slow_time = 2.3
            status_text.text(f"Slow query completed in {slow_time}s")
            
            time.sleep(1)
            
            # Simulate optimized query
            status_text.text("Running optimized query...")
            progress_bar.progress(0)
            for i in range(100):
                progress_bar.progress(i)
                time.sleep(0.001)
            
            fast_time = 0.15
            status_text.text(f"Optimized query completed in {fast_time}s")
            
            improvement = slow_time / fast_time
            st.success(f"🎉 Performance improvement: {improvement:.1f}x faster!")

def show_connection_pooling():
    """Show connection pooling demo"""
    st.header("🏊 Connection Pooling Demo")
    
    st.markdown("""
    ### The Problem: Connection Overhead
    Creating new database connections for each request is expensive and can lead to connection exhaustion.
    Connection pooling reuses connections, dramatically improving performance and resource utilization.
    """)
    
    # Connection pooling comparison
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("❌ Without Connection Pooling")
        st.code("""
# Each request creates new connection
def get_user_data(user_id):
    conn = mysql.connect(
        host='localhost', 
        user='user', 
        password='pass'
    )
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM users WHERE id = %s", 
        (user_id,)
    )
    result = cursor.fetchone()
    conn.close()  # Connection closed
    return result
        """, language="python")
        
        st.markdown("**Issues:**")
        st.markdown("- High connection overhead")
        st.markdown("- Connection pool exhaustion")
        st.markdown("- Resource waste")
    
    with col2:
        st.subheader("✅ With Connection Pooling")
        st.code("""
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
        result = conn.execute(
            "SELECT * FROM users WHERE id = %s", 
            (user_id,)
        )
        return result.fetchone()
        """, language="python")
        
        st.markdown("**Benefits:**")
        st.markdown("- Connection reuse")
        st.markdown("- Better resource utilization")
        st.markdown("- Automatic connection management")
    
    # Performance metrics
    st.subheader("📊 Performance Comparison")
    
    # Simulate performance data
    threads = [1, 5, 10, 20, 50]
    direct_times = [1.0, 2.5, 5.0, 10.0, 25.0]
    pooled_times = [0.2, 0.5, 1.0, 2.0, 5.0]
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=threads,
        y=direct_times,
        mode='lines+markers',
        name='Direct Connections',
        line=dict(color='red', width=3)
    ))
    
    fig.add_trace(go.Scatter(
        x=threads,
        y=pooled_times,
        mode='lines+markers',
        name='Connection Pooling',
        line=dict(color='green', width=3)
    ))
    
    fig.update_layout(
        title="Query Execution Time vs Thread Count",
        xaxis_title="Number of Threads",
        yaxis_title="Total Execution Time (seconds)",
        height=400
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Interactive demo
    st.subheader("🎮 Interactive Demo")
    
    col1, col2 = st.columns(2)
    
    with col1:
        num_queries = st.slider("Number of Queries", 10, 1000, 100)
        num_threads = st.slider("Number of Threads", 1, 50, 10)
    
    with col2:
        if st.button("Run Connection Pooling Demo", type="primary"):
            with st.spinner("Running connection pooling demo..."):
                # Simulate direct connections
                st.text("Testing direct connections...")
                direct_time = num_queries * 0.01  # Simulate overhead
                time.sleep(2)
                
                # Simulate pooled connections
                st.text("Testing pooled connections...")
                pooled_time = num_queries * 0.002  # Much faster
                time.sleep(1)
                
                improvement = direct_time / pooled_time
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Direct Connections", f"{direct_time:.2f}s")
                with col2:
                    st.metric("Pooled Connections", f"{pooled_time:.2f}s")
                with col3:
                    st.metric("Improvement", f"{improvement:.1f}x")

def show_redis_caching():
    """Show Redis caching demo"""
    st.header("⚡ Redis Caching Demo")
    
    st.markdown("""
    ### The Problem: Database Load
    Frequently accessed data causes repeated database queries, creating unnecessary load.
    Redis caching stores frequently accessed data in memory for lightning-fast retrieval.
    """)
    
    # Caching strategy
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("❌ Without Caching")
        st.code("""
# Every request hits the database
def get_user_profile(user_id):
    conn = mysql.connect(...)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM users WHERE id = %s", 
        (user_id,)
    )
    result = cursor.fetchone()
    conn.close()
    return result
        """, language="python")
        
        st.markdown("**Issues:**")
        st.markdown("- Repeated database queries")
        st.markdown("- High database load")
        st.markdown("- Slow response times")
    
    with col2:
        st.subheader("✅ With Redis Caching")
        st.code("""
# Check cache first, fallback to database
def get_user_profile(user_id):
    cache_key = f"user:{user_id}"
    
    # Try cache first
    cached_data = redis_client.get(cache_key)
    if cached_data:
        return json.loads(cached_data)
    
    # Fallback to database
    conn = mysql.connect(...)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM users WHERE id = %s", 
        (user_id,)
    )
    result = cursor.fetchone()
    conn.close()
    
    # Cache the result
    redis_client.setex(
        cache_key, 
        300,  # 5 minutes TTL
        json.dumps(result)
    )
    return result
        """, language="python")
        
        st.markdown("**Benefits:**")
        st.markdown("- Lightning-fast cache hits")
        st.markdown("- Reduced database load")
        st.markdown("- Better scalability")
    
    # Cache hit rate simulation
    st.subheader("📊 Cache Performance")
    
    # Simulate cache hit rates over time
    hours = list(range(24))
    hit_rates = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.85, 0.9, 0.92, 0.94, 
                 0.95, 0.96, 0.97, 0.98, 0.98, 0.97, 0.95, 0.92, 0.88, 0.85, 0.8, 0.7]
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=hours,
        y=hit_rates,
        mode='lines+markers',
        name='Cache Hit Rate',
        line=dict(color='blue', width=3),
        fill='tonexty'
    ))
    
    fig.update_layout(
        title="Cache Hit Rate Over Time",
        xaxis_title="Hour of Day",
        yaxis_title="Cache Hit Rate (%)",
        height=400
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Interactive demo
    st.subheader("🎮 Interactive Demo")
    
    if st.button("Run Caching Demo", type="primary"):
        with st.spinner("Running caching demo..."):
            # Simulate cache behavior
            cache_hits = 0
            cache_misses = 0
            total_requests = 100
            
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            for i in range(total_requests):
                # Simulate cache hit/miss
                if random.random() < 0.8:  # 80% hit rate
                    cache_hits += 1
                    time.sleep(0.001)  # Fast cache hit
                else:
                    cache_misses += 1
                    time.sleep(0.01)  # Slower database query
                
                progress_bar.progress(i + 1)
                status_text.text(f"Processing request {i + 1}/{total_requests}")
            
            hit_rate = cache_hits / total_requests * 100
            avg_response_time = (cache_hits * 0.001 + cache_misses * 0.01) / total_requests
            
            st.success(f"🎉 Cache hit rate: {hit_rate:.1f}%")
            st.success(f"⚡ Average response time: {avg_response_time:.3f}s")

def show_architecture_evolution():
    """Show architecture evolution"""
    st.header("🏗️ Architecture Evolution")
    
    st.markdown("""
    ### From Monolithic to Microservices
    See how architectures evolve from single MySQL instances to sophisticated, scalable systems.
    """)
    
    # Architecture phases
    phases = [
        {
            "name": "Phase 1: Single MySQL",
            "description": "Monolithic database handling all operations",
            "issues": ["Single point of failure", "No horizontal scaling", "Performance bottlenecks"],
            "cost": "$5,000/month",
            "performance": "1K QPS"
        },
        {
            "name": "Phase 2: Read Replicas",
            "description": "Master-slave replication for read scaling",
            "issues": ["Replication lag", "Write bottleneck", "Complex failover"],
            "cost": "$8,000/month",
            "performance": "5K QPS"
        },
        {
            "name": "Phase 3: Caching Layer",
            "description": "Redis caching for frequently accessed data",
            "issues": ["Cache invalidation", "Memory management", "Data consistency"],
            "cost": "$6,000/month",
            "performance": "20K QPS"
        },
        {
            "name": "Phase 4: Microservices",
            "description": "Service decomposition with database per service",
            "issues": ["Distributed complexity", "Data consistency", "Network latency"],
            "cost": "$15,000/month",
            "performance": "50K QPS"
        },
        {
            "name": "Phase 5: Hybrid Architecture",
            "description": "Right tool for right job - MySQL + NoSQL",
            "issues": ["Technology diversity", "Operational complexity", "Team training"],
            "cost": "$12,000/month",
            "performance": "100K QPS"
        }
    ]
    
    # Create timeline
    for i, phase in enumerate(phases):
        with st.expander(f"{phase['name']} - {phase['performance']} QPS"):
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown(f"**Description:** {phase['description']}")
                st.markdown(f"**Monthly Cost:** {phase['cost']}")
                st.markdown(f"**Performance:** {phase['performance']}")
            
            with col2:
                st.markdown("**Challenges:**")
                for issue in phase['issues']:
                    st.markdown(f"- {issue}")
    
    # Performance evolution chart
    st.subheader("📈 Performance Evolution")
    
    phase_names = [phase['name'].split(': ')[1] for phase in phases]
    qps_values = [1000, 5000, 20000, 50000, 100000]
    costs = [5000, 8000, 6000, 15000, 12000]
    
    fig = make_subplots(
        rows=2, cols=1,
        subplot_titles=('QPS Evolution', 'Cost Evolution'),
        vertical_spacing=0.1
    )
    
    fig.add_trace(
        go.Scatter(x=phase_names, y=qps_values, mode='lines+markers', name='QPS'),
        row=1, col=1
    )
    
    fig.add_trace(
        go.Scatter(x=phase_names, y=costs, mode='lines+markers', name='Monthly Cost'),
        row=2, col=1
    )
    
    fig.update_layout(height=600, showlegend=False)
    fig.update_xaxes(title_text="Architecture Phase", row=2, col=1)
    fig.update_yaxes(title_text="QPS", row=1, col=1)
    fig.update_yaxes(title_text="Cost ($)", row=2, col=1)
    
    st.plotly_chart(fig, use_container_width=True)

def show_cost_analysis():
    """Show cost analysis and ROI"""
    st.header("💰 Cost Analysis & ROI")
    
    st.markdown("""
    ### Investment vs Returns
    Scaling MySQL requires upfront investment, but the returns are substantial.
    Let's analyze the costs and benefits across different scenarios.
    """)
    
    # Cost analysis data
    scenarios = ['Small App', 'Medium App', 'Large App', 'Enterprise']
    current_costs = [5000, 15000, 50000, 150000]
    optimized_costs = [3000, 8000, 25000, 80000]
    roi_percentages = [220, 400, 650, 1173]
    
    # ROI comparison
    st.subheader("📊 ROI Comparison by Scenario")
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        x=scenarios,
        y=roi_percentages,
        name='ROI %',
        marker_color=['#ff9999', '#66b3ff', '#99ff99', '#ffcc99']
    ))
    
    fig.update_layout(
        title="Return on Investment by Application Size",
        xaxis_title="Application Size",
        yaxis_title="ROI Percentage (%)",
        height=400
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Cost breakdown
    st.subheader("💵 Cost Breakdown")
    
    cost_df = pd.DataFrame({
        'Scenario': scenarios,
        'Current Cost ($/month)': current_costs,
        'Optimized Cost ($/month)': optimized_costs,
        'Savings ($/month)': [c - o for c, o in zip(current_costs, optimized_costs)],
        'Performance Gain': ['3x', '5x', '10x', '20x'],
        'ROI (%)': roi_percentages
    })
    
    st.dataframe(cost_df, use_container_width=True)
    
    # Interactive ROI calculator
    st.subheader("🧮 ROI Calculator")
    
    col1, col2 = st.columns(2)
    
    with col1:
        current_monthly_cost = st.number_input(
            "Current Monthly Cost ($)", 
            min_value=1000, 
            max_value=1000000, 
            value=10000
        )
        implementation_cost = st.number_input(
            "Implementation Cost ($)", 
            min_value=1000, 
            max_value=500000, 
            value=50000
        )
    
    with col2:
        performance_improvement = st.slider(
            "Performance Improvement (x)", 
            min_value=2.0, 
            max_value=50.0, 
            value=10.0
        )
        cost_reduction = st.slider(
            "Cost Reduction (%)", 
            min_value=10, 
            max_value=80, 
            value=40
        )
    
    # Calculate ROI
    monthly_savings = current_monthly_cost * (cost_reduction / 100)
    annual_savings = monthly_savings * 12
    roi_percentage = (annual_savings - implementation_cost) / implementation_cost * 100
    payback_months = implementation_cost / monthly_savings
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Monthly Savings", f"${monthly_savings:,.0f}")
    
    with col2:
        st.metric("Annual Savings", f"${annual_savings:,.0f}")
    
    with col3:
        st.metric("ROI", f"{roi_percentage:.0f}%")
    
    with col4:
        st.metric("Payback Period", f"{payback_months:.1f} months")

def show_case_studies():
    """Show case studies"""
    st.header("📈 Real-World Case Studies")
    
    case_studies = [
        {
            "company": "Currency Cloud",
            "industry": "Financial Services",
            "scale": "1M+ transactions daily",
            "challenge": "Real-time currency conversion with sub-50ms latency",
            "solution": "Read replicas + Redis caching + Event-driven architecture",
            "results": {
                "performance": "15x improvement",
                "cost": "60% reduction",
                "latency": "15ms average"
            }
        },
        {
            "company": "PT Finnet",
            "industry": "Telecommunications",
            "scale": "50M+ subscribers",
            "challenge": "Complex billing system with 48+ hour processing time",
            "solution": "Microservices + Event sourcing + CQRS",
            "results": {
                "performance": "12x faster billing",
                "accuracy": "99.9%",
                "processing_time": "4 hours"
            }
        },
        {
            "company": "Caliber",
            "industry": "Fitness Technology",
            "scale": "2M+ active users",
            "challenge": "Real-time workout tracking and social features",
            "solution": "Hybrid architecture (MySQL + InfluxDB + Redis)",
            "results": {
                "performance": "100x faster queries",
                "engagement": "40% increase",
                "rating": "4.8/5"
            }
        }
    ]
    
    for case in case_studies:
        with st.expander(f"🏢 {case['company']} - {case['industry']}"):
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown(f"**Scale:** {case['scale']}")
                st.markdown(f"**Challenge:** {case['challenge']}")
                st.markdown(f"**Solution:** {case['solution']}")
            
            with col2:
                st.markdown("**Results:**")
                for metric, value in case['results'].items():
                    st.markdown(f"- **{metric.title()}:** {value}")
    
    # Results visualization
    st.subheader("📊 Results Summary")
    
    companies = [case['company'] for case in case_studies]
    performance_improvements = [15, 12, 100]
    cost_reductions = [60, 70, 50]
    
    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=('Performance Improvement', 'Cost Reduction'),
        specs=[[{"secondary_y": False}, {"secondary_y": False}]]
    )
    
    fig.add_trace(
        go.Bar(x=companies, y=performance_improvements, name='Performance (x)', marker_color='green'),
        row=1, col=1
    )
    
    fig.add_trace(
        go.Bar(x=companies, y=cost_reductions, name='Cost Reduction (%)', marker_color='blue'),
        row=1, col=2
    )
    
    fig.update_layout(height=400, showlegend=False)
    fig.update_xaxes(title_text="Company", row=1, col=1)
    fig.update_xaxes(title_text="Company", row=1, col=2)
    fig.update_yaxes(title_text="Performance Improvement (x)", row=1, col=1)
    fig.update_yaxes(title_text="Cost Reduction (%)", row=1, col=2)
    
    st.plotly_chart(fig, use_container_width=True)

def show_interactive_demos():
    """Show interactive demos"""
    st.header("🎮 Interactive Demos")
    
    st.markdown("""
    ### Hands-On Experience
    Try these interactive demos to see MySQL scaling concepts in action.
    """)
    
    # Demo 1: Performance Simulation
    st.subheader("🚀 Performance Simulation")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Simulate different scaling approaches:**")
        approach = st.selectbox(
            "Choose approach:",
            ["Single MySQL", "Read Replicas", "Redis Cache", "Hybrid Architecture"]
        )
        
        load = st.slider("Simulated Load (QPS)", 100, 10000, 1000)
    
    with col2:
        if st.button("Run Performance Simulation", type="primary"):
            with st.spinner("Running simulation..."):
                # Simulate performance based on approach
                base_latency = 1000  # ms
                
                if approach == "Single MySQL":
                    latency = base_latency
                    max_qps = 1000
                elif approach == "Read Replicas":
                    latency = base_latency * 0.3
                    max_qps = 5000
                elif approach == "Redis Cache":
                    latency = base_latency * 0.1
                    max_qps = 20000
                else:  # Hybrid Architecture
                    latency = base_latency * 0.05
                    max_qps = 100000
                
                # Calculate performance
                if load > max_qps:
                    st.warning(f"⚠️ Load exceeds capacity! Max QPS: {max_qps}")
                    actual_latency = latency * (load / max_qps)
                else:
                    actual_latency = latency
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Response Time", f"{actual_latency:.0f}ms")
                with col2:
                    st.metric("Max QPS", f"{max_qps:,}")
                with col3:
                    st.metric("Load", f"{load:,}")
    
    # Demo 2: Cost Calculator
    st.subheader("💰 Cost Calculator")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Calculate your scaling costs:**")
        current_users = st.number_input("Current Users", 1000, 10000000, 100000)
        growth_rate = st.slider("Annual Growth Rate (%)", 10, 500, 100)
        current_cost = st.number_input("Current Monthly Cost ($)", 1000, 100000, 10000)
    
    with col2:
        if st.button("Calculate Scaling Costs", type="primary"):
            # Calculate scaling requirements
            projected_users = current_users * (1 + growth_rate / 100)
            
            # Estimate costs based on user count
            if projected_users < 100000:
                scaling_cost = current_cost * 1.5
                approach = "Read Replicas + Cache"
            elif projected_users < 1000000:
                scaling_cost = current_cost * 2.0
                approach = "Microservices"
            else:
                scaling_cost = current_cost * 3.0
                approach = "Hybrid Architecture"
            
            # Calculate ROI
            monthly_savings = current_cost * 0.4  # 40% efficiency gain
            annual_savings = monthly_savings * 12
            implementation_cost = scaling_cost * 3  # 3 months setup
            roi = (annual_savings - implementation_cost) / implementation_cost * 100
            
            st.success(f"**Recommended Approach:** {approach}")
            st.success(f"**Monthly Cost:** ${scaling_cost:,.0f}")
            st.success(f"**ROI:** {roi:.0f}%")
    
    # Demo 3: Architecture Builder
    st.subheader("🏗️ Architecture Builder")
    
    st.markdown("**Build your ideal architecture:**")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("**Database Layer:**")
        use_replicas = st.checkbox("Read Replicas", value=True)
        use_sharding = st.checkbox("Database Sharding", value=False)
        use_partitioning = st.checkbox("Table Partitioning", value=True)
    
    with col2:
        st.markdown("**Caching Layer:**")
        use_redis = st.checkbox("Redis Cache", value=True)
        use_cdn = st.checkbox("CDN", value=False)
        cache_ttl = st.slider("Cache TTL (minutes)", 1, 60, 5)
    
    with col3:
        st.markdown("**Application Layer:**")
        use_microservices = st.checkbox("Microservices", value=False)
        use_load_balancer = st.checkbox("Load Balancer", value=True)
        use_monitoring = st.checkbox("Monitoring", value=True)
    
    if st.button("Generate Architecture", type="primary"):
        # Generate architecture summary
        components = []
        
        if use_replicas:
            components.append("Read Replicas")
        if use_sharding:
            components.append("Database Sharding")
        if use_partitioning:
            components.append("Table Partitioning")
        if use_redis:
            components.append("Redis Cache")
        if use_cdn:
            components.append("CDN")
        if use_microservices:
            components.append("Microservices")
        if use_load_balancer:
            components.append("Load Balancer")
        if use_monitoring:
            components.append("Monitoring")
        
        st.success(f"**Your Architecture:** {', '.join(components)}")
        
        # Estimate performance
        base_qps = 1000
        if use_replicas:
            base_qps *= 3
        if use_redis:
            base_qps *= 5
        if use_microservices:
            base_qps *= 10
        
        st.info(f"**Estimated Performance:** {base_qps:,} QPS")

if __name__ == "__main__":
    main()
