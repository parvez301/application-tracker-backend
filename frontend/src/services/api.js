import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || '/api/v1';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor
api.interceptors.request.use(
  (config) => {
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Helper function to transform application data
const transformApplication = (app) => {
  if (!app) return app;
  
  // Transform _id to id for frontend compatibility
  if (app._id && !app.id) {
    app.id = app._id;
  }
  
  return app;
};

const transformApplicationsResponse = (response) => {
  if (response.applications && Array.isArray(response.applications)) {
    response.applications = response.applications.map(transformApplication);
  } else if (response._id) {
    // Single application response
    return transformApplication(response);
  }
  
  return response;
};

// Response interceptor
api.interceptors.response.use(
  (response) => {
    const data = response.data;
    
    // Transform application data to ensure _id becomes id
    const transformedData = transformApplicationsResponse(data);
    
    return transformedData;
  },
  (error) => {
    const message = error.response?.data?.detail || error.message || 'An error occurred';
    return Promise.reject(new Error(message));
  }
);

export const applicationService = {
  // Get all applications
  getApplications: async (params = {}) => {
    const response = await api.get('/applications', { params });
    return response;
  },

  // Get single application
  getApplication: async (id) => {
    const response = await api.get(`/applications/${id}`);
    return response;
  },

  // Create new application
  createApplication: async (applicationData) => {
    const response = await api.post('/applications/', applicationData);
    return response;
  },

  // Update application
  updateApplication: async (id, applicationData) => {
    const response = await api.put(`/applications/${id}`, applicationData);
    return response;
  },

  // Update application status
  updateApplicationStatus: async (id, status) => {
    const response = await api.put(`/applications/${id}/status`, { status });
    return response;
  },

  // Delete application
  deleteApplication: async (id) => {
    await api.delete(`/applications/${id}`);
  },

  // Get cover letter
  getCoverLetter: async (id) => {
    const response = await api.get(`/applications/${id}/cover-letter`);
    return response;
  },

  // Regenerate cover letter
  regenerateCoverLetter: async (id) => {
    const response = await api.post(`/applications/${id}/regenerate-cover-letter`);
    return response;
  },

  // Get workflow status
  getWorkflowStatus: async (id) => {
    const response = await api.get(`/applications/${id}/workflow-status`);
    return response;
  },
};

export const healthService = {
  // Health check
  healthCheck: async () => {
    const response = await api.get('/health');
    return response;
  },
};

export default api;