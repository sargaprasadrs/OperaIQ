import apiClient from '@/lib/api-client';
import { Document, AnalyticsData, SearchFilters } from '@/types';

export const documentService = {
  // Upload document
  async uploadDocument(file: File) {
    const formData = new FormData();
    formData.append('file', file);

    const response = await apiClient.post('/documents/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });

    return response.data;
  },

  // Batch upload
  async batchUpload(files: File[]) {
    const formData = new FormData();
    files.forEach((file) => {
      formData.append('files', file);
    });

    const response = await apiClient.post('/documents/batch-upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });

    return response.data;
  },

  // Get review queue
  async getReviewQueue(page: number = 1, limit: number = 20) {
    const response = await apiClient.get('/documents/review-queue', {
      params: { page, limit },
    });
    return response.data;
  },

  // Get single document
  async getDocument(documentId: string) {
    const response = await apiClient.get(`/documents/${documentId}`);
    return response.data;
  },

  // Update document fields
  async updateDocument(documentId: string, updates: Partial<any>) {
    const response = await apiClient.put(`/documents/${documentId}`, updates);
    return response.data;
  },

  // Approve document
  async approveDocument(documentId: string, corrections: any) {
    const response = await apiClient.post(`/documents/${documentId}/approve`, corrections);
    return response.data;
  },

  // Reject document
  async rejectDocument(documentId: string, reason: string) {
    const response = await apiClient.post(`/documents/${documentId}/reject`, { reason });
    return response.data;
  },

  // Search documents
  async searchDocuments(filters: SearchFilters) {
    const response = await apiClient.get('/documents', { params: filters });
    return response.data;
  },

  // Get document history
  async getDocumentHistory(documentId: string) {
    const response = await apiClient.get(`/documents/${documentId}/history`);
    return response.data;
  },
};

export const analyticsService = {
  // Get dashboard analytics
  async getDashboardAnalytics() {
    const response = await apiClient.get('/analytics/dashboard');
    return response.data;
  },

  // Get daily trends
  async getDailyTrends(days: number = 30) {
    const response = await apiClient.get('/analytics/daily-trends', { params: { days } });
    return response.data;
  },

  // Get shift summaries
  async getShiftSummaries(days: number = 7) {
    const response = await apiClient.get('/analytics/shift-summaries', { params: { days } });
    return response.data;
  },

  // Get machine summaries
  async getMachineSummaries(days: number = 30) {
    const response = await apiClient.get('/analytics/machine-summaries', { params: { days } });
    return response.data;
  },

  // Get operational anomalies
  async getAnomalies(limit: number = 10) {
    const response = await apiClient.get('/analytics/anomalies', { params: { limit } });
    return response.data;
  },
};
