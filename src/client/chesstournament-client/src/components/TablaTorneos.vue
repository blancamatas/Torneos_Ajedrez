
<template>
    <div id="tabla-torneos">
        <div v-if="!torneos.length" class="no-tournaments-msg">

            No tournaments available.
        </div>
        <div v-else>
            <table class="table">
                <thead>
                    <tr>
                        <th>Name</th>
                        <th>Date</th>
                    </tr>
                </thead>
                <tbody>
                  <tr v-for="torneo in torneos" :key="torneo.id">
                        <td>
                            <router-link :to="`/tournamentdetail/${torneo.id}`" :data-cy="(cypress ? cypress : '') + torneo.name">
                            {{ torneo.name }}
                            </router-link>
                        </td>
                        <td>{{ torneo.start_date }}</td>
                    </tr>
                </tbody>
            </table>
        </div>
    </div>
</template>


<!-- src/components/TablaTorneos.vue -->
<script setup>
import { ref } from 'vue';

// Definicion del componente Vue
defineOptions({
    // Nombre del componente
    name: 'tabla-torneos',
});

// Declaramos y damos valor por defecto para la propiedad torneos
const props = defineProps({
    torneos: { type: Array, default: [] },
    cypress: { type: String, default: '' }
});

</script>


<style scoped>
.tournament-list {
  padding: 1rem;
  background-color: #1a1a1a;
  border-radius: 10px;
  color: white;
}
h2 {
  margin-bottom: 1rem;
}
table {
  width: 100%;
  border-collapse: collapse;
}
th, td {
  padding: 0.5rem;
  border-bottom: 1px solid #555;
}
a {
  color: #0d5233;
  text-decoration: none;
}
a:hover {
  text-decoration: underline;
}


.no-tournaments-msg {
  background-color: #e6f4ea; 
  color: #0d5233;          
  padding: 1rem;
  border: 1px solid #0d5233;
  border-radius: 6px;
  margin-top: 1rem;
  font-weight: 500;
}


</style>