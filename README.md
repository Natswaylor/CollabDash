# Collaborative Data Dashboard & Insights Platform

A real-time, cloud-based analytics dashboard where teams collaborate to upload, visualize, and discuss business or operational data, powered by AI-driven insight detection.

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Architecture](#architecture)
- [Tech Stack](#tech-stack)
- [Quick Start](#quick-start)
- [Project Structure](#project-structure)
- [Development](#development)
- [Deployment](#deployment)
- [API Documentation](#api-documentation)
- [Contributing](#contributing)

## 🎯 Overview

CollabDash is designed for small to medium businesses and internal teams that collect data (sales, operations, marketing) but lack a centralized, collaborative way to analyze it and surface insights or anomalies.

### Key Problem Solved
- **Fragmented Data**: Teams use different tools and spreadsheets
- **Lack of Collaboration**: No shared space for discussion and annotation
- **No Automated Insights**: Manual analysis without AI-powered anomaly detection
- **No Versioning**: Can't track dashboard changes over time

### Real-World Use Cases
- **Sales Teams**: Track revenue trends, identify anomalies, discuss deals in real-time
- **Operations**: Monitor KPIs, detect bottlenecks, collaborate on improvements
- **Marketing**: Analyze campaign performance, share insights with stakeholders
- **Finance**: Dashboard for budget tracking and financial metrics

## ✨ Features

### Core Features
- ✅ **User Authentication**: JWT-based secure login/signup
- ✅ **Dashboard Management**: Create, edit, delete dashboards
- ✅ **Data Upload**: Support for CSV and JSON files
- ✅ **Real-time Collaboration**: Live comments, annotations, and cursor tracking via WebSockets
- ✅ **Data Visualization**: Interactive charts with Recharts
- ✅ **Team Management**: Share dashboards with role-based access control

### Advanced Features
- 🤖 **AI Insights Engine**:
  - Anomaly Detection (Isolation Forest)
  - Trend Analysis
  - Data Clustering
  - Statistical Outlier Detection
  
- 📸 **Dashboard Versioning**: Save and restore snapshots
- 💬 **Real-time Discussion**: Comments, annotations, typing indicators
- 🔔 **Activity Tracking**: See who's viewing/editing
- 🚀 **Scalable Infrastructure**: Kubernetes-ready, auto-scaling

### Security Features
- JWT Authentication
- Role-Based Access Control (RBAC)
- HTTPS/TLS Support
- Input Validation & Sanitization
- Secrets Management

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Frontend (React)                       │
│           TypeScript, Recharts, Socket.IO Client        │
└────────────────────┬────────────────────────────────────┘
                     │
         ┌───────────┴────────────┐
         │                        │
    ┌────▼─────┐          ┌──────▼───────┐
    │   HTTP   │          │  WebSocket   │
    │   REST   │          │  (Socket.IO) │
    └────┬─────┘          └──────┬───────┘
         │                       │
    ┌────▼───────────────────────▼──────┐
    │    Backend API (Express.js)        │
    │     Node.js, TypeScript            │
    │     Socket.IO Server               │
    └────┬───────┬─────────┬────────┬───┘
         │       │         │        │
    ┌────▼──┐ ┌──▼──┐ ┌───▼──┐ ┌──▼────┐
    │  PostgreSQL  │ │ Redis │ │S3     │
    │  (RDS)       │ │Cache  │ │Bucket │
    └────────┘ └─────┘ └──────┘ └───────┘
         │
    ┌────▼──────────────────────────┐
    │  AI Microservice (FastAPI)     │
    │  Python, scikit-learn, PyTorch │
    │  - Anomaly Detection           │
    │  - Trend Analysis              │
    │  - Clustering                  │
    └───────────────────────────────┘
```

## 💻 Tech Stack

### Frontend
- React 18 + TypeScript
- React Router for navigation
- Zustand for state management
- Recharts for data visualization
- Socket.IO Client for real-time updates
- Tailwind CSS for styling
- React Hot Toast for notifications

### Backend
- Node.js + Express.js
- TypeScript
- Socket.IO for WebSocket communication
- PostgreSQL for data storage
- Redis for caching & sessions
- JWT for authentication
- Multer for file uploads

### AI/ML Service
- FastAPI (Python)
- scikit-learn for ML algorithms
- pandas & numpy for data processing
- scipy for statistical analysis
- Pydantic for data validation

### Infrastructure
- Docker & Docker Compose
- Kubernetes (k8s) with auto-scaling
- Terraform for Infrastructure as Code
- AWS Services:
  - RDS Aurora PostgreSQL
  - ElastiCache Redis
  - ECS Fargate
  - Application Load Balancer
  - S3 for file storage
- GitHub Actions for CI/CD

## 🚀 Quick Start

### Prerequisites
- Node.js 18+
- Python 3.11+
- Docker & Docker Compose
- PostgreSQL (optional if using Docker)

### Local Development

#### 1. Clone and Setup
```bash
cd collaborative-dashboard
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
```

#### 2. Start Services with Docker Compose
```bash
# From project root
docker-compose -f docker/docker-compose.yml up -d
```

#### 3. Run Database Migrations
```bash
cd backend
npm install
node scripts/migrate.js
```

#### 4. Start Backend (Alternative: without Docker)
```bash
cd backend
npm install
npm run dev
# Runs on http://localhost:5000
```

#### 5. Start AI Service (Alternative: without Docker)
```bash
cd ai-service
pip install -r requirements.txt
python main.py
# Runs on http://localhost:8000
```

#### 6. Start Frontend (Alternative: without Docker)
```bash
cd frontend
npm install
REACT_APP_API_URL=http://localhost:5000/api REACT_APP_WS_URL=ws://localhost:5000 npm start
# Runs on http://localhost:3000
```

#### 7. Access the Application
- Frontend: http://localhost:3000
- Backend API: http://localhost:5000
- AI Service: http://localhost:8000

### Default Test Account
- Email: test@example.com
- Password: test123

(Create via signup page)

## 📁 Project Structure

```
collaborative-dashboard/
├── frontend/                 # React TypeScript application
│   ├── src/
│   │   ├── pages/           # Page components
│   │   ├── components/      # Reusable components
│   │   ├── api/            # API client functions
│   │   ├── store/          # Zustand stores
│   │   └── index.tsx       # Entry point
│   ├── public/             # Static assets
│   └── package.json
│
├── backend/                 # Express.js API server
│   ├── src/
│   │   ├── routes/         # API endpoints
│   │   ├── middleware/     # Auth, error handling
│   │   ├── handlers/       # WebSocket handlers
│   │   ├── index.ts        # Server entry point
│   ├── scripts/
│   │   └── migrate.js      # Database migrations
│   └── package.json
│
├── ai-service/            # FastAPI microservice
│   ├── main.py            # FastAPI app
│   └── requirements.txt    # Python dependencies
│
├── docker/               # Docker configurations
│   ├── Dockerfile.backend
│   ├── Dockerfile.frontend
│   ├── Dockerfile.ai
│   ├── docker-compose.yml
│   └── nginx.conf
│
├── k8s/                  # Kubernetes manifests
│   ├── namespace-and-config.yaml
│   ├── postgres.yaml
│   ├── redis.yaml
│   ├── backend.yaml
│   ├── ai-service.yaml
│   └── frontend.yaml
│
├── infrastructure/       # Terraform IaC
│   ├── main.tf
│   ├── variables.tf
│   ├── vpc.tf
│   ├── security_groups.tf
│   ├── rds.tf
│   ├── ecs.tf
│   └── outputs.tf
│
├── .github/workflows/   # CI/CD pipelines
│   ├── ci-cd.yml
│   └── deploy-k8s.yml
│
└── README.md
```

## 🔧 Development

### Backend Development

#### Running Tests
```bash
cd backend
npm test
```

#### Linting
```bash
cd backend
npm run lint
```

#### Building
```bash
cd backend
npm run build
```

### Frontend Development

#### Running Tests
```bash
cd frontend
npm test
```

#### Building
```bash
cd frontend
npm run build
```

### AI Service Development

#### Testing
```bash
cd ai-service
python -m pytest
```

#### Local Run
```bash
cd ai-service
uvicorn main:app --reload --port 8000
```

## 🚀 Deployment

### Docker Compose (Development)
```bash
docker-compose -f docker/docker-compose.yml up
```

### Kubernetes (Production)

#### 1. Build and Push Images
```bash
# Build images (assumes AWS ECR or similar)
docker build -f docker/Dockerfile.backend -t your-registry/collab-dashboard-backend:v1.0 .
docker build -f docker/Dockerfile.frontend -t your-registry/collab-dashboard-frontend:v1.0 .
docker build -f docker/Dockerfile.ai -t your-registry/collab-dashboard-ai:v1.0 .

# Push to registry
docker push your-registry/collab-dashboard-backend:v1.0
docker push your-registry/collab-dashboard-frontend:v1.0
docker push your-registry/collab-dashboard-ai:v1.0
```

#### 2. Update K8s Manifests
Update image references in `k8s/backend.yaml`, `k8s/frontend.yaml`, `k8s/ai-service.yaml`

#### 3. Deploy
```bash
kubectl apply -f k8s/namespace-and-config.yaml
kubectl apply -f k8s/postgres.yaml
kubectl apply -f k8s/redis.yaml
kubectl apply -f k8s/backend.yaml
kubectl apply -f k8s/ai-service.yaml
kubectl apply -f k8s/frontend.yaml
```

#### 4. Check Deployment
```bash
kubectl get pods -n collab-dashboard
kubectl get svc -n collab-dashboard
kubectl logs -n collab-dashboard -l app=backend
```

### AWS with Terraform

#### 1. Configure Terraform
```bash
cd infrastructure
cp terraform.tfvars.example terraform.tfvars
# Edit terraform.tfvars with your values
```

#### 2. Initialize and Plan
```bash
terraform init
terraform plan
```

#### 3. Apply
```bash
terraform apply
```

This will create:
- VPC with public/private subnets
- RDS Aurora PostgreSQL
- ElastiCache Redis
- ECS cluster
- Application Load Balancer
- S3 buckets

## 📚 API Documentation

### Authentication

#### Sign Up
```http
POST /api/auth/signup
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "securePassword123",
  "name": "John Doe"
}
```

Response:
```json
{
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "user": {
    "id": "uuid",
    "email": "user@example.com",
    "name": "John Doe"
  }
}
```

#### Login
```http
POST /api/auth/login
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "securePassword123"
}
```

### Dashboards

#### List Dashboards
```http
GET /api/dashboards
Authorization: Bearer {token}
```

#### Create Dashboard
```http
POST /api/dashboards
Authorization: Bearer {token}
Content-Type: application/json

{
  "name": "Sales Dashboard",
  "description": "Monthly sales metrics"
}
```

#### Get Dashboard
```http
GET /api/dashboards/:id
Authorization: Bearer {token}
```

#### Update Dashboard
```http
PUT /api/dashboards/:id
Authorization: Bearer {token}
Content-Type: application/json

{
  "name": "Updated Name",
  "config": { ... }
}
```

#### Delete Dashboard
```http
DELETE /api/dashboards/:id
Authorization: Bearer {token}
```

### Data Management

#### Upload Data
```http
POST /api/data/upload
Authorization: Bearer {token}
Content-Type: multipart/form-data

{
  "file": <CSV or JSON file>,
  "dashboardId": "dashboard-uuid",
  "datasetName": "Q3 Sales Data"
}
```

#### Get Datasets
```http
GET /api/data/datasets/:dashboardId
Authorization: Bearer {token}
```

#### Get Dataset Records
```http
GET /api/data/records/:datasetId
Authorization: Bearer {token}
```

### Insights

#### Analyze Dataset
```http
POST /api/insights/analyze/:datasetId
Authorization: Bearer {token}
Content-Type: application/json

{
  "analysisType": "anomaly_detection"
}
```

#### Get Insights
```http
GET /api/insights/:datasetId
Authorization: Bearer {token}
```

### WebSocket Events

#### Join Dashboard
```javascript
socket.emit('join_dashboard', {
  dashboardId: 'dashboard-uuid',
  userId: 'user-uuid',
  userName: 'John Doe'
});
```

#### Add Comment
```javascript
socket.emit('add_comment', {
  dashboardId: 'dashboard-uuid',
  userId: 'user-uuid',
  text: 'This looks suspicious',
  x: 100,
  y: 200
});
```

#### Listen for Updates
```javascript
socket.on('comment_added', (comment) => { ... });
socket.on('dashboard_updated', (update) => { ... });
socket.on('user_joined', (user) => { ... });
socket.on('user_left', (user) => { ... });
```

## 🔒 Security Features

### Authentication & Authorization
- JWT tokens with expiration
- Refresh token rotation
- Role-based access control (RBAC)
- Dashboard member management

### Data Protection
- HTTPS/TLS encryption
- Input validation & sanitization
- SQL injection prevention (parameterized queries)
- CORS protection
- Rate limiting (recommended)

### Infrastructure Security
- Network isolation (VPC)
- Security groups
- Secrets management
- Encrypted S3 buckets
- Database encryption at rest

## 📊 Monitoring & Logging

### Backend Logs
```bash
docker logs collab-dashboard_backend_1
```

### AI Service Logs
```bash
docker logs collab-dashboard_ai-service_1
```

### Kubernetes Logs
```bash
kubectl logs -n collab-dashboard -l app=backend --tail=100
```

### CloudWatch (AWS)
```bash
aws logs tail /ecs/collab-dashboard-backend --follow
```

## 🤝 Contributing

1. Create feature branch (`git checkout -b feature/amazing-feature`)
2. Commit changes (`git commit -m 'Add amazing feature'`)
3. Push to branch (`git push origin feature/amazing-feature`)
4. Open Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Troubleshooting

### Database Connection Issues
```bash
# Check PostgreSQL is running
docker-compose ps postgres

# Connect to database
docker-compose exec postgres psql -U postgres -d dashboard_db

# Check migration logs
docker-compose logs backend
```

### Redis Connection Issues
```bash
# Check Redis is running
docker-compose ps redis

# Test connection
docker-compose exec redis redis-cli ping
```

### AI Service Errors
```bash
# Check AI service logs
docker-compose logs ai-service

# Test API endpoint
curl http://localhost:8000/health
```

### Frontend Not Loading
```bash
# Check frontend logs
docker-compose logs frontend

# Verify API URL
echo $REACT_APP_API_URL
```

## 📞 Support

For issues and questions:
1. Check existing GitHub issues
2. Review documentation
3. Create a new issue with details

---

**Happy collaborating! 🚀**
