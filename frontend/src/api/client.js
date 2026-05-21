import axios from 'axios';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const client = axios.create({
  baseURL: API_URL,
  headers: { 'Content-Type': 'application/json' },
  timeout: 60000,
});

export const api = {
  getProducts: (params) => client.get('/products', { params }),
  getProduct: (id) => client.get(`/products/${id}`),
  chat: (data) => client.post('/chat', data),
  semanticSearch: (data) => client.post('/semantic-search', data),
  compare: (data) => client.post('/compare', data),
  recommend: (data) => client.post('/recommend', data),
  health: () => client.get('/health'),
};

export default client;
