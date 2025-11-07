<template>
    <div class="logout-view" data-cy="logoutPage">
      <h1>Log Out</h1>
      <p>You will be redirected to home in 5 seconds</p>
    </div>
</template>
  
<script setup>
import { useRouter } from 'vue-router';
import { onMounted } from 'vue';
import { useAuthStore } from '@/stores/auth.store';
import api from '@/utils/api';

const router = useRouter();
const authStore = useAuthStore();

onMounted(async () => {
  try {
    // Llama a la API para invalidar el token en el backend
    await api.post('/v1/token/logout/');
  } catch (err) {
    console.warn('Error al hacer logout en el backend:', err);
  }

  // Limpia el store y localStorage
  authStore.logout();

  // Redirige tras 5 segundos
  setTimeout(() => {
    router.push('/');
  }, 5000);
});
</script>