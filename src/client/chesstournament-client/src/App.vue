
<template>
  <div id="app">
    <header class="app-header">
      <div class="logo">
        <router-link to="/">Chess Tournament</router-link>
      </div>
      <nav class="main-nav">
        <ul>
          <li>
            <router-link to="/">Home</router-link>
          </li>
          <li>
            <router-link to="/login" data-cy="login-cypress-test">Admin Log-in</router-link>
          </li>
          <li>
            <router-link to="/logout" data-cy="logout-cypress-test">Log-Out</router-link>
          </li>
          <li>
            <router-link to="/faq" data-cy="faq-cypress-test">FAQ</router-link>
          </li>
        </ul>
      </nav>
    </header>

    <router-view />

    <footer>
      © 2025 Copyright: Blanca Matas & Gabriella Leaño
    </footer>
  </div>
</template>

<script setup>
import { RouterView } from 'vue-router'
</script>

<style>
.app {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.app-header {
  background-color: #0d5233;
  color: white;
  padding: 1rem;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.logo a {
  color: white;
  font-weight: bold;
  font-size: 1.5rem;
  text-decoration: none;
}

.main-nav ul {
  display: flex;
  list-style: none;
  gap: 1rem;
}

.main-nav a {
  color: white;
  text-decoration: none;
  padding: 0.5rem;
  border-radius: 4px;
}

.main-nav a:hover {
  background-color: #27805898;
}

footer {
  margin-top: auto;
  text-align: center;
  padding: 1rem;
  background: #f8f9fa;
}
</style>
