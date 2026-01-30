# ScrapeMaster Setup Guide

This guide walks you through setting up ScrapeMaster on your local development environment or production server.

## Table of Contents

- [Prerequisites](#prerequisites)
- [Local Development Setup](#local-development-setup)
- [Production Deployment](#production-deployment)
- [Configuration](#configuration)
- [Troubleshooting](#troubleshooting)

## Prerequisites

### Required Software

- **Docker Desktop** (Windows/Mac) or **Docker Engine** (Linux) - version 20.10+
- **Docker Compose** - version 2.0+
- **Git** - for cloning the repository
- **4GB RAM minimum** (8GB recommended)
- **10GB free disk space**

### Optional

- **Python 3.11+** - for local development without Docker
- **Node.js 18+** - for frontend development
- **PostgreSQL 14+** - if running databases locally
- **MongoDB 6.0+** - if running databases locally
- **Redis 7.0+** - if running cache locally

## Local Development Setup

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/ScrapeMaster.git
cd ScrapeMaster
```

### 2. Configure Environment Variables

```bash
# Copy the example environment file
cp .env.example .env

# Edit .env with your settings
# IMPORTANT: Change default passwords!
```

**Critical settings to change:**

```bash
# Generate a secure secret key (minimum 32 characters)
API_SECRET_KEY=your-very-secure-secret-key-change-this

# Set strong database passwords
POSTGRES_PASSWORD=your-strong-postgres-password
MONGO_PASSWORD=your-strong-mongo-password
REDIS_PASSWORD=your-strong-redis-password
```

### 3. Start the Services

```bash
# Build and start all services
docker-compose up -d

# Check service status
docker-compose ps

# View logs
docker-compose logs -f
```

### 4. Verify Installation

**Check API health:**
```bash
curl http://localhost/api/health
```

Expected response:
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "service": "ScrapeMaster API"
}
```

**Access the dashboard:**

Open your browser and navigate to `http://localhost`

### 5. Create First User (Optional)

```bash
# Access the API container
docker-compose exec api python

# In Python shell:
from api.models.user import User
from api.core.security import get_password_hash
from api.core.database import AsyncSessionLocal
import asyncio

async def create_user():
    async with AsyncSessionLocal() as session:
        user = User(
            email="admin@example.com",
            username="admin",
            hashed_password=get_password_hash("changeme"),
            is_superuser=True
        )
        session.add(user)
        await session.commit()
        print("User created!")

asyncio.run(create_user())
exit()
```

## Windows-Specific Setup

### Docker Desktop Configuration

1. **Enable WSL 2 backend**
   - Open Docker Desktop Settings
   - Go to General
   - Enable "Use the WSL 2 based engine"

2. **Resource Allocation**
   - Go to Resources → Advanced
   - Allocate at least:
     - CPUs: 2
     - Memory: 4GB
     - Swap: 1GB

3. **File Sharing**
   - Go to Resources → File Sharing
   - Add your project directory (e.g., `C:\development\ScrapeMaster`)

### Line Ending Issues

ScrapeMaster automatically handles line endings, but if you encounter issues:

```bash
# Configure Git to use LF
git config --global core.autocrlf input

# Re-clone the repository
rm -rf ScrapeMaster
git clone https://github.com/yourusername/ScrapeMaster.git
```

## Production Deployment

### 1. Server Requirements

- **Ubuntu 20.04 LTS** or **Debian 11+** recommended
- **Minimum**: 2 CPU cores, 4GB RAM, 20GB SSD
- **Recommended**: 4 CPU cores, 8GB RAM, 50GB SSD
- **Firewall**: Ports 80 and 443 open

### 2. Install Docker

```bash
# Update package index
sudo apt update

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Add user to docker group
sudo usermod -aG docker $USER

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose
```

### 3. Clone and Configure

```bash
# Clone repository
git clone https://github.com/yourusername/ScrapeMaster.git
cd ScrapeMaster

# Set up environment
cp .env.example .env
nano .env  # Edit with production settings
```

### 4. Production Deployment

```bash
# Deploy with production config
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d

# Check status
docker-compose ps
```

### 5. Set Up Nginx and SSL

```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx

# Obtain SSL certificate
sudo certbot --nginx -d your-domain.com

# Certbot will automatically configure HTTPS
```

### 6. Firewall Configuration

```bash
# Allow HTTP and HTTPS
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable
```

## Configuration

### Proxy Configuration

To use proxy rotation:

1. Add proxies to `config/proxies.txt`:
```
http://proxy1.example.com:8080
http://user:pass@proxy2.example.com:3128
```

2. Enable in `.env`:
```bash
PROXY_ENABLED=true
PROXY_ROTATION_ENABLED=true
```

### CAPTCHA Solver

To enable CAPTCHA solving:

```bash
# In .env
CAPTCHA_SOLVER_ENABLED=true
CAPTCHA_API_KEY=your-2captcha-api-key
```

### Custom Scraper Configuration

Edit `config/scrapers.yaml` to add domain-specific configurations:

```yaml
domains:
  example.com:
    engine: scrapy
    rate_limit: 2
    selectors:
      title: "h1.title::text"
      price: "span.price::text"
```

## Troubleshooting

### Services won't start

```bash
# Check logs
docker-compose logs

# Restart services
docker-compose restart

# Rebuild if code changed
docker-compose up -d --build
```

### Database connection errors

```bash
# Check if databases are healthy
docker-compose exec postgres pg_isready
docker-compose exec mongodb mongosh --eval "db.adminCommand('ping')"
docker-compose exec redis redis-cli ping

# Reset databases (CAUTION: This deletes all data)
docker-compose down -v
docker-compose up -d
```

### Port already in use

```bash
# Find process using port 80
sudo lsof -i :80

# Change port in docker-compose.yml
ports:
  - "8080:80"  # Access at http://localhost:8080
```

### Out of disk space

```bash
# Clean up Docker
docker system prune -a

# Remove old volumes
docker volume prune
```

### Scrapy/Playwright workers not starting

```bash
# Check worker logs
docker-compose logs scrapy-worker
docker-compose logs playwright-worker

# Restart workers
docker-compose restart scrapy-worker playwright-worker
```

## Health Checks

Monitor system health:

```bash
# API health
curl http://localhost/api/health

# System metrics
curl http://localhost/api/v1/monitoring/system

# Proxy pool status
curl http://localhost/api/v1/monitoring/proxies
```

## Updating

```bash
# Pull latest changes
git pull

# Rebuild and restart
docker-compose down
docker-compose up -d --build
```

## Support

For issues and questions:
- GitHub Issues: https://github.com/yourusername/ScrapeMaster/issues
- Documentation: https://github.com/yourusername/ScrapeMaster/tree/main/docs
