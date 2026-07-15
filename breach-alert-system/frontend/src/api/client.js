import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 30000,
});

// Request interceptor
apiClient.interceptors.request.use(
  (config) => {
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor
apiClient.interceptors.response.use(
  (response) => {
    return response.data;
  },
  (error) => {
    if (error.response) {
      console.error('API Error:', error.response.data);
      return Promise.reject(error.response.data);
    } else if (error.request) {
      console.error('Network Error:', error.request);
      return Promise.reject({ message: 'Network error. Please check your connection.' });
    } else {
      console.error('Error:', error.message);
      return Promise.reject({ message: error.message });
    }
  }
);

export const api = {
  // Register identifier for monitoring
  register: (identifier, type, userId = 1) =>
    apiClient.post('/api/register', { identifier, type, user_id: userId }),

  // Get dashboard data
  getDashboard: () => apiClient.get('/api/dashboard'),

  // Trigger breach check
  checkBreach: (identifierHash) =>
    apiClient.post('/api/check-breach', { identifier_hash: identifierHash }),

  // Scan all monitored identifiers
  scanAll: () => apiClient.post('/api/scan-all'),

  // Resolve alert
  resolveAlert: (alertId) =>
    apiClient.post('/api/resolve-alert', { alert_id: alertId }),

  // Upload dataset file for import
  uploadDataset: (file, defaultType = 'email') => {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('default_type', defaultType);
    return apiClient.post('/api/upload-dataset', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },

  // Check password
  checkPassword: (password) =>
    apiClient.post('/api/check-password', null, { params: { password } }),

  // Health check
  health: () => apiClient.get('/health'),
};

export default api;
