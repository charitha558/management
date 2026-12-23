/**
 * Centralized API Client for ConstructAI Backend REST APIs.
 * Note: API keys (e.g., GEMINI_API_KEY) are NEVER stored or exposed in the frontend.
 */

const API_BASE = import.meta.env.VITE_API_BASE_URL || '/api';

export function getToken() {
  return localStorage.getItem('constructai_token');
}

async function request(endpoint, options = {}) {
  const token = getToken();
  const headers = { ...(options.headers || {}) };

  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }

  const isFormData = options.body instanceof FormData;
  if (!isFormData && options.body && !headers['Content-Type']) {
    headers['Content-Type'] = 'application/json';
  }

  const res = await fetch(`${API_BASE}${endpoint}`, {
    ...options,
    headers,
  });

  if (!res.ok) {
    let message = `Request failed (${res.status})`;
    try {
      const data = await res.json();
      if (typeof data.detail === 'string') message = data.detail;
      else if (Array.isArray(data.detail)) message = data.detail.map((e) => e.msg).join(', ');
    } catch {
      // ignore JSON parse failure
    }
    throw new Error(message);
  }

  const contentType = res.headers.get('content-type') || '';
  if (contentType.includes('application/json')) {
    return res.json();
  }
  return res;
}

export const api = {
  // Health
  health: () => request('/health'),

  // Auth
  register: (body) => request('/auth/register', { method: 'POST', body: JSON.stringify(body) }),
  login: (body) => request('/auth/login', { method: 'POST', body: JSON.stringify(body) }),
  me: () => request('/auth/me'),

  // Dashboard
  dashboardSummary: () => request('/dashboard/summary'),

  // Projects & Progress
  getProjects: (params = {}) => {
    const qs = new URLSearchParams();
    if (params.search) qs.set('search', params.search);
    if (params.status && params.status !== 'All') qs.set('status', params.status);
    if (params.building_type && params.building_type !== 'All') qs.set('building_type', params.building_type);
    const s = qs.toString();
    return request(`/projects${s ? `?${s}` : ''}`);
  },
  createProject: (body) => request('/projects', { method: 'POST', body: JSON.stringify(body) }),
  updateProject: (id, body) => request(`/projects/${id}`, { method: 'PUT', body: JSON.stringify(body) }),
  deleteProject: (id) => request(`/projects/${id}`, { method: 'DELETE' }),
  getAllProgress: () => request('/projects/progress/all'),
  getProjectProgress: (id) => request(`/projects/${id}/progress`),
  addProgress: (body) => request('/projects/progress', { method: 'POST', body: JSON.stringify(body) }),

  // Materials
  getMaterials: (params = {}) => {
    const qs = new URLSearchParams();
    if (params.category && params.category !== 'All') qs.set('category', params.category);
    if (params.low_stock_only) qs.set('low_stock_only', 'true');
    const s = qs.toString();
    return request(`/materials${s ? `?${s}` : ''}`);
  },
  createMaterial: (body) => request('/materials', { method: 'POST', body: JSON.stringify(body) }),
  updateMaterial: (id, body) => request(`/materials/${id}`, { method: 'PUT', body: JSON.stringify(body) }),
  deleteMaterial: (id) => request(`/materials/${id}`, { method: 'DELETE' }),
  getMaterialTransactions: () => request('/materials/transactions'),

  // Labour / Workers
  getWorkers: (params = {}) => {
    const qs = new URLSearchParams();
    if (params.category && params.category !== 'All') qs.set('category', params.category);
    if (params.availability && params.availability !== 'All') qs.set('availability', params.availability);
    const s = qs.toString();
    return request(`/workers${s ? `?${s}` : ''}`);
  },
  createWorker: (body) => request('/workers', { method: 'POST', body: JSON.stringify(body) }),
  deleteWorker: (id) => request(`/workers/${id}`, { method: 'DELETE' }),
  markAttendance: (body) => request('/workers/attendance', { method: 'POST', body: JSON.stringify(body) }),
  getLabourStats: () => request('/workers/stats/overview'),

  // AI Modules
  analyzeImage: (formData) => request('/ai/analyze-image', { method: 'POST', body: formData }),
  getImageAnalyses: () => request('/ai/image-analyses'),
  estimateCost: (body) => request('/ai/cost-estimation', { method: 'POST', body: JSON.stringify(body) }),
  getCostEstimations: () => request('/ai/cost-estimations'),
  predictDelay: (body) => request('/ai/delay-prediction', { method: 'POST', body: JSON.stringify(body) }),
  getDelayPredictions: () => request('/ai/delay-predictions'),
  chat: (body) => request('/ai/chat', { method: 'POST', body: JSON.stringify(body) }),
  getChatHistory: (sessionId = 'default-session') => request(`/ai/chat/history?session_id=${encodeURIComponent(sessionId)}`),

  // Documents
  getDocuments: () => request('/documents'),
  uploadDocument: (formData) => request('/documents/upload', { method: 'POST', body: formData }),
  analyzeDocument: (body) => request('/documents/analyze', { method: 'POST', body: JSON.stringify(body) }),
  deleteDocument: (id) => request(`/documents/${id}`, { method: 'DELETE' }),

  // Reports
  getReports: () => request('/reports'),
  generateReport: (body) => request('/reports/generate', { method: 'POST', body: JSON.stringify(body) }),
};

export function formatINR(value) {
  const num = Number(value || 0);
  return new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency: 'INR',
    maximumFractionDigits: 0,
  }).format(num);
}

export function formatBytes(bytes) {
  if (!bytes) return '0 B';
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}
