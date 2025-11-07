<template>
  <div class="tournament-detail">
    <h1>
      Tournament: <em data-cy="tournament-title">{{ tournament?.name }}</em>
    </h1>

    <label v-if="tournament?.name" data-cy="tournament-title" style="display: none">
      {{ tournament.name }}
    </label>

    <button @click="loadData" class="btn btn-primary" :disabled="loading">
      {{ loading ? 'Refreshing...' : 'Refresh Page' }}
    </button>
    <p>Click the accordions below to expand/collapse the content.</p>

    
    <details open>
      <summary :data-cy="`standing-accordion-button`">Standing</summary>
      <table class="table">
        <thead>
          <tr>
            <th>Rank</th>
            <th>Name</th>
            <th>Score</th>
            <th>Wins</th>
            <th>Black Times</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="player in ranking" :key="player.id" :data-cy="`ranking-${player.rank}`">
            <td>{{ player.rank }}</td>
            <td>{{ player.name }}</td>
            <td>{{ Number(player.score).toFixed(2) }}</td>
            <td>{{ Number(player.WI).toFixed(2) }}</td>
            <td>{{ Number(player.BT).toFixed(2) }}</td>
          </tr>
        </tbody>
      </table>
    </details>

    <details open>
      <summary>Pairings/Results</summary>

      <h3 v-if="tournament">{{ tournament.board_type }}</h3>

      <p v-if="otb">
        The abbreviations used in the "result" column are explained at the end of the page.<br />
        Press ♟ to update the game result. See the <RouterLink to="/faq">FAQ</RouterLink> for more information.
      </p>
      <p v-else>
        Press ♟ to update the game result. See the <RouterLink to="/faq">FAQ</RouterLink> for more information.
      </p>

      <div v-for="round in rounds" :key="round.round_id" class="round-section">
        <h3 :data-cy="`round_${round.round_number}`">{{ round.round_name }}</h3>
        <table class="table">
          <thead>
            <tr>
              <th>Table</th>
              <th>White</th>
              <th>Result</th>
              <th>Black</th>
              <th v-if="authStore.isAuthenticated">Result (Admin)</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="game in round.games" :key="game.game_id"
              :data-cy="`game_${round.round_number}_${game.game_number}`">
              <td>{{ game.rankingOrder }}</td>
              <td>{{ game.white?.name }}</td>
              <td>
                <template v-if="!game.finished">
                  <template v-if="otb">
                    <select v-model="otbResults[game.game_id]" class="result-select"
                      :data-cy="`select-${round.round_number}-${game.game_number}`">
                      <option disabled value="">choose result</option>
                      <option value="White wins (1-0)" :data-cy="`input-${round.round_number}-${game.game_number}`">
                        White wins (1-0)</option>
                      <option value="b" :data-cy="`input-${round.round_number}-${game.game_number}`">Black wins (0-1)
                      </option>
                      <option value="=" :data-cy="`input-${round.round_number}-${game.game_number}`">Draw (1/2-1/2)
                      </option>
                      <option value="*" :data-cy="`input-${round.round_number}-${game.game_number}`">Unknown Result (*)
                      </option>
                    </select>
                  </template>
                  <template v-else>
                    <input v-model="lichessIds[game.game_id]" placeholder="type gameID" class="result-input"
                      :data-cy="`input-${round.round_number}-${game.game_number}`" />
                  </template>

                  <button @click="submitResult(game)" class="small-button"
                    :data-cy="`button-${round.round_number}-${game.game_number}`">♟</button>
                </template>

                <template v-else>

                  <span class="result-input" :data-cy="`input-${round.round_number}-${game.game_number}`">
                    {{ resultTranform(game.result) }}
                  </span>

                </template>
              </td>

              <td>{{ game.black?.name || '-' }}</td>
              <td v-if="authStore.isAuthenticated">
                <select v-model="otbResults[game.game_id]" class="result-select"
                  :data-cy="`select-admin-${round.round_number}-${game.game_number}`">
                  <option disabled value="">choose result</option>
                  <option value="w">White wins (1-0)</option>
                  <option value="b">Black wins (0-1)</option>
                  <option value="=">Draw (1/2-1/2)</option>
                  <option value="*">Unknown Result (*)</option>
                </select>

                <button @click="submitResultAsAdmin(game)" class="small-button"
                  :data-cy="`button-admin-${round.round_number}-${game.game_number}`">
                  ♟
                </button>
              </td>

            </tr>
          </tbody>
        </table>
      </div>
    </details>

    <div v-if="error" class="error">{{ error }}</div>
    <div v-if="loading">Loading tournament...</div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue';
import { useRoute } from 'vue-router';
import api from '@/utils/api';
import { useAuthStore } from '@/stores/auth.store';
const authStore = useAuthStore();

const route = useRoute();
const otb = computed(() => tournament.value?.board_type === "OTB");
const tournament = ref(null);
const ranking = ref([]);
const rounds = ref([]);
const loading = ref(true);
const error = ref('');
const lichessIds = ref({});
const otbResults = ref({});
const playerCredential = ref({});

const loadData = async () => {
  loading.value = true;
  const id = route.params.id;
  try {
    // 1. Cargar torneo
    const response = await api.get(`/v1/tournaments/${id}/`);
    tournament.value = response.data;

    // 2. Cargar ranking
    const rankingRes = await api.get(`/v1/get_ranking/${id}/`);
    ranking.value = Object.values(rankingRes.data).sort((a, b) => a.rank - b.rank);

    // 3. Cargar resultados de rondas
    const roundsRes = await api.get(`/v1/get_round_results/${id}/`);
    rounds.value = roundsRes.data.rounds;

    // 4. Cargar ids de partidas de lichess
    rounds.value.forEach((round, indexRound) => {
      round.round_number = indexRound + 1;
      round.games.forEach((game, indexGame) => {
        game.game_number = indexGame + 1;
      });
    });

    // 5. Cargar ids de partidas de lichess
    rounds.value.forEach(r => {
      r.games.forEach(g => {
        g.finished = g.finished === true || g.finished === "true";
      });
    });

    rounds.value.forEach(r => {
      r.games.forEach(g => {
        if (g.result && !g.finished) {
          otbResults.value[g.game_id] = g.result;
        }
      });
    });

    console.log("Rounds loaded:", JSON.stringify(rounds.value, null, 2));
  } catch (err) {
    console.error(err);
    error.value = 'Failed to load tournament data';
  } finally {
    loading.value = false;
  }
};


onMounted(loadData);

// Funcion para subir un resultado de una partida
// Se usa tanto para OTB como para Lichess
// En el caso de OTB, se sube el resultado y el email del jugador
// En el caso de Lichess, se sube el id de la partida
const submitResult = async (game) => {
  try {
    if (otb.value) {
      const selected = otbResults.value[game.game_id];
      if (!selected) return;

      if (authStore.isAuthenticated) {
        const otbResult = selected === 'White wins (1-0)' ? 'w' : selected;
        await api.post('/v1/admin_update_game/', {
          game_id: game.game_id,
          otb_result: otbResult
        });
      } else {
        const email = prompt("Enter your email:");
        if (!email) {
          return alert("Please enter your email.");
        }
        await api.post('/v1/update_otb_game/', {
          game_id: game.game_id,
          otb_result: selected,
          email: email
        });
      }

    } else {
      const lichessId = lichessIds.value[game.game_id];
      if (!lichessId) return;

      if (authStore.isAuthenticated) {
        await api.post('/v1/update_lichess_game/', {
          game_id: game.game_id,
          lichess_game_id: lichessId
        });
      } else {
        await api.post('/v1/update_lichess_game/', {
          game_id: game.game_id,
          lichess_game_id: lichessId,
        });
      }
    }
    await loadData();
    rounds.value = JSON.parse(JSON.stringify(rounds.value));
    return alert("Result updated succesfully!")
  } catch (err) {
    console.error("Error updating result:", err);
    alert("Email or Username does not match any of the players of the game.");
  }
};

// Funcion para subir un resultado de una partida como admin
const submitResultAsAdmin = async (game) => {
  const selected = otbResults.value[game.game_id];
  if (!selected) return;

  try {
    await api.post('/v1/admin_update_game/', {
      game_id: game.game_id,
      otb_result: selected
    });
    await loadData();
    alert("Admin result updated!");
  } catch (err) {
    console.error("Admin update error:", err);
    alert("Failed to update as admin.");
  }
};

const resultTranform = (res) => {
  if (res === "w") return "1-0";
  if (res === "b") return "0-1";
  if (res === "=") return "½-½";
  if (res === "*") return "*";
  if (res === "1-0" || res === "0-1" || res === "½-½") return res;
};


</script>

<style scoped>
.tournament-detail {
  padding: 2rem;
}

.table {
  width: 100%;
  border-collapse: collapse;
  margin: 1rem 0;
}

.table th,
.table td {
  border: 1px solid #ddd;
  padding: 0.5rem;
}

input.result-input {
  padding: 3px;
  margin-right: 0.5rem;
}

.small-button {
  padding: 3px 8px;
  font-size: 0.8rem;
  cursor: pointer;
}

.table {
  scroll-margin-top: 250px;
}



.round-section {
  margin-bottom: 2rem;
}

.error {
  color: red;
  margin-top: 1rem;
}

details summary {
  cursor: pointer;
  font-weight: bold;
  background: #e6f0ff;
  padding: 0.5rem;
  margin-top: 1rem;
}

.result-select {
  padding: 3px;
  margin-right: 0.5rem;
}


.btn-primary,
.btn-primary {
  background-color: #0d5233;
  border: none;
  color: white;
  transition: background-color 0.2s;
}

.btn-primary:hover,
.btn-primary:focus,
.btn-primary:active,
.btn-primary:hover,
.btn-primary:focus,
.btn-primary:active {
  background-color: #278058;
  box-shadow: none;
  outline: none;
}

.btn-primary:disabled,
.btn-primary:disabled:active,
.btn-primary:disabled:focus,
.btn-primary:disabled:hover,
.btn-primary:disabled,
.btn-primary:disabled:active,
.btn-primary:disabled:focus,
.btn-primary:disabled:hover {
  background-color: #0d5233;
  color: white;
  opacity: 0.6;
  cursor: not-allowed;
  box-shadow: none;
  outline: none;
}

.btn-primary:focus,
.btn-primary:active,
.btn-primary:focus:active,
.btn-primary:disabled,
.btn-primary:disabled:active,
.btn-primary:disabled:focus,
.btn-primary:disabled:focus:active {
  background-color: #0d5233;
  color: white;
  box-shadow: none;
  outline: none;
  border: none;
}


details summary {
  cursor: pointer;
  font-weight: bold;
  background: #b6bdb83e;
  padding: 0.5rem;
  margin-top: 1rem;
  border-radius: 5px;
}


</style>
