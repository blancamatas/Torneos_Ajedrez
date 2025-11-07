<template>
    <div class="login-view">
      <h1>Login</h1>
      <form @submit.prevent="handleLogin" class="login-form">
        <div class="form-group">
          <label for="username">Username:</label>
          <input 
            type="text" 
            id="username" 
            v-model="username" 
            required
            data-cy="username"
          >
        </div>
        <div class="form-group">
          <label for="password">Password:</label>
          <input 
            type="password" 
            id="password" 
            v-model="password" 
            required
            data-cy="password"
          >
        </div>
        <button 
          type="submit" 
          class="login-button"
          data-cy="login-button"
        >
          Login
        </button>
        <p v-if="success" class="success-message" data-cy="success-message">{{ success }}</p>
        <p v-if="error" class="error-message" data-cy="error-message">{{ error }}</p>
      </form>
    </div>
  </template>
  
  <script setup>
  console.log("LoginView se ha cargado");
  import { ref } from 'vue';
  import { useAuthStore } from '@/stores/auth.store';
  import { useRouter } from 'vue-router';
  import { login } from '@/utils/api';
  
  const username = ref('');
  const password = ref('');
  const error = ref('');
  const authStore = useAuthStore();
  const router = useRouter();
  const success = ref('');
  
  // Función para manejar el inicio de sesión
  // Se llama cuando el usuario envía el formulario
  // Se utiliza async/await para manejar la promesa devuelta por la función login
  // Si la promesa se resuelve, se guarda el token en el store y se redirige al usuario
  async function handleLogin() {
    try {
      const response = await login(username.value, password.value);
      
      authStore.login(response.data, { username: username.value });

      success.value = 'Logged in successfully!';
      error.value = '';
      
      router.push('/');
    } catch (err) {
      error.value = 'Error: Invalid username or password';
      success.value= '';
      console.error('Login error:', err);
    }
  }
  </script>
  
  <style scoped>
  .login-view {
    max-width: 400px;
    margin: 2rem auto;
    padding: 1rem;
    border: 1px solid #ddd;
    border-radius: 8px;
  }
  
  .form-group {
    margin-bottom: 1rem;
  }
  
  label {
    display: block;
    margin-bottom: 0.5rem;
  }
  
  input {
    width: 100%;
    padding: 0.5rem;
    border: 1px solid #ccc;
    border-radius: 4px;
  }
  
  .login-button {
    width: 100%;
    padding: 0.75rem;
    background-color: #5f5f5f;
    color: white;
    border: none;
    border-radius: 4px;
    cursor: pointer;
  }

  input:-webkit-autofill,
input:-webkit-autofill:focus {
  background-color: white;
  -webkit-box-shadow: 0 0 0px 1000px white inset;
  -webkit-text-fill-color: #1d1e1f;
  border: 1px solid #0d5233;
}

  
  .error-message {
    color: red;
    margin-top: 1rem;
  }
  </style>