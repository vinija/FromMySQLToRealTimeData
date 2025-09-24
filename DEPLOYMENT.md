# MySQL Scaling Demo - Deployment Guide

## 🚀 Quick Start

### Option 1: Streamlit Cloud (Easiest)

1. **Fork this repository** on GitHub
2. **Go to [Streamlit Cloud](https://share.streamlit.io)**
3. **Click "New app"**
4. **Connect your GitHub repository**
5. **Select the main branch**
6. **Set the main file path**: `streamlit_demo_simple.py`
7. **Click "Deploy"**

**That's it!** Your demo will be live in minutes.

---

### Option 2: Vercel Deployment

1. **Install Vercel CLI**:
   ```bash
   npm i -g vercel
   ```

2. **Deploy**:
   ```bash
   vercel --prod
   ```

3. **Follow the prompts** to connect your GitHub repository

---

### Option 3: Local Development

1. **Clone the repository**:
   ```bash
   git clone https://github.com/yourusername/mysql-scaling-webinar.git
   cd mysql-scaling-webinar
   ```

2. **Install dependencies**:
   ```bash
   pip install -r streamlit_requirements.txt
   ```

3. **Run the demo**:
   ```bash
   streamlit run streamlit_demo_simple.py
   ```

4. **Open your browser** to `http://localhost:8501`

---

### Option 4: Docker Deployment

1. **Build the Docker image**:
   ```bash
   docker build -t mysql-scaling-demo .
   ```

2. **Run the container**:
   ```bash
   docker run -p 8501:8501 mysql-scaling-demo
   ```

3. **Access the demo** at `http://localhost:8501`

---

## 🌐 Production Deployment

### Heroku

1. **Create a `Procfile`**:
   ```
   web: streamlit run streamlit_demo_simple.py --server.port=$PORT --server.address=0.0.0.0
   ```

2. **Deploy to Heroku**:
   ```bash
   git add .
   git commit -m "Deploy to Heroku"
   git push heroku main
   ```

### AWS EC2

1. **Launch an EC2 instance** (t2.micro is sufficient)
2. **Install Docker**:
   ```bash
   sudo yum update -y
   sudo yum install -y docker
   sudo service docker start
   sudo usermod -a -G docker ec2-user
   ```

3. **Deploy using Docker**:
   ```bash
   docker run -d -p 80:8501 --name mysql-demo mysql-scaling-demo
   ```

### Google Cloud Run

1. **Build and push to Google Container Registry**:
   ```bash
   gcloud builds submit --tag gcr.io/PROJECT-ID/mysql-scaling-demo
   ```

2. **Deploy to Cloud Run**:
   ```bash
   gcloud run deploy --image gcr.io/PROJECT-ID/mysql-scaling-demo --platform managed --region us-central1 --allow-unauthenticated
   ```

---

## 🔧 Configuration

### Environment Variables

You can customize the demo using environment variables:

```bash
# Set custom port
export STREAMLIT_SERVER_PORT=8501

# Set custom address
export STREAMLIT_SERVER_ADDRESS=0.0.0.0

# Enable/disable features
export ENABLE_MONITORING=true
export LOG_LEVEL=INFO
```

### Custom Styling

To customize the appearance, modify the CSS in `streamlit_demo_simple.py`:

```python
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1f77b4;  # Change this color
        text-align: center;
        margin-bottom: 2rem;
    }
</style>
""", unsafe_allow_html=True)
```

---

## 📊 Monitoring

### Health Checks

The demo includes health check endpoints:

- **Streamlit Health**: `http://your-domain/_stcore/health`
- **Application Status**: Check the sidebar for connection status

### Logs

View logs in different environments:

**Docker**:
```bash
docker logs mysql-scaling-demo
```

**Heroku**:
```bash
heroku logs --tail
```

**AWS EC2**:
```bash
sudo journalctl -u docker
```

---

## 🚨 Troubleshooting

### Common Issues

#### Port Already in Use
```bash
# Kill process using port 8501
lsof -ti:8501 | xargs kill -9

# Or use a different port
streamlit run streamlit_demo_simple.py --server.port=8502
```

#### Dependencies Not Found
```bash
# Install missing dependencies
pip install streamlit plotly pandas

# Or install from requirements
pip install -r streamlit_requirements.txt
```

#### Memory Issues
```bash
# Increase Docker memory limit
docker run -m 2g -p 8501:8501 mysql-scaling-demo
```

### Performance Optimization

#### For High Traffic
1. **Use a reverse proxy** (nginx)
2. **Enable caching** in Streamlit
3. **Scale horizontally** with multiple instances
4. **Use a CDN** for static assets

#### For Better Performance
1. **Optimize data generation** in the demo
2. **Use async operations** where possible
3. **Implement caching** for expensive calculations
4. **Monitor resource usage**

---

## 🔒 Security Considerations

### Production Security

1. **Use HTTPS** in production
2. **Set up authentication** if needed
3. **Limit resource usage** to prevent abuse
4. **Regular security updates**

### Environment Variables

Never commit sensitive data:

```bash
# Use environment variables for secrets
export DATABASE_PASSWORD=your_secret_password
export API_KEY=your_api_key
```

---

## 📈 Scaling the Demo

### Horizontal Scaling

For high-traffic scenarios:

1. **Load Balancer**: Use nginx or HAProxy
2. **Multiple Instances**: Run multiple Streamlit instances
3. **Database**: Use external database for persistent data
4. **Caching**: Implement Redis for session storage

### Vertical Scaling

For better performance:

1. **More CPU**: Use instances with more cores
2. **More RAM**: Increase memory allocation
3. **SSD Storage**: Use faster storage
4. **Network**: Use high-bandwidth connections

---

## 🎯 Best Practices

### Development

1. **Version Control**: Use Git for all changes
2. **Testing**: Test locally before deploying
3. **Documentation**: Keep README updated
4. **Monitoring**: Set up alerts and monitoring

### Deployment

1. **Staging**: Test in staging environment first
2. **Rollback Plan**: Have rollback procedures ready
3. **Backup**: Regular backups of configuration
4. **Updates**: Regular security and dependency updates

---

## 📞 Support

### Getting Help

1. **GitHub Issues**: Report bugs and request features
2. **Documentation**: Check this guide and README
3. **Community**: Join the discussion in GitHub Discussions
4. **Email**: Contact vinija.jain@meta.com

### Contributing

1. **Fork the repository**
2. **Create a feature branch**
3. **Make your changes**
4. **Submit a pull request**

---

## 🎉 Success!

Your MySQL Scaling Demo is now deployed and ready to impress your audience!

**Next Steps:**
1. **Test all features** to ensure everything works
2. **Customize the content** for your specific needs
3. **Share the URL** with your audience
4. **Monitor performance** and usage
5. **Gather feedback** for improvements

**Happy Scaling! 🚀**
