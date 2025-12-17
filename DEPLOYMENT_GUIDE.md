# 🚀 Complete Deployment Guide

## Table of Contents
1. [Quick Start (5 Minutes)](#quick-start)
2. [Local Development Setup](#local-development)
3. [Docker Deployment](#docker-deployment)
4. [Production Deployment](#production-deployment)
5. [Troubleshooting](#troubleshooting)

---

## Quick Start (5 Minutes)

### Prerequisites
- Docker & Docker Compose installed
- 8GB RAM minimum
- 10GB free disk space

### One-Command Setup

```bash
# Clone and start
git clone https://github.com/yourusername/insurance-claim-system.git
cd insurance-claim-system
chmod +x setup.sh
./setup.sh
docker-compose up -d

# Seed database
docker exec -it insurance_backend python seed_data.py

# Open browser
open http://localhost:3000
```

**Login with:**
- Email: `demo@example.com`
- Password: `demo123`

---

## Local Development Setup

### Option 1: Full Local (No Docker)

#### 1. Install Dependencies

**System Requirements:**
```bash
# macOS
brew install python@3.10 node tesseract mongodb-community

# Ubuntu/Debian
sudo apt-get update
sudo apt-get install python3.10 python3-pip nodejs npm tesseract-ocr mongodb

# Windows (use Chocolatey)
choco install python nodejs mongodb tesseract
```

#### 2. Setup Backend

```bash
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install Python packages
pip install --upgrade pip
pip install -r requirements.txt

# Set environment variables
cp .env.example .env
# Edit .env with your configuration

# Start MongoDB (separate terminal)
mongod --dbpath=/usr/local/var/mongodb

# Run backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

#### 3. Setup Frontend

```bash
cd frontend

# Install dependencies
npm install

# Configure environment
echo "REACT_APP_API_URL=http://localhost:8000" > .env

# Install Tailwind CSS
npm install -D tailwindcss postcss autoprefixer
npx tailwindcss init -p

# Start development server
npm start
```

#### 4. Seed Database

```bash
cd backend
python seed_data.py
```

#### 5. Verify Installation

```bash
# Check backend
curl http://localhost:8000/

# Check frontend
open http://localhost:3000
```

---

## Docker Deployment

### Standard Docker Compose

#### docker-compose.yml

```yaml
version: '3.8'

services:
  mongodb:
    image: mongo:6.0
    container_name: insurance_mongodb
    restart: always
    ports:
      - "27017:27017"
    environment:
      MONGO_INITDB_ROOT_USERNAME: admin
      MONGO_INITDB_ROOT_PASSWORD: ${MONGO_PASSWORD:-admin123}
    volumes:
      - mongodb_data:/data/db
    networks:
      - insurance_network

  backend:
    build: ./backend
    container_name: insurance_backend
    restart: always
    ports:
      - "8000:8000"
    environment:
      - MONGODB_URL=mongodb://admin:${MONGO_PASSWORD:-admin123}@mongodb:27017
      - SECRET_KEY=${SECRET_KEY}
    volumes:
      - ./backend:/app
      - ./uploads:/app/uploads
    depends_on:
      - mongodb
    networks:
      - insurance_network

  frontend:
    build: ./frontend
    container_name: insurance_frontend
    restart: always
    ports:
      - "3000:3000"
    environment:
      - REACT_APP_API_URL=http://localhost:8000
    depends_on:
      - backend
    networks:
      - insurance_network

networks:
  insurance_network:
    driver: bridge

volumes:
  mongodb_data:
```

#### Commands

```bash
# Build and start
docker-compose build
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down

# Reset everything
docker-compose down -v
docker-compose up --build -d
```

### Docker with GPU Support (for ML)

```yaml
# Add to docker-compose.yml
ml_processor:
  build: ./ml_models
  container_name: insurance_ml
  restart: always
  deploy:
    resources:
      reservations:
        devices:
          - driver: nvidia
            count: 1
            capabilities: [gpu]
  volumes:
    - ./ml_models:/models
  networks:
    - insurance_network
```

---

## Production Deployment

### AWS Deployment

#### 1. Using AWS Elastic Beanstalk

```bash
# Install EB CLI
pip install awsebcli

# Initialize
eb init -p docker insurance-claim-system

# Create environment
eb create production \
  --instance-type t3.medium \
  --envvars SECRET_KEY=$SECRET_KEY,MONGODB_URL=$MONGODB_URL

# Deploy updates
eb deploy

# View logs
eb logs
```

#### 2. Using AWS ECS (Fargate)

**Create Task Definition:**

```json
{
  "family": "insurance-backend",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "512",
  "memory": "1024",
  "containerDefinitions": [
    {
      "name": "backend",
      "image": "your-ecr-repo/insurance-backend:latest",
      "portMappings": [
        {
          "containerPort": 8000,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {
          "name": "MONGODB_URL",
          "value": "mongodb://..."
        }
      ]
    }
  ]
}
```

**Deploy:**

```bash
# Build and push to ECR
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin YOUR_ECR_URL

docker build -t insurance-backend ./backend
docker tag insurance-backend:latest YOUR_ECR_URL/insurance-backend:latest
docker push YOUR_ECR_URL/insurance-backend:latest

# Create ECS service
aws ecs create-service \
  --cluster insurance-cluster \
  --service-name insurance-backend \
  --task-definition insurance-backend \
  --desired-count 2 \
  --launch-type FARGATE
```

### Google Cloud Platform

#### Using Cloud Run

```bash
# Install gcloud CLI
curl https://sdk.cloud.google.com | bash

# Initialize
gcloud init

# Deploy backend
cd backend
gcloud builds submit --tag gcr.io/PROJECT_ID/insurance-backend
gcloud run deploy insurance-backend \
  --image gcr.io/PROJECT_ID/insurance-backend \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars MONGODB_URL=$MONGODB_URL

# Deploy frontend
cd frontend
gcloud builds submit --tag gcr.io/PROJECT_ID/insurance-frontend
gcloud run deploy insurance-frontend \
  --image gcr.io/PROJECT_ID/insurance-frontend \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated
```

### Kubernetes Deployment

#### deployment.yaml

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: insurance-backend
spec:
  replicas: 3
  selector:
    matchLabels:
      app: insurance-backend
  template:
    metadata:
      labels:
        app: insurance-backend
    spec:
      containers:
      - name: backend
        image: your-registry/insurance-backend:latest
        ports:
        - containerPort: 8000
        env:
        - name: MONGODB_URL
          valueFrom:
            secretKeyRef:
              name: insurance-secrets
              key: mongodb-url
        - name: SECRET_KEY
          valueFrom:
            secretKeyRef:
              name: insurance-secrets
              key: secret-key
        resources:
          requests:
            memory: "512Mi"
            cpu: "500m"
          limits:
            memory: "1Gi"
            cpu: "1000m"
        livenessProbe:
          httpGet:
            path: /
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /
            port: 8000
          initialDelaySeconds: 10
          periodSeconds: 5
---
apiVersion: v1
kind: Service
metadata:
  name: insurance-backend-service
spec:
  selector:
    app: insurance-backend
  ports:
  - protocol: TCP
    port: 80
    targetPort: 8000
  type: LoadBalancer
```

**Deploy:**

```bash
# Create secrets
kubectl create secret generic insurance-secrets \
  --from-literal=mongodb-url=$MONGODB_URL \
  --from-literal=secret-key=$SECRET_KEY

# Deploy
kubectl apply -f deployment.yaml
kubectl apply -f service.yaml

# Check status
kubectl get pods
kubectl get services

# View logs
kubectl logs -f deployment/insurance-backend
```

### Production Checklist

- [ ] **Security**
  - [ ] Change all default passwords
  - [ ] Generate new SECRET_KEY
  - [ ] Enable HTTPS/SSL certificates
  - [ ] Configure firewall rules
  - [ ] Set up WAF (Web Application Firewall)
  - [ ] Enable rate limiting
  - [ ] Implement API authentication

- [ ] **Database**
  - [ ] Set up MongoDB Atlas or managed service
  - [ ] Configure database backups (daily)
  - [ ] Enable replication
  - [ ] Set up monitoring
  - [ ] Create database indexes

- [ ] **Application**
  - [ ] Set production environment variables
  - [ ] Disable debug mode
  - [ ] Configure CORS for production domains
  - [ ] Set up CDN for static assets
  - [ ] Enable gzip compression
  - [ ] Configure logging aggregation

- [ ] **Monitoring**
  - [ ] Set up application monitoring (DataDog/New Relic)
  - [ ] Configure alerts
  - [ ] Set up uptime monitoring
  - [ ] Enable error tracking (Sentry)
  - [ ] Set up log aggregation (ELK/CloudWatch)

- [ ] **CI/CD**
  - [ ] Set up GitHub Actions / GitLab CI
  - [ ] Configure automated tests
  - [ ] Set up staging environment
  - [ ] Configure automated deployments
  - [ ] Set up rollback procedures

- [ ] **Performance**
  - [ ] Enable caching (Redis)
  - [ ] Set up auto-scaling
  - [ ] Configure load balancing
  - [ ] Optimize database queries
  - [ ] Compress images

---

## Troubleshooting

### Common Issues

#### 1. Docker Container Won't Start

```bash
# Check logs
docker-compose logs backend

# Common fixes
docker-compose down -v  # Remove volumes
docker-compose up --build  # Rebuild images

# Check ports
sudo lsof -i :8000  # Check if port is in use
```

#### 2. MongoDB Connection Failed

```bash
# Check MongoDB is running
docker ps | grep mongo

# Test connection
docker exec -it insurance_mongodb mongosh -u admin -p admin123

# Restart MongoDB
docker-compose restart mongodb
```

#### 3. Frontend Can't Connect to Backend

```bash
# Check CORS configuration in backend
# Check .env file has correct API_URL

# Test backend directly
curl http://localhost:8000/

# Check network in browser console
```

#### 4. OCR Not Working

```bash
# Check Tesseract installation
tesseract --version

# Install additional language data
# Ubuntu: sudo apt-get install tesseract-ocr-eng
# macOS: brew install tesseract-lang
```

#### 5. Out of Memory

```bash
# Increase Docker memory limit
# Docker Desktop → Preferences → Resources → Memory

# Or use docker-compose resource limits
services:
  backend:
    deploy:
      resources:
        limits:
          memory: 2G
```

### Performance Issues

#### Slow API Responses

```bash
# Check database indexes
# Check slow query logs
# Enable caching
# Add Redis for session management
```

#### High CPU Usage

```bash
# Profile the application
# Check for infinite loops
# Optimize ML model inference
# Use batch processing
```

### Debug Mode

```bash
# Enable verbose logging
LOG_LEVEL=DEBUG docker-compose up

# Check individual service logs
docker logs -f insurance_backend
docker logs -f insurance_frontend
docker logs -f insurance_mongodb
```

---

## Health Checks

### Backend Health Check

```bash
curl http://localhost:8000/
# Expected: {"message": "Insurance Claim Automation API", ...}
```

### Database Health Check

```bash
docker exec insurance_mongodb mongosh -u admin -p admin123 --eval "db.adminCommand('ping')"
# Expected: { ok: 1 }
```

### End-to-End Test

```bash
# Register user
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"test123","full_name":"Test User","phone":"1234567890"}'

# Login
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"test123"}'
```

---

## Maintenance

### Backup Database

```bash
# Manual backup
docker exec insurance_mongodb mongodump \
  --uri="mongodb://admin:admin123@localhost:27017" \
  --out=/backup

# Automated daily backup (cron)
0 2 * * * docker exec insurance_mongodb mongodump --uri="..." --out=/backup/$(date +\%Y-\%m-\%d)
```

### Update Application

```bash
# Pull latest code
git pull origin main

# Rebuild and restart
docker-compose down
docker-compose build --no-cache
docker-compose up -d

# Or rolling update (zero downtime)
docker-compose up -d --no-deps --build backend
```

### Monitor Resources

```bash
# Docker stats
docker stats

# Disk usage
df -h
docker system df

# Clean up
docker system prune -a
```

---

## Support

For issues or questions:
- 📧 Email: support@insuranceai.com
- 📚 Documentation: https://docs.insuranceai.com
- 🐛 Issues: https://github.com/yourusername/insurance-claim-system/issues
- 💬 Discord: https://discord.gg/insuranceai

---

**Made with ❤️ for SIH 2024**