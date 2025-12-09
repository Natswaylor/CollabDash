import os
from datetime import datetime, timedelta
from typing import Optional
from fastapi import FastAPI, Depends, HTTPException, status, UploadFile, File, Form, Header
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Boolean, Text, JSON, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from pydantic import BaseModel, EmailStr
from passlib.context import CryptContext
from jose import JWTError, jwt
import json
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Database setup
DATABASE_URL = f"postgresql://{os.getenv('DB_USER', 'postgres')}:{os.getenv('DB_PASSWORD', 'postgres_password')}@{os.getenv('DB_HOST', 'localhost')}:{os.getenv('DB_PORT', '5432')}/{os.getenv('DB_NAME', 'dashboard_db')}"

engine = create_engine(DATABASE_URL, echo=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Security
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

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

# FastAPI app
app = FastAPI(title="Collaborative Dashboard API", version="1.0.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==================== DATABASE MODELS ====================

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    password = Column(String, nullable=False)
    role = Column(String, default="user")
    created_at = Column(DateTime, default=datetime.utcnow)

class Dashboard(Base):
    __tablename__ = "dashboards"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(Text)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Dataset(Base):
    __tablename__ = "datasets"
    
    id = Column(Integer, primary_key=True, index=True)
    dashboard_id = Column(Integer, ForeignKey("dashboards.id"), nullable=False)
    name = Column(String, nullable=False)
    file_name = Column(String)
    row_count = Column(Integer)
    status = Column(String, default="processing")  # processing, completed, failed
    data = Column(JSON)  # Store parsed CSV/JSON data
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class Insight(Base):
    __tablename__ = "insights"
    
    id = Column(Integer, primary_key=True, index=True)
    dataset_id = Column(Integer, ForeignKey("datasets.id"), nullable=False)
    insight_type = Column(String)  # anomaly, trend, clustering
    description = Column(Text)
    data = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)

class Comment(Base):
    __tablename__ = "comments"
    
    id = Column(Integer, primary_key=True, index=True)
    dashboard_id = Column(Integer, ForeignKey("dashboards.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

# Create tables - but with error handling for missing database
try:
    Base.metadata.create_all(bind=engine)
except Exception as e:
    print(f"Warning: Could not create tables. Database may not be available: {e}")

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

class DashboardResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True

class DatasetResponse(BaseModel):
    id: int
    name: str
    row_count: Optional[int]
    status: str
    
    class Config:
        from_attributes = True

# ==================== UTILITIES ====================

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(user_id: int, role: str) -> str:
    expire = datetime.utcnow() + timedelta(days=JWT_EXPIRY)
    to_encode = {"user_id": user_id, "role": role, "exp": expire}
    encoded_jwt = jwt.encode(to_encode, JWT_SECRET, algorithm=JWT_ALGORITHM)
    return encoded_jwt

def verify_token(token: str, db: Session) -> dict:
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        user_id = payload.get("user_id")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        return payload
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

# ==================== HEALTH CHECK ====================

@app.get("/health")
def health_check():
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}

# ==================== AUTHENTICATION ====================

@app.post("/api/auth/signup", response_model=TokenResponse)
def signup(user_data: UserSignup, db: Session = Depends(get_db)):
    # Check if user exists
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(status_code=409, detail="User already exists")
    
    # Create new user
    hashed_password = hash_password(user_data.password)
    new_user = User(
        email=user_data.email,
        name=user_data.name,
        password=hashed_password,
        role="user"
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    # Generate token
    access_token = create_access_token(new_user.id, new_user.role)
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user_id": new_user.id,
        "name": new_user.name
    }

@app.post("/api/auth/login", response_model=TokenResponse)
def login(user_data: UserLogin, db: Session = Depends(get_db)):
    # Find user
    user = db.query(User).filter(User.email == user_data.email).first()
    if not user or not verify_password(user_data.password, user.password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    # Generate token
    access_token = create_access_token(user.id, user.role)
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user_id": user.id,
        "name": user.name
    }

# ==================== DASHBOARDS ====================

@app.get("/api/dashboards")
def list_dashboards(token: str = Depends(get_token_from_header), db: Session = Depends(get_db)):
    payload = verify_token(token, db)
    dashboards = db.query(Dashboard).filter(Dashboard.created_by == payload["user_id"]).all()
    return dashboards

@app.post("/api/dashboards", response_model=DashboardResponse)
def create_dashboard(dashboard: DashboardCreate, token: str = Depends(get_token_from_header), db: Session = Depends(get_db)):
    payload = verify_token(token, db)
    new_dashboard = Dashboard(
        name=dashboard.name,
        description=dashboard.description,
        created_by=payload["user_id"]
    )
    db.add(new_dashboard)
    db.commit()
    db.refresh(new_dashboard)
    return new_dashboard

@app.get("/api/dashboards/{dashboard_id}", response_model=DashboardResponse)
def get_dashboard(dashboard_id: int, token: str = Depends(get_token_from_header), db: Session = Depends(get_db)):
    payload = verify_token(token, db)
    dashboard = db.query(Dashboard).filter(
        Dashboard.id == dashboard_id,
        Dashboard.created_by == payload["user_id"]
    ).first()
    if not dashboard:
        raise HTTPException(status_code=404, detail="Dashboard not found")
    return dashboard

# ==================== DATA UPLOAD ====================

@app.post("/api/data/upload")
async def upload_data(
    dashboard_id: int = Form(...),
    dataset_name: str = Form(...),
    file: UploadFile = File(...),
    token: str = Depends(get_token_from_header),
    db: Session = Depends(get_db)
):
    payload = verify_token(token, db)
    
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
    dataset = Dataset(
        dashboard_id=dashboard_id,
        name=dataset_name,
        file_name=file.filename,
        row_count=len(parsed_data),
        data=parsed_data,
        status="completed",
        created_by=payload["user_id"]
    )
    db.add(dataset)
    db.commit()
    db.refresh(dataset)
    
    return {"id": dataset.id, "name": dataset.name, "row_count": dataset.row_count, "status": "completed"}

# ==================== INSIGHTS ====================

@app.get("/api/insights/{dataset_id}")
def get_insights(dataset_id: int, token: str = Depends(get_token_from_header), db: Session = Depends(get_db)):
    payload = verify_token(token, db)
    insights = db.query(Insight).filter(Insight.dataset_id == dataset_id).all()
    return insights

@app.post("/api/insights/{dataset_id}/generate")
def generate_insights(dataset_id: int, token: str = Depends(get_token_from_header), db: Session = Depends(get_db)):
    payload = verify_token(token, db)
    
    # Get dataset
    dataset = db.query(Dataset).filter(Dataset.id == dataset_id).first()
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    
    # Simple anomaly detection using statistics
    try:
        import pandas as pd
        import numpy as np
        
        df = pd.DataFrame(dataset.data)
        insights_list = []
        
        # Detect numeric columns
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        
        for col in numeric_cols:
            try:
                mean = df[col].mean()
                std = df[col].std()
                anomalies = df[(df[col] > mean + 3*std) | (df[col] < mean - 3*std)]
                
                if len(anomalies) > 0:
                    insight = Insight(
                        dataset_id=dataset_id,
                        insight_type="anomaly",
                        description=f"Found {len(anomalies)} anomalies in column '{col}'",
                        data={"column": col, "count": len(anomalies)}
                    )
                    db.add(insight)
                    insights_list.append(insight)
            except:
                pass
        
        db.commit()
        return {"insights": len(insights_list), "message": "Insights generated"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ==================== COMMENTS ====================

@app.post("/api/comments")
def post_comment(dashboard_id: int, content: str, token: str = Depends(get_token_from_header), db: Session = Depends(get_db)):
    payload = verify_token(token, db)
    
    comment = Comment(
        dashboard_id=dashboard_id,
        user_id=payload["user_id"],
        content=content
    )
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment

@app.get("/api/comments/{dashboard_id}")
def get_comments(dashboard_id: int, token: str = Depends(get_token_from_header), db: Session = Depends(get_db)):
    payload = verify_token(token, db)
    comments = db.query(Comment).filter(Comment.dashboard_id == dashboard_id).all()
    return comments

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=5000)
