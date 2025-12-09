import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import IsolationForest
from sklearn.cluster import KMeans
from scipy import stats
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="CollabDash AI Service",
    description="AI-powered insights and anomaly detection",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class AnalysisRequest(BaseModel):
    datasetId: str
    data: List[Dict[str, Any]]
    analysisType: str = "anomaly_detection"

class AnomalyRequest(BaseModel):
    data: List[Dict[str, Any]]
    analysisType: str = "anomaly_detection"

@app.get("/health")
async def health():
    return {"status": "healthy", "service": "AI Service"}

@app.post("/analyze")
async def analyze_data(request: AnalysisRequest):
    """
    Analyze data for insights, validation, and anomalies
    """
    try:
        logger.info(f"Analyzing dataset {request.datasetId}")
        
        # Convert to DataFrame
        df = pd.DataFrame(request.data)
        
        insights = {
            "datasetId": request.datasetId,
            "rowCount": len(df),
            "columnCount": len(df.columns),
            "columns": list(df.columns),
            "dataTypes": df.dtypes.astype(str).to_dict(),
            "missingValues": df.isnull().sum().to_dict(),
            "basicStats": df.describe().to_dict(),
        }
        
        # Detect numeric columns for further analysis
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        
        if numeric_cols:
            insights["numericColumns"] = numeric_cols
            insights["correlations"] = df[numeric_cols].corr().to_dict()
        
        logger.info(f"Dataset analysis complete: {len(insights)} insights")
        return insights
    except Exception as e:
        logger.error(f"Analysis error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/detect-anomalies")
async def detect_anomalies(request: AnomalyRequest):
    """
    Detect anomalies in numerical data using Isolation Forest
    """
    try:
        logger.info("Starting anomaly detection")
        
        df = pd.DataFrame(request.data)
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        
        if not numeric_cols:
            return {
                "anomalyDetectionType": "none",
                "message": "No numeric columns found for anomaly detection",
                "anomalies": []
            }
        
        # Prepare data
        X = df[numeric_cols].fillna(df[numeric_cols].mean()).values
        
        # Normalize
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        
        # Isolation Forest
        iso_forest = IsolationForest(contamination=0.1, random_state=42)
        anomaly_labels = iso_forest.fit_predict(X_scaled)
        
        anomalies = []
        anomaly_indices = np.where(anomaly_labels == -1)[0]
        
        for idx in anomaly_indices[:10]:  # Top 10 anomalies
            row = df.iloc[idx].to_dict()
            anomalies.append({
                "index": int(idx),
                "data": row,
                "anomalyScore": float(iso_forest.score_samples(X_scaled[idx:idx+1])[0])
            })
        
        # Sort by anomaly score
        anomalies.sort(key=lambda x: x["anomalyScore"])
        
        # Statistical insights
        insights = []
        for col in numeric_cols[:5]:  # Top 5 columns
            z_scores = np.abs(stats.zscore(df[col].dropna()))
            outliers = np.sum(z_scores > 3)
            
            if outliers > 0:
                insights.append({
                    "type": "outlier_detected",
                    "column": col,
                    "outlierCount": int(outliers),
                    "description": f"Found {outliers} outliers in column '{col}' using Z-score > 3"
                })
        
        logger.info(f"Detected {len(anomalies)} anomalies")
        
        return {
            "analysisType": "anomaly_detection",
            "totalAnomalies": len(anomalies),
            "anomalies": anomalies,
            "insights": insights,
            "threshold": 0.1
        }
    except Exception as e:
        logger.error(f"Anomaly detection error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/detect-trends")
async def detect_trends(request: AnomalyRequest):
    """
    Detect trends in time-series or sequential data
    """
    try:
        logger.info("Starting trend detection")
        
        df = pd.DataFrame(request.data)
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        
        trends = []
        for col in numeric_cols[:3]:
            values = df[col].dropna().values
            
            if len(values) < 2:
                continue
            
            # Simple linear regression slope
            x = np.arange(len(values))
            slope, intercept = np.polyfit(x, values, 1)
            
            trend_type = "increasing" if slope > 0 else "decreasing"
            
            trends.append({
                "column": col,
                "trendType": trend_type,
                "slope": float(slope),
                "strength": "strong" if abs(slope) > np.std(values) * 0.1 else "weak"
            })
        
        logger.info(f"Detected {len(trends)} trends")
        
        return {
            "analysisType": "trend_detection",
            "trends": trends
        }
    except Exception as e:
        logger.error(f"Trend detection error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/clustering")
async def perform_clustering(request: AnomalyRequest):
    """
    Perform K-means clustering on data
    """
    try:
        logger.info("Starting clustering analysis")
        
        df = pd.DataFrame(request.data)
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        
        if len(numeric_cols) < 2:
            return {
                "analysisType": "clustering",
                "message": "Need at least 2 numeric columns for clustering",
                "clusters": []
            }
        
        # Prepare data
        X = df[numeric_cols].fillna(df[numeric_cols].mean()).values
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        
        # K-means with k=3
        kmeans = KMeans(n_clusters=3, random_state=42, n_init=10)
        labels = kmeans.fit_predict(X_scaled)
        
        clusters = []
        for cluster_id in range(3):
            cluster_mask = labels == cluster_id
            cluster_size = np.sum(cluster_mask)
            
            if cluster_size > 0:
                clusters.append({
                    "clusterId": int(cluster_id),
                    "size": int(cluster_size),
                    "percentage": float(cluster_size / len(df) * 100),
                    "center": kmeans.cluster_centers_[cluster_id].tolist()
                })
        
        logger.info(f"Identified {len(clusters)} clusters")
        
        return {
            "analysisType": "clustering",
            "clusters": clusters
        }
    except Exception as e:
        logger.error(f"Clustering error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
