# Collaborative Data Dashboard & Insights Platform

## Architecture Overview

```
┌─────────────────────────────────────────────────────────┐
│                   Client (Browser)                       │
├─────────────────────────────────────────────────────────┤
│  React 18 + TypeScript + Recharts + Zustand             │
│  ├─ Authentication (Login/Signup)                        │
│  ├─ Dashboard Management UI                              │
│  ├─ Data Upload Interface                                │
│  ├─ Real-time Visualization                              │
│  └─ Collaboration Features (Comments, Annotations)       │
└──────────────────┬──────────────────────────────────────┘
                   │
         ┌─────────┼─────────┐
         │         │         │
    ┌────▼──┐  ┌───▼───┐ ┌──▼────┐
    │ HTTP  │  │WebSocket│ │ CDN  │
    │ REST  │  │Socket.IO│ │(S3) │
    └────┬──┘  └───┬───┘ └──┬────┘
         │         │        │
    ┌────▼─────────▼────────▼──────────┐
    │    API Gateway / Load Balancer    │
    │    (ALB / API Gateway)            │
    └────┬───────────────────────────┬──┘
         │                           │
    ┌────▼─────────────┐    ┌──────▼──────┐
    │  Backend API      │    │ WebSocket   │
    │  (Express.js)     │    │ Server      │
    │  Port: 5000       │    │ (Socket.IO) │
    │                   │    │ Port: 5000  │
    │ Routes:          │    │             │
    │ ├ /api/auth      │    └─────────────┘
    │ ├ /api/dashboards│
    │ ├ /api/data      │
    │ ├ /api/insights  │
    │ └ /health        │
    └────┬────┬─────┬──┘
         │    │     │
    ┌────▼┐┌──▼──┐┌─▼────────┐
    │  DB │ Cache│ Messaging │
    │     │      │  (Redis)  │
    │Postgres│Redis       │
    │ (RDS)  │   │ Port:6379│
    │ Port   │ Port       │
    │ 5432   │ 6379       │
    └────────┘└────────┘└────────┘
         │
    ┌────▼──────────────────┐
    │  AI Microservice       │
    │  (FastAPI - Python)    │
    │  Port: 8000            │
    │                        │
    │ Endpoints:             │
    │ ├ /health              │
    │ ├ /analyze             │
    │ ├ /detect-anomalies    │
    │ ├ /detect-trends       │
    │ └ /clustering          │
    │                        │
    │ ML Libraries:          │
    │ ├ scikit-learn         │
    │ ├ pandas               │
    │ ├ numpy                │
    │ └ scipy                │
    └────────────────────────┘
```

## Data Flow

### 1. Authentication Flow
```
User → Login → Backend → JWT Token → Store Locally → Requests with Token
```

### 2. Data Upload Flow
```
User → File Upload 
  → Backend (Validation) 
  → AI Service (Analysis) 
  → Insights Generated
  → PostgreSQL (Store Data + Metadata)
  → Redis (Cache)
  → WebSocket Broadcast to Clients
```

### 3. Real-time Collaboration Flow
```
User A → Edit Dashboard → Socket.IO Event
  → Backend Receives → Redis Cache Update
  → Broadcast to User B, C, D → Update UI in Real-time
```

### 4. AI Insights Generation
```
Dataset Uploaded 
  → AI Service Receives Data
  → Multiple Analysis Types:
     ├ Anomaly Detection (Isolation Forest)
     ├ Trend Analysis (Linear Regression)
     ├ Clustering (K-means)
     └ Statistical Tests (Z-score)
  → Results Stored in PostgreSQL
  → Served to Frontend
```

## Database Schema

```
users
├── id (UUID, PK)
├── email (VARCHAR, UNIQUE)
├── password (VARCHAR, hashed)
├── name (VARCHAR)
├── role (VARCHAR)
├── created_at (TIMESTAMP)
└── updated_at (TIMESTAMP)

dashboards
├── id (UUID, PK)
├── name (VARCHAR)
├── description (TEXT)
├── config (JSONB)
├── created_by (UUID, FK → users)
├── created_at (TIMESTAMP)
└── updated_at (TIMESTAMP)

dashboard_members
├── id (UUID, PK)
├── dashboard_id (UUID, FK → dashboards)
├── user_id (UUID, FK → users)
├── role (VARCHAR) -- owner, editor, viewer
├── joined_at (TIMESTAMP)
└── UNIQUE(dashboard_id, user_id)

datasets
├── id (UUID, PK)
├── dashboard_id (UUID, FK → dashboards)
├── name (VARCHAR)
├── file_name (VARCHAR)
├── row_count (INTEGER)
├── status (VARCHAR) -- pending, processing, ready, failed
├── created_by (UUID, FK → users)
├── created_at (TIMESTAMP)
└── updated_at (TIMESTAMP)

dataset_records
├── id (UUID, PK)
├── dataset_id (UUID, FK → datasets)
├── data (JSONB)
└── created_at (TIMESTAMP)

dataset_insights
├── id (UUID, PK)
├── dataset_id (UUID, FK → datasets)
├── insight_type (VARCHAR)
├── insights_data (JSONB)
└── created_at (TIMESTAMP)

dashboard_snapshots
├── id (UUID, PK)
├── dashboard_id (UUID, FK → dashboards)
├── name (VARCHAR)
├── config (JSONB)
├── created_by (UUID, FK → users)
└── created_at (TIMESTAMP)

dashboard_comments
├── id (UUID, PK)
├── dashboard_id (UUID, FK → dashboards)
├── user_id (UUID, FK → users)
├── content (TEXT)
├── position_x (FLOAT)
├── position_y (FLOAT)
└── created_at (TIMESTAMP)

chart_annotations
├── id (UUID, PK)
├── dashboard_id (UUID, FK → dashboards)
├── chart_id (VARCHAR)
├── user_id (UUID, FK → users)
├── content (TEXT)
└── created_at (TIMESTAMP)
```

## Cache Strategy (Redis)

```
Key Patterns:
├── dashboard:{dashboardId}:config → Dashboard configuration
├── dashboard:{dashboardId}:users → Active users in dashboard
├── user:{userId}:sessions → User sessions
├── dataset:{datasetId}:insights → Cached insights
└── cache:invalidation:timestamp → Cache invalidation tracker
```

## WebSocket Events

### Server → Client
```
user_joined       - New user joined dashboard
user_left         - User left dashboard
comment_added     - New comment posted
annotation_added  - New annotation added
dashboard_updated - Dashboard config changed
cursor_moved      - Cursor position update
user_typing       - User is typing indicator
```

### Client → Server
```
join_dashboard    - User enters dashboard
leave_dashboard   - User leaves dashboard
add_comment       - Post a comment
add_annotation    - Add chart annotation
edit_dashboard    - Update dashboard
cursor_move       - Move cursor
typing            - Indicate typing
```

## Security Layers

```
1. Network Level
   ├── VPC (Private/Public Subnets)
   ├── Security Groups (Firewall Rules)
   ├── NACLs (Network ACLs)
   └── WAF (Web Application Firewall)

2. Transport Level
   ├── HTTPS/TLS 1.3
   ├── WSS (Secure WebSocket)
   └── Certificate Management

3. Application Level
   ├── JWT Tokens (Stateless Auth)
   ├── RBAC (Role-Based Access Control)
   ├── Input Validation
   ├── SQL Parameterization
   └── CORS Headers

4. Data Level
   ├── Encryption at Rest (S3, RDS)
   ├── Encryption in Transit
   ├── Database User Permissions
   └── Secrets Management
```

## Deployment Architecture

### Development
```
Docker Compose
├── Frontend (Nginx)
├── Backend (Node.js)
├── AI Service (Python)
├── PostgreSQL
└── Redis
```

### Staging/Production
```
AWS / Kubernetes Cluster
├── Frontend (ECS/K8s + ALB)
├── Backend (ECS/K8s + ALB)
├── AI Service (ECS/K8s)
├── RDS Aurora PostgreSQL
├── ElastiCache Redis
├── S3 (File Storage)
├── CloudFront (CDN)
└── Route53 (DNS)
```

## Scalability Design

### Horizontal Scaling
```
Auto-Scaling Groups (ASG)
├── Backend: 2-10 instances
├── AI Service: 2-5 instances
└── Frontend: 2-4 instances

Load Balancing
├── Application Load Balancer (ALB)
├── Health Checks (every 10s)
└── Connection Draining (graceful shutdown)
```

### Vertical Scaling
```
Resource Management
├── CPU Requests/Limits
├── Memory Requests/Limits
└── Persistent Volume Claims (PVC)
```

### Database Scaling
```
RDS Aurora
├── Multi-AZ (High Availability)
├── Read Replicas (Read Scaling)
├── Connection Pooling (PgBouncer)
└── Automated Backups
```

### Caching Strategy
```
Redis Cluster
├── Multi-node (High Availability)
├── Replication
├── Persistence (RDB + AOF)
└── Cache Invalidation Policy
```

## Monitoring & Observability

```
Metrics & Logging
├── CloudWatch (AWS)
│   ├── Logs (ECS, Lambda)
│   ├── Metrics (CPU, Memory)
│   └── Alarms (Auto-actions)
├── Prometheus (K8s)
│   ├── Time-series Metrics
│   ├── Alerting Rules
│   └── Grafana Dashboards
└── Distributed Tracing
    ├── AWS X-Ray
    └── Jaeger

Health Checks
├── Application Health Endpoints
├── Database Connection Pools
├── Cache Server Status
└── AI Service Availability
```

## Disaster Recovery

```
Backup Strategy
├── Database
│   ├── Daily Snapshots (RDS)
│   ├── Cross-region Replication
│   └── Point-in-time Recovery
├── S3 Files
│   ├── Versioning Enabled
│   ├── Cross-region Replication
│   └── Lifecycle Policies
└── Application Code
    ├── Git Repository (GitHub)
    └── Container Registry

Recovery Time Objective (RTO): 1 hour
Recovery Point Objective (RPO): 15 minutes
```

## Cost Optimization

```
1. Compute
   ├── Reserved Instances (RDS, EC2)
   ├── Spot Instances (for non-critical)
   └── Right-sizing (t3 vs t3a)

2. Storage
   ├── S3 Lifecycle Policies
   ├── Glacier (Archive)
   └── Compression

3. Data Transfer
   ├── VPC Endpoints
   ├── CloudFront (CDN)
   └── NAT Gateway Optimization

4. Databases
   ├── Aurora Serverless
   ├── Read Replicas
   └── Query Optimization
```

## Performance Optimization

```
Frontend
├── Code Splitting (React Router)
├── Lazy Loading (Components)
├── Image Optimization
├── Bundle Size Reduction
└── Service Workers (PWA)

Backend
├── Query Optimization
├── Connection Pooling
├── Caching (Redis)
├── Rate Limiting
└── Compression (gzip)

Database
├── Indexes (B-tree)
├── Query Analysis (EXPLAIN)
├── Connection Pooling
└── Materialized Views
```

---

For implementation details, see [README.md](README.md) and [DEPLOYMENT.md](DEPLOYMENT.md)
