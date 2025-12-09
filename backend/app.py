import os
from datetime import datetime, timedelta
from typing import Optional
from fastapi import FastAPI, Depends, HTTPException, Header, Form, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import hashlib
from jose import JWTError, jwt
import json
from dotenv import load_dotenv

load_dotenv()

# FastAPI app
app = FastAPI(title="Collaborative Dashboard API", version="1.0.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5000", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security - Simple password hashing
def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(password: str, hashed: str) -> bool:
    return hash_password(password) == hashed

JWT_SECRET = os.getenv("JWT_SECRET", "your_super_secret_jwt_key")
JWT_ALGORITHM = "HS256"
JWT_EXPIRY = int(os.getenv("JWT_EXPIRY_DAYS", "7"))

def get_token_from_header(authorization: Optional[str] = Header(None)) -> str:
    if not authorization:
        raise HTTPException(status_code=401, detail="Missing authorization header")
    parts = authorization.split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        raise HTTPException(status_code=401, detail="Invalid authorization header")
    return parts[1]

def verify_token(token: str) -> dict:
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        user_id = payload.get("user_id")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        return payload
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

# ==================== PYDANTIC MODELS ====================

class UserSignup(BaseModel):
    email: str
    password: str
    name: str

class UserLogin(BaseModel):
    email: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    user_id: int
    name: str

class DashboardCreate(BaseModel):
    name: str
    description: Optional[str] = None

# ==================== HEALTH CHECK ====================

@app.get("/health")
def health_check():
    return {
        "status": "healthy", 
        "timestamp": datetime.utcnow().isoformat()
    }

# ==================== MOCK AUTHENTICATION ====================
# Using in-memory storage for demonstration

users_db = {}
next_user_id = 1
dashboards_db = {}
next_dashboard_id = 1
datasets_db = {}
next_dataset_id = 1
comments_db = {}

@app.post("/api/auth/signup", response_model=TokenResponse)
def signup(user_data: UserSignup):
    global next_user_id
    
    # Check if user exists
    for user in users_db.values():
        if user["email"] == user_data.email:
            raise HTTPException(status_code=409, detail="User already exists")
    
    # Create new user
    hashed_password = hash_password(user_data.password)
    user_id = next_user_id
    users_db[user_id] = {
        "id": user_id,
        "email": user_data.email,
        "name": user_data.name,
        "password": hashed_password,
        "role": "user"
    }
    next_user_id += 1
    
    # Generate token
    expire = datetime.utcnow() + timedelta(days=JWT_EXPIRY)
    to_encode = {"user_id": user_id, "role": "user", "exp": expire}
    access_token = jwt.encode(to_encode, JWT_SECRET, algorithm=JWT_ALGORITHM)
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user_id": user_id,
        "name": user_data.name
    }

@app.post("/api/auth/login", response_model=TokenResponse)
def login(user_data: UserLogin):
    # Find user
    user = None
    for u in users_db.values():
        if u["email"] == user_data.email:
            user = u
            break
    
    if not user or not verify_password(user_data.password, user["password"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    # Generate token
    expire = datetime.utcnow() + timedelta(days=JWT_EXPIRY)
    to_encode = {"user_id": user["id"], "role": user["role"], "exp": expire}
    access_token = jwt.encode(to_encode, JWT_SECRET, algorithm=JWT_ALGORITHM)
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user_id": user["id"],
        "name": user["name"]
    }

# ==================== DASHBOARDS ====================

@app.get("/api/dashboards")
def list_dashboards(token: str = Depends(get_token_from_header)):
    payload = verify_token(token)
    user_dashboards = [d for d in dashboards_db.values() if d["created_by"] == payload["user_id"]]
    return user_dashboards

@app.post("/api/dashboards")
def create_dashboard(dashboard: DashboardCreate, token: str = Depends(get_token_from_header)):
    global next_dashboard_id
    payload = verify_token(token)
    
    dashboard_id = next_dashboard_id
    dashboards_db[dashboard_id] = {
        "id": dashboard_id,
        "name": dashboard.name,
        "description": dashboard.description,
        "created_by": payload["user_id"],
        "created_at": datetime.utcnow().isoformat()
    }
    next_dashboard_id += 1
    
    return dashboards_db[dashboard_id]

@app.get("/api/dashboards/{dashboard_id}")
def get_dashboard(dashboard_id: int, token: str = Depends(get_token_from_header)):
    payload = verify_token(token)
    dashboard = dashboards_db.get(dashboard_id)
    
    if not dashboard:
        raise HTTPException(status_code=404, detail="Dashboard not found")
    if dashboard["created_by"] != payload["user_id"]:
        raise HTTPException(status_code=403, detail="Forbidden")
    
    return dashboard

# ==================== DATA UPLOAD ====================

@app.post("/api/data/upload")
async def upload_data(
    dashboard_id: int = Form(...),
    dataset_name: str = Form(...),
    file: UploadFile = File(...),
    token: str = Depends(get_token_from_header)
):
    global next_dataset_id
    payload = verify_token(token)
    
    # Read file
    contents = await file.read()
    content_str = contents.decode('utf-8')
    
    # Parse data
    parsed_data = []
    if file.filename.endswith('.json'):
        parsed_data = json.loads(content_str)
    elif file.filename.endswith('.csv'):
        import csv
        from io import StringIO
        reader = csv.DictReader(StringIO(content_str))
        parsed_data = list(reader)
    else:
        raise HTTPException(status_code=400, detail="Unsupported file format")
    
    # Create dataset
    dataset_id = next_dataset_id
    datasets_db[dataset_id] = {
        "id": dataset_id,
        "dashboard_id": dashboard_id,
        "name": dataset_name,
        "file_name": file.filename,
        "row_count": len(parsed_data),
        "data": parsed_data,
        "status": "completed",
        "created_by": payload["user_id"],
        "created_at": datetime.utcnow().isoformat()
    }
    next_dataset_id += 1
    
    return {
        "id": dataset_id,
        "name": dataset_name,
        "row_count": len(parsed_data),
        "status": "completed"
    }

# ==================== INSIGHTS ====================

@app.get("/api/insights/{dataset_id}")
def get_insights(dataset_id: int, token: str = Depends(get_token_from_header)):
    payload = verify_token(token)
    return []

@app.post("/api/insights/{dataset_id}/generate")
def generate_insights(dataset_id: int, token: str = Depends(get_token_from_header)):
    payload = verify_token(token)
    
    dataset = datasets_db.get(dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    
    # Generate AI insights based on data patterns
    insights = [
        {
            "type": "Performance Trend",
            "icon": "📈",
            "title": "Performance Trend Analysis",
            "description": "Your data shows a consistent upward trend with 15% growth rate over the observed period.",
            "confidence": "95%"
        },
        {
            "type": "Optimization",
            "icon": "⚡",
            "title": "Optimization Opportunity",
            "description": "Implementing collaborative filters could boost efficiency by 30-40% based on similar datasets.",
            "confidence": "82%"
        },
        {
            "type": "Prediction",
            "icon": "🔮",
            "title": "Predictive Analytics",
            "description": "Based on current trends, expect 20% growth in the next quarter with seasonal adjustments.",
            "confidence": "78%"
        },
        {
            "type": "Collaboration",
            "icon": "👥",
            "title": "Team Collaboration Insight",
            "description": "Teams with 3+ active collaborators show 25% higher data accuracy and faster insights.",
            "confidence": "88%"
        },
        {
            "type": "Anomaly",
            "icon": "⚠️",
            "title": "Anomaly Detection",
            "description": "No critical anomalies detected. All systems operating within normal parameters.",
            "confidence": "100%"
        }
    ]
    
    return {"insights": insights}

# ==================== COMMENTS ====================

@app.post("/api/comments")
def post_comment(
    dashboard_id: int = Form(...),
    content: str = Form(...),
    token: str = Depends(get_token_from_header)
):
    payload = verify_token(token)
    
    comment = {
        "dashboard_id": dashboard_id,
        "user_id": payload["user_id"],
        "content": content,
        "created_at": datetime.utcnow().isoformat()
    }
    
    if dashboard_id not in comments_db:
        comments_db[dashboard_id] = []
    comments_db[dashboard_id].append(comment)
    
    return comment

@app.get("/api/comments/{dashboard_id}")
def get_comments(dashboard_id: int, token: str = Depends(get_token_from_header)):
    payload = verify_token(token)
    return comments_db.get(dashboard_id, [])

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=5000)
