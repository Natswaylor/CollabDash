# API Response Examples

## Authentication

### Successful Login
```json
{
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VySWQiOiI3ZTdiMzhjNC01YTVlLTQwZjUtOGZiOC04YjM5ZjE3MzU0MDkiLCJyb2xlIjoidXNlciIsImlhdCI6MTY5MzcyODI2MCwiZXhwIjoxNjk0MzMzMDYwfQ.abc123...",
  "user": {
    "id": "7e7b338c-5a5e-40f5-8fb8-8b39f1735409",
    "email": "john@example.com",
    "name": "John Doe"
  }
}
```

### Dashboard List
```json
[
  {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "name": "Q3 Sales Dashboard",
    "description": "Sales metrics for Q3",
    "created_by": "7e7b338c-5a5e-40f5-8fb8-8b39f1735409",
    "created_at": "2024-01-15T10:30:00Z",
    "updated_at": "2024-01-20T14:45:00Z",
    "config": {
      "charts": [
        {
          "id": "chart-1",
          "type": "line",
          "title": "Revenue Trend",
          "datasetId": "dataset-123"
        }
      ]
    }
  }
]
```

### Dashboard Detail
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "name": "Q3 Sales Dashboard",
  "description": "Sales metrics for Q3",
  "created_by": "7e7b338c-5a5e-40f5-8fb8-8b39f1735409",
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-20T14:45:00Z",
  "config": { ... },
  "members": [
    {
      "id": "7e7b338c-5a5e-40f5-8fb8-8b39f1735409",
      "email": "john@example.com",
      "name": "John Doe",
      "role": "owner"
    },
    {
      "id": "8f8c449d-6b6f-51g6-9gc9-9c40g2846510",
      "email": "jane@example.com",
      "name": "Jane Smith",
      "role": "editor"
    }
  ],
  "snapshots": [
    {
      "id": "snapshot-001",
      "created_at": "2024-01-20T14:45:00Z",
      "created_by": "7e7b338c-5a5e-40f5-8fb8-8b39f1735409"
    }
  ]
}
```

## Data Management

### Upload Response
```json
{
  "datasetId": "dataset-550e8400-e29b-41d4-a716",
  "name": "Q3 Sales Data",
  "rowCount": 1000,
  "insights": {
    "datasetId": "dataset-550e8400-e29b-41d4-a716",
    "rowCount": 1000,
    "columnCount": 5,
    "columns": ["date", "product", "region", "sales", "units"],
    "dataTypes": {
      "date": "object",
      "product": "object",
      "region": "object",
      "sales": "float64",
      "units": "int64"
    },
    "missingValues": {
      "date": 0,
      "product": 2,
      "region": 0,
      "sales": 1,
      "units": 0
    }
  }
}
```

### Datasets List
```json
[
  {
    "id": "dataset-550e8400-e29b-41d4-a716",
    "name": "Q3 Sales Data",
    "file_name": "sales_q3.csv",
    "row_count": 1000,
    "status": "ready",
    "created_at": "2024-01-15T10:30:00Z"
  },
  {
    "id": "dataset-660f9511-f30c-52e5-b827-557766551111",
    "name": "Customer Data",
    "file_name": "customers.json",
    "row_count": 5000,
    "status": "ready",
    "created_at": "2024-01-18T09:15:00Z"
  }
]
```

## AI Insights

### Anomaly Detection
```json
{
  "analysisType": "anomaly_detection",
  "totalAnomalies": 3,
  "anomalies": [
    {
      "index": 425,
      "data": {
        "date": "2024-01-15",
        "product": "Product A",
        "region": "North",
        "sales": 50000,
        "units": 150
      },
      "anomalyScore": -0.85
    },
    {
      "index": 728,
      "data": {
        "date": "2024-01-18",
        "product": "Product B",
        "region": "South",
        "sales": 2000,
        "units": 5
      },
      "anomalyScore": -0.92
    }
  ],
  "insights": [
    {
      "type": "outlier_detected",
      "column": "sales",
      "outlierCount": 2,
      "description": "Found 2 outliers in column 'sales' using Z-score > 3"
    },
    {
      "type": "outlier_detected",
      "column": "units",
      "outlierCount": 1,
      "description": "Found 1 outlier in column 'units' using Z-score > 3"
    }
  ],
  "threshold": 0.1
}
```

### Trend Detection
```json
{
  "analysisType": "trend_detection",
  "trends": [
    {
      "column": "sales",
      "trendType": "increasing",
      "slope": 125.5,
      "strength": "strong"
    },
    {
      "column": "units",
      "trendType": "decreasing",
      "slope": -2.3,
      "strength": "weak"
    }
  ]
}
```

### Clustering
```json
{
  "analysisType": "clustering",
  "clusters": [
    {
      "clusterId": 0,
      "size": 334,
      "percentage": 33.4,
      "center": [15000, 45, 0.85]
    },
    {
      "clusterId": 1,
      "size": 333,
      "percentage": 33.3,
      "center": [35000, 105, 0.92]
    },
    {
      "clusterId": 2,
      "size": 333,
      "percentage": 33.3,
      "center": [55000, 165, 0.78]
    }
  ]
}
```

## WebSocket Events

### User Joined
```json
{
  "userId": "7e7b338c-5a5e-40f5-8fb8-8b39f1735409",
  "userName": "John Doe",
  "timestamp": "2024-01-20T14:45:00Z"
}
```

### Comment Added
```json
{
  "dashboardId": "550e8400-e29b-41d4-a716-446655440000",
  "userId": "7e7b338c-5a5e-40f5-8fb8-8b39f1735409",
  "type": "comment",
  "data": {
    "text": "This spike is unusual. Need to investigate.",
    "x": 45.5,
    "y": 32.1
  },
  "timestamp": "2024-01-20T14:45:00Z"
}
```

### Dashboard Updated
```json
{
  "dashboardId": "550e8400-e29b-41d4-a716-446655440000",
  "userId": "8f8c449d-6b6f-51g6-9gc9-9c40g2846510",
  "type": "edit",
  "data": {
    "charts": [
      {
        "id": "chart-1",
        "type": "line",
        "title": "Updated Revenue Trend",
        "datasetId": "dataset-123"
      }
    ]
  },
  "timestamp": "2024-01-20T14:46:00Z"
}
```

### Annotation Added
```json
{
  "dashboardId": "550e8400-e29b-41d4-a716-446655440000",
  "userId": "7e7b338c-5a5e-40f5-8fb8-8b39f1735409",
  "type": "annotation",
  "data": {
    "chartId": "chart-1",
    "text": "Major marketing campaign launched"
  },
  "timestamp": "2024-01-20T14:47:00Z"
}
```

## Error Responses

### 401 Unauthorized
```json
{
  "error": "Invalid or expired token",
  "timestamp": "2024-01-20T14:45:00Z",
  "path": "/api/dashboards"
}
```

### 403 Forbidden
```json
{
  "error": "Insufficient permissions",
  "timestamp": "2024-01-20T14:45:00Z",
  "path": "/api/dashboards/550e8400-e29b-41d4-a716-446655440000"
}
```

### 404 Not Found
```json
{
  "error": "Dashboard not found",
  "timestamp": "2024-01-20T14:45:00Z",
  "path": "/api/dashboards/invalid-id"
}
```

### 500 Server Error
```json
{
  "error": "Database connection failed",
  "timestamp": "2024-01-20T14:45:00Z",
  "path": "/api/dashboards"
}
```
