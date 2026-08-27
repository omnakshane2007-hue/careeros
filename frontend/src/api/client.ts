// CareerOS — API Client
// Uses Vite proxy → /api routes to http://localhost:8000/api

import axios, { AxiosError } from 'axios';
import type { ChatRequest, ChatResponse, RefineRequest } from '../types';

const api = axios.create({
  baseURL: '/api',
  timeout: 120000, // 2 min timeout for LLM calls
  headers: {
    'Content-Type': 'application/json',
  },
});

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  (error: AxiosError) => {
    const detail = (error.response?.data as { detail?: string })?.detail;
    const message = detail || error.message || 'An unexpected error occurred';
    return Promise.reject(new Error(message));
  }
);

export async function sendChat(request: ChatRequest): Promise<ChatResponse> {
  const response = await api.post<ChatResponse>('/chat', request);
  return response.data;
}

export async function sendRefine(request: RefineRequest): Promise<ChatResponse> {
  const response = await api.post<ChatResponse>('/refine', request);
  return response.data;
}

export async function getCareers() {
  const response = await api.get('/careers');
  return response.data;
}

export async function healthCheck() {
  const response = await api.get('/health');
  return response.data;
}
