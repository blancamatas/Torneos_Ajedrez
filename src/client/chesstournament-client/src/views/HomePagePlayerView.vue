<template>
  <div class="home-page">
    <section class="welcome-section">
      <h1>Welcome to the Chess Tournament Database</h1>
      <p class="intro-text">
        This database allows players to update their own game results.
        Admins can create tournaments, but players can report results themselves.
      </p>
      <p v-if="authStore.isAuthenticated">
        <a data-cy="admin-log">Hello, you are logged in as an administrator</a>
      </p>
      <p class="search-hint">
        Use the search bar to find tournaments by name. Check the <RouterLink to="/faq">FAQ</RouterLink> for more info.
      </p>
    </section>

    <div class="button-container" v-if="authStore.isAuthenticated">
      <button class="primary-button" @click="navigateToCreateTournament" data-cy="create-Tournament-button">
      Create Tournament
      </button>
    </div>

    <section class="tournaments-section">
      <h2 class="section-title">All Tournaments</h2>

      <TablaTorneos :torneos="paginatedTournaments"/>

      <div class="pagination-controls">
        <button class="pagination-button" @click="goToPrevious" :disabled="!previous" :data-cy="'previous-button'">← Previous</button>
        <button class="pagination-button" @click="goToNext" :disabled="!next" :data-cy="'next-button'">Next →</button>
      </div>
    </section>

    <section class="search-section">
      <h3 class="section-subtitle">Search a Tournament</h3>
      <div class="search-container">
        <input 
          type="text" 
          v-model="searchText"
          placeholder="Enter tournament name..." 
          class="search-input"
          data-cy="input-search" 
        >
        <button class="search-button" @click="handleSearch" data-cy=submit-search>Search</button>
      </div>
      <TablaTorneos :torneos="busqueda" cypress="search-" v-if="busqueda.length > 0" />
    </section>
  </div>
</template>

  <script setup>
  import { ref, onMounted, computed } from 'vue';
  import api from '@/utils/api';
  import TablaTorneos from '@/components/TablaTorneos.vue';
  import { useAuthStore } from '@/stores/auth.store';
  import { useRouter } from 'vue-router';

  const tournaments = ref([]);
  const busqueda = ref([]);
  const searchText = ref('');
  const authStore = useAuthStore();
  const router = useRouter();
  const page = ref(1);
  const pageSize = 5;

// FUncion para navegar a la página de creación de torneos
  const navigateToCreateTournament = () => {
    router.push('/creategame');
  };
  
  // Función para obtener los torneos desde la API
  const fetchTournaments = async () => {
    try {
      const response = await api.get('/v1/tournaments/?page_size=1000'); 
      tournaments.value = response.data.results;
      console.log('Torneos cargados:', tournaments.value);
    } catch (error) {
      console.error('Error fetching tournaments:', error);
    }
};
  // Función para buscar torneos por nombre
  const handleSearch = async () => {
    try {
      const response = await api.post('/v1/searchTournaments/', {
        search_string: searchText.value
      });
      busqueda.value = response.data;
    } catch (error) {
      console.error('Error searching tournaments:', error);
    }
  };

  const paginatedTournaments = computed(() => {
    const start = (page.value - 1) * pageSize;
    return tournaments.value.slice(start, start + pageSize);
  });

  const next = computed(() => {
  return (page.value * pageSize) < tournaments.value.length;
  });

  const previous = computed(() => {
    return page.value > 1;
  });

  const goToNext = () => {
    if (page.value * pageSize < tournaments.value.length) {
      page.value++;
    }
  };

  const goToPrevious = () => {
    if (page.value > 1) {
      page.value--;
    }
  };
  
  onMounted(() => {
    fetchTournaments().then(() => {
    console.log('Torneos cargados:', tournaments.value);
  });
  });
  </script>
  
  <style scoped>
  .home-page {
    max-width: 1200px;
    margin: 0 auto;
    padding: 2rem;
    font-family: Arial, sans-serif;
  }
  
  .welcome-section {
    background-color: #f8f9fa;
    padding: 1.5rem;
    border-radius: 8px;
    margin-bottom: 2rem;
  }
  
  .welcome-section h1 {
    color: #2a2727;
    font-size: 1.8rem;
    margin-bottom: 1rem;
  }
  
  .intro-text, .search-hint {
    color: #495057;
    line-height: 1.6;
  }
  
  .tournaments-section {
    margin-top: 2rem;
  }
  
  .tournaments-table {
    width: 100%;
    border-collapse: collapse;
    margin-top: 1rem;
  }
  
  .tournaments-table th, 
  .tournaments-table td {
    padding: 12px 15px;
    text-align: left;
    border-bottom: 1px solid #dee2e6;
  }
  
  .tournaments-table th {
    background-color: #1b1d1e;
    color: white;
  }
  
  .pagination-controls {
    display: flex;
    justify-content: center;
    gap: 1rem;
    margin-top: 1.5rem;
  }
  
  .pagination-button {
    padding: 8px 16px;
    background-color: #5f5f5f;
    color: white;
    border: none;
    border-radius: 4px;
    cursor: pointer;
  }
  
  .search-bar {
    display: flex;
    gap: 1rem;
    margin-top: 2rem;
  }
  
  .search-input {
    flex-grow: 1;
    padding: 10px;
    border: 1px solid #ced4da;
    border-radius: 4px;
  }
  
  .search-button {
    padding: 10px 20px;
    background-color: #0d5233;
    color: white;
    border: none;
    border-radius: 4px;
    cursor: pointer;
  }

  .primary-button{
    padding: 10px 20px;
    background-color: #0d5233;
    color: white;
    border: none;
    border-radius: 4px;
    cursor: pointer;
  }

  .auth-button {
  padding: 10px 20px;
  background-color: #27805898;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  margin: 1rem 0;
}

.auth-button:hover {
  background-color: #27805898;
}

</style>