import axios from 'axios';
import { useAuthStore } from '@/stores/auth.store';


const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL,
});

// Función para login
export const login = async (username, password) => {
  return api.post('/v1/token/login/', { username, password });
};

// Configura Axios para incluir el token en futuras peticiones
api.interceptors.request.use((config) => {
  const authStore = useAuthStore();
  if (authStore.token) {
    config.headers.Authorization = `Token ${authStore.token}`;
  }
  return config;
});

export default api;