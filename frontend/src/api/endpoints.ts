import apiClient from './client';

export const authAPI = {
  signup: (email: string, password: string, name: string) =>
    apiClient.post('/auth/signup', { email, password, name }),
  login: (email: string, password: string) =>
    apiClient.post('/auth/login', { email, password }),
};

export const dashboardAPI = {
  list: () => apiClient.get('/dashboards'),
  get: (id: string) => apiClient.get(`/dashboards/${id}`),
  create: (name: string, description?: string) =>
    apiClient.post('/dashboards', { name, description }),
  update: (id: string, data: any) => apiClient.put(`/dashboards/${id}`, data),
  delete: (id: string) => apiClient.delete(`/dashboards/${id}`),
  createSnapshot: (id: string, name: string, config: any) =>
    apiClient.post(`/dashboards/${id}/snapshots`, { name, config }),
  restoreSnapshot: (id: string, snapshotId: string) =>
    apiClient.post(`/dashboards/${id}/snapshots/${snapshotId}/restore`, {}),
};

export const dataAPI = {
  upload: (dashboardId: string, file: File, datasetName: string) => {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('dashboardId', dashboardId);
    formData.append('datasetName', datasetName);
    return apiClient.post('/data/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
  getDatasets: (dashboardId: string) => apiClient.get(`/data/datasets/${dashboardId}`),
  getRecords: (datasetId: string) => apiClient.get(`/data/records/${datasetId}`),
  delete: (datasetId: string) => apiClient.delete(`/data/${datasetId}`),
};

export const insightsAPI = {
  analyze: (datasetId: string, analysisType?: string) =>
    apiClient.post(`/insights/analyze/${datasetId}`, { analysisType }),
  getInsights: (datasetId: string) => apiClient.get(`/insights/${datasetId}`),
};
