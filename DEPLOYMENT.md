# Environment Setup Guide

## Prerequisites

- Node.js 18+
- Python 3.11+
- Docker & Docker Compose
- PostgreSQL 15+ (optional if using Docker)
- Git

## Local Development Setup

### 1. Backend Setup

```bash
cd backend

# Install dependencies
npm install

# Create .env file
cp .env.example .env

# Edit .env with your values
nano .env

# Build TypeScript
npm run build

# Run database migrations
node scripts/migrate.js

# Start in development mode
npm run dev
```

**Environment Variables:**
```
NODE_ENV=development
PORT=5000
DB_HOST=localhost
DB_PORT=5432
DB_NAME=dashboard_db
DB_USER=postgres
DB_PASSWORD=postgres_password
REDIS_HOST=localhost
REDIS_PORT=6379
JWT_SECRET=your_super_secret_jwt_key
AI_SERVICE_URL=http://localhost:8000
CORS_ORIGIN=http://localhost:3000
```

### 2. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Create .env file
cp .env.example .env

# Start development server
npm start
```

**Environment Variables:**
```
REACT_APP_API_URL=http://localhost:5000/api
REACT_APP_WS_URL=ws://localhost:5000
```

### 3. AI Service Setup

```bash
cd ai-service

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run service
python main.py
```

## Docker Setup

### Complete Stack with Docker Compose

```bash
# From project root
docker-compose -f docker/docker-compose.yml up -d

# Check services
docker-compose ps

# View logs
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f ai-service

# Stop services
docker-compose down

# Clean up (remove volumes)
docker-compose down -v
```

### Build Individual Images

```bash
# Backend
docker build -f docker/Dockerfile.backend -t collab-dashboard-backend:latest .

# Frontend
docker build -f docker/Dockerfile.frontend -t collab-dashboard-frontend:latest .

# AI Service
docker build -f docker/Dockerfile.ai -t collab-dashboard-ai:latest .

# Run containers
docker run -p 5000:5000 collab-dashboard-backend:latest
docker run -p 3000:80 collab-dashboard-frontend:latest
docker run -p 8000:8000 collab-dashboard-ai:latest
```

## Kubernetes Deployment

### Prerequisites

- kubectl installed
- Access to Kubernetes cluster
- Container registry (ECR, Docker Hub, etc.)

### Step 1: Build and Push Images

```bash
# Login to registry
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com

# Build images
docker build -f docker/Dockerfile.backend -t <registry>/collab-dashboard-backend:latest .
docker build -f docker/Dockerfile.frontend -t <registry>/collab-dashboard-frontend:latest .
docker build -f docker/Dockerfile.ai -t <registry>/collab-dashboard-ai:latest .

# Push to registry
docker push <registry>/collab-dashboard-backend:latest
docker push <registry>/collab-dashboard-frontend:latest
docker push <registry>/collab-dashboard-ai:latest
```

### Step 2: Update Manifests

Edit `k8s/*.yaml` files and replace:
```
your-registry/collab-dashboard-*:latest
```

with your actual registry path.

### Step 3: Deploy

```bash
# Create namespace and config
kubectl apply -f k8s/namespace-and-config.yaml

# Deploy databases
kubectl apply -f k8s/postgres.yaml
kubectl apply -f k8s/redis.yaml

# Deploy services
kubectl apply -f k8s/backend.yaml
kubectl apply -f k8s/ai-service.yaml
kubectl apply -f k8s/frontend.yaml

# Check status
kubectl get pods -n collab-dashboard
kubectl get svc -n collab-dashboard

# View logs
kubectl logs -n collab-dashboard -l app=backend -f
```

## AWS Deployment with Terraform

### Prerequisites

- AWS account
- AWS CLI configured
- Terraform installed

### Step 1: Initialize Terraform

```bash
cd infrastructure

# Initialize
terraform init

# Create tfvars file
cp terraform.tfvars.example terraform.tfvars

# Edit variables
nano terraform.tfvars
```

### Step 2: Plan and Apply

```bash
# Review changes
terraform plan

# Apply configuration
terraform apply

# Get outputs
terraform output
```

### Step 3: Configure ECR

```bash
# Create ECR repositories
aws ecr create-repository --repository-name collab-dashboard-backend --region us-east-1
aws ecr create-repository --repository-name collab-dashboard-frontend --region us-east-1
aws ecr create-repository --repository-name collab-dashboard-ai --region us-east-1

# Build and push images
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com

docker build -f docker/Dockerfile.backend -t <account-id>.dkr.ecr.us-east-1.amazonaws.com/collab-dashboard-backend:latest .
docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/collab-dashboard-backend:latest
```

## Production Configuration

### Environment Variables (Production)

**Backend:**
```
NODE_ENV=production
PORT=5000
DB_HOST=<rds-endpoint>
DB_PORT=5432
DB_NAME=dashboard_db
DB_USER=postgres
DB_PASSWORD=<secure-password>
REDIS_HOST=<elasticache-endpoint>
REDIS_PORT=6379
JWT_SECRET=<very-secure-random-string>
JWT_EXPIRY=7d
AI_SERVICE_URL=http://ai-service:8000
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=<aws-key>
AWS_SECRET_ACCESS_KEY=<aws-secret>
S3_BUCKET=collab-dashboard-uploads
CORS_ORIGIN=https://yourdomain.com
LOG_LEVEL=info
```

**Frontend:**
```
REACT_APP_API_URL=https://yourdomain.com/api
REACT_APP_WS_URL=wss://yourdomain.com
```

### SSL/TLS Certificate

For production, set up HTTPS:

```bash
# Option 1: AWS Certificate Manager
# Use ACM to provision certificates

# Option 2: Let's Encrypt (K8s)
# Install cert-manager
kubectl apply -f https://github.com/cert-manager/cert-manager/releases/download/v1.13.0/cert-manager.yaml

# Create ClusterIssuer
kubectl apply -f - <<EOF
apiVersion: cert-manager.io/v1
kind: ClusterIssuer
metadata:
  name: letsencrypt-prod
spec:
  acme:
    server: https://acme-v02.api.letsencrypt.org/directory
    email: admin@yourdomain.com
    privateKeySecretRef:
      name: letsencrypt-prod
    solvers:
    - http01:
        ingress:
          class: nginx
EOF
```

## Database Backup & Recovery

### PostgreSQL Backup

```bash
# Backup database
docker-compose exec postgres pg_dump -U postgres dashboard_db > backup.sql

# Restore from backup
docker-compose exec postgres psql -U postgres dashboard_db < backup.sql
```

### AWS RDS Backup

```bash
# Create snapshot
aws rds create-db-cluster-snapshot \
  --db-cluster-identifier collab-dashboard-db-cluster \
  --db-cluster-snapshot-identifier backup-$(date +%Y-%m-%d)

# List snapshots
aws rds describe-db-cluster-snapshots
```

## Health Checks

```bash
# Check all services
docker-compose ps

# Check backend
curl http://localhost:5000/health

# Check AI service
curl http://localhost:8000/health

# Check database
docker-compose exec postgres pg_isready -U postgres

# Check Redis
docker-compose exec redis redis-cli ping
```

## Scaling

### Horizontal Scaling

**Kubernetes auto-scaling is configured in manifests:**
- Backend: min 2, max 10 replicas
- AI Service: min 2, max 5 replicas
- Frontend: min 2 replicas

Monitor with:
```bash
kubectl top nodes
kubectl top pods -n collab-dashboard
```

### Vertical Scaling

Adjust resources in K8s manifests:
```yaml
resources:
  requests:
    memory: "512Mi"
    cpu: "500m"
  limits:
    memory: "1Gi"
    cpu: "1000m"
```

## Cleanup

### Docker Cleanup

```bash
# Stop all containers
docker-compose down

# Remove volumes
docker-compose down -v

# Remove unused images
docker image prune -a
```

### Terraform Cleanup

```bash
cd infrastructure

# Destroy all AWS resources
terraform destroy

# Confirm destruction
# Type: yes
```

## Common Issues & Solutions

### Port Already in Use

```bash
# Find process using port
lsof -i :5000

# Kill process
kill -9 <PID>

# Or use different port
PORT=5001 npm run dev
```

### Database Connection Refused

```bash
# Check PostgreSQL is running
docker-compose logs postgres

# Verify credentials in .env
cat backend/.env

# Restart services
docker-compose restart postgres
```

### Module Not Found (npm)

```bash
# Clear node_modules and reinstall
rm -rf node_modules package-lock.json
npm install
```

### Python Virtual Environment Issues

```bash
# Remove old venv
rm -rf venv

# Create fresh venv
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Monitoring & Logs

### Local Development

```bash
# View all logs
docker-compose logs -f

# View specific service
docker-compose logs -f backend

# Follow specific service
docker-compose logs --tail=100 -f frontend
```

### Production (Kubernetes)

```bash
# View pod logs
kubectl logs -n collab-dashboard <pod-name>

# Stream logs
kubectl logs -n collab-dashboard -l app=backend -f

# View events
kubectl get events -n collab-dashboard
```

### CloudWatch (AWS)

```bash
# Install CloudWatch Logs Insights
aws logs start-query \
  --log-group-name /ecs/collab-dashboard-backend \
  --start-time $(date -d '1 hour ago' +%s) \
  --end-time $(date +%s) \
  --query-string 'fields @timestamp, @message | stats count() by @message'
```

---

For more information, see [README.md](README.md)
