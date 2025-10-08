/**
 * API service for backend communication
 */
import axios from 'axios';
import { SimulateRequest, SimulateResponse, FeedbackRequest, FeedbackResponse } from '../types';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const apiService = {
  /**
   * Simulate conversation with AI persona
   */
  async simulate(request: SimulateRequest): Promise<SimulateResponse> {
    try {
      const response = await api.post<SimulateResponse>('/simulate', request);
      return response.data;
    } catch (error) {
      console.error('Error in simulate API:', error);
      throw error;
    }
  },

  /**
   * Get feedback on communication skills
   */
  async getFeedback(request: FeedbackRequest): Promise<FeedbackResponse> {
    try {
      const response = await api.post<FeedbackResponse>('/feedback', request);
      return response.data;
    } catch (error) {
      console.error('Error in feedback API:', error);
      throw error;
    }
  },

  /**
   * Health check
   */
  async healthCheck(): Promise<any> {
    try {
      const response = await api.get('/health');
      return response.data;
    } catch (error) {
      console.error('Error in health check:', error);
      throw error;
    }
  },
};

export default apiService;

