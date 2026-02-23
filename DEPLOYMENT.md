# Deployment Guide

## 🚀 Production Deployment Options

### Option 1: AWS EC2 Deployment

**Step 1: Launch EC2 Instance**
```bash
# Recommended: Ubuntu 22.04 LTS, t2.medium or larger
# Open ports: 80, 443, 3000, 8000
```

**Step 2: Install Dependencies**
```bash
# SSH into your instance
ssh -i your-key.pem ubuntu@your-ec2-ip

# Update system
sudo apt update && sudo apt upgrade -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker ubuntu

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Logout and login again for docker group to take effect
exit
```

**Step 3: Deploy Application**
```bash
# Clone repository
git clone <your-repo-url>
cd algorithmic-trading-platform

# Start with Docker Compose
docker-compose up -d

# Check status
docker-compose ps
docker-compose logs -f
```

**Step 4: Configure Nginx (Optional)**
```bash
# Install Nginx
sudo apt install nginx -y

# Create Nginx config
sudo nano /etc/nginx/sites-available/trading-platform
```

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:3000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }

    location /api {
        proxy_pass http://localhost:8000;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location /ws {
        proxy_pass http://localhost:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "Upgrade";
        proxy_set_header Host $host;
    }
}
```

```bash
# Enable site
sudo ln -s /etc/nginx/sites-available/trading-platform /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

**Step 5: SSL with Let's Encrypt**
```bash
sudo apt install certbot python3-certbot-nginx -y
sudo certbot --nginx -d your-domain.com
```

### Option 2: DigitalOcean Droplet

**Similar to AWS EC2:**
1. Create Droplet (Ubuntu 22.04, $12/month recommended)
2. Follow same Docker installation steps
3. Point domain to Droplet IP
4. Configure Nginx and SSL

### Option 3: Heroku Deployment

**Backend (FastAPI):**

Create `Procfile`:
```
web: uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

Create `runtime.txt`:
```
python-3.11.7
```

Deploy:
```bash
cd backend
heroku create your-app-name-backend
git init
git add .
git commit -m "Initial commit"
git push heroku main
```

**Frontend (Vue.js):**

Update `vite.config.js`:
```javascript
export default defineConfig({
  server: {
    port: process.env.PORT || 3000
  },
  preview: {
    port: process.env.PORT || 3000
  }
})
```

Create `package.json` scripts:
```json
{
  "scripts": {
    "start": "vite preview --port $PORT",
    "build": "vite build"
  }
}
```

Deploy:
```bash
cd frontend
heroku create your-app-name-frontend
heroku buildpacks:set heroku/nodejs
git init
git add .
git commit -m "Initial commit"
git push heroku main
```

### Option 4: Docker Hub + Any VPS

**Build and Push Images:**

```bash
# Login to Docker Hub
docker login

# Build and push backend
cd backend
docker build -t your-username/trading-backend:latest .
docker push your-username/trading-backend:latest

# Build and push frontend
cd ../frontend
docker build -t your-username/trading-frontend:latest .
docker push your-username/trading-frontend:latest
```

**Pull and Run on VPS:**

```bash
docker pull your-username/trading-backend:latest
docker pull your-username/trading-frontend:latest

docker run -d -p 8000:8000 your-username/trading-backend:latest
docker run -d -p 3000:3000 your-username/trading-frontend:latest
```

## 🔒 Production Configuration

### Environment Variables

Create `.env` file:

```bash
# Backend
PYTHON_ENV=production
ALLOWED_ORIGINS=https://your-domain.com
API_RATE_LIMIT=100

# Frontend
VITE_API_URL=https://api.your-domain.com
NODE_ENV=production
```

### Update docker-compose.yml for Production

```yaml
version: '3.8'

services:
  backend:
    build: ./backend
    container_name: trading-backend
    restart: always
    ports:
      - "8000:8000"
    environment:
      - PYTHON_ENV=production
    env_file:
      - .env

  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile.prod
    container_name: trading-frontend
    restart: always
    ports:
      - "80:80"
    depends_on:
      - backend
    env_file:
      - .env

  nginx:
    image: nginx:alpine
    container_name: trading-nginx
    restart: always
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./ssl:/etc/nginx/ssl
    depends_on:
      - frontend
      - backend
```

### Production Dockerfile for Frontend

Create `frontend/Dockerfile.prod`:

```dockerfile
# Build stage
FROM node:20-alpine as build
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

# Production stage
FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

## 📊 Monitoring & Logging

### Application Logs

```bash
# View logs
docker-compose logs -f

# View specific service
docker-compose logs -f backend
docker-compose logs -f frontend

# Save logs to file
docker-compose logs > app.log
```

### System Monitoring

```bash
# Install monitoring tools
sudo apt install htop

# Monitor Docker containers
docker stats

# Monitor disk space
df -h
```

### Add Health Checks

Backend already has `/api/health` endpoint.

Frontend health check can be added to `nginx.conf`:

```nginx
location /health {
    access_log off;
    return 200 "healthy\n";
    add_header Content-Type text/plain;
}
```

## 🔐 Security Best Practices

1. **Use Environment Variables for Secrets**
   - Never commit API keys or passwords
   - Use `.env` files (add to `.gitignore`)

2. **Enable HTTPS**
   - Always use SSL in production
   - Use Let's Encrypt for free certificates

3. **Firewall Configuration**
   ```bash
   sudo ufw allow 22    # SSH
   sudo ufw allow 80    # HTTP
   sudo ufw allow 443   # HTTPS
   sudo ufw enable
   ```

4. **Regular Updates**
   ```bash
   sudo apt update && sudo apt upgrade -y
   docker-compose pull
   docker-compose up -d
   ```

5. **Rate Limiting**
   - Configure in FastAPI or Nginx
   - Prevent API abuse

6. **CORS Configuration**
   - Update backend to allow only your domain
   - Remove wildcard in production

## 📈 Performance Optimization

### Backend Optimization

1. **Use Gunicorn with multiple workers**

Update `Dockerfile`:
```dockerfile
CMD ["gunicorn", "app.main:app", "-w", "4", "-k", "uvicorn.workers.UvicornWorker", "--bind", "0.0.0.0:8000"]
```

2. **Add Redis for caching**

```yaml
redis:
  image: redis:alpine
  container_name: trading-redis
  ports:
    - "6379:6379"
```

### Frontend Optimization

1. **Enable gzip compression in Nginx**
2. **Use CDN for static assets**
3. **Implement lazy loading**
4. **Optimize bundle size**

## 🔄 CI/CD Pipeline

### GitHub Actions Example

Create `.github/workflows/deploy.yml`:

```yaml
name: Deploy

on:
  push:
    branches: [ main ]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      
      - name: Deploy to server
        uses: appleboy/ssh-action@master
        with:
          host: ${{ secrets.SERVER_HOST }}
          username: ${{ secrets.SERVER_USER }}
          key: ${{ secrets.SSH_PRIVATE_KEY }}
          script: |
            cd /path/to/app
            git pull
            docker-compose down
            docker-compose up -d --build
```

## 🆘 Backup & Recovery

### Backup Strategy

```bash
# Create backup script
cat > backup.sh << 'EOF'
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="/backups"

# Backup application files
tar -czf $BACKUP_DIR/app_$DATE.tar.gz /path/to/app

# Backup Docker volumes
docker run --rm -v trading_data:/data -v $BACKUP_DIR:/backup alpine tar -czf /backup/data_$DATE.tar.gz /data

# Keep only last 7 days of backups
find $BACKUP_DIR -name "*.tar.gz" -mtime +7 -delete
EOF

chmod +x backup.sh
```

### Automated Backups

```bash
# Add to crontab
crontab -e

# Daily backup at 2 AM
0 2 * * * /path/to/backup.sh
```

## 📞 Support Contacts

- AWS Support: https://aws.amazon.com/support/
- DigitalOcean: https://www.digitalocean.com/support/
- Docker Hub: https://hub.docker.com/support/
- Let's Encrypt: https://letsencrypt.org/docs/

---

**Important:** Test your deployment thoroughly before going live!
