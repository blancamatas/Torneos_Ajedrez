import { defineStore } from 'pinia';
import { ref, computed } from 'vue';

export const useAuthStore = defineStore('auth', () => {
  const token = ref(null);
  const user = ref(null);

  function login(tokenReceived, userData) {
    token.value = tokenReceived.auth_token;
    user.value = userData;
    //Opcional: Guardar en localStorage para persistencia
    localStorage.setItem('authToken', tokenReceived.auth_token);
  }

  function logout() {
    token.value = null;
    user.value = null;
    localStorage.removeItem('authToken');
  }

  const isAuthenticated = computed(() => !!token.value);

  return { token, user, login, logout, isAuthenticated };
});