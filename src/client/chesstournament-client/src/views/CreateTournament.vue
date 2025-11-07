<template>
    <div class="create-tournament-page">
      <section class="form-section">
        <div class="header-container">
          <h1>Chess Tournament</h1>
        </div>
        
        <form @submit.prevent="handleSubmit" class="tournament-form">
          <div class="form-card">
            <h2 class="form-title">Create a Tournament</h2>
            
            <div class="form-group">
              <label for="name" data-cy="tournament-title-label">Tournament name</label>
              <input 
                type="text" 
                id="name" 
                v-model="formData.name" 
                required
                class="form-input"
                placeholder="My tournament name"
                data-cy="name-cypress-test"
              >
            </div>

            <div class="form-group">
              <div class="checkbox-container">
                <input 
                  type="checkbox" 
                  id="only_administrative" 
                  v-model="formData.only_administrative" 
                  class="simple-checkbox"
                  data-cy="only_administrative-cypress-test"
                >
                <label for="only_administrative" class="checkbox-label">
                  Only administrator can update games
                </label>
              </div>
              <p class="hint-text">Set to false if user can update names. Otherwise only administrator can input the game results.</p>
            </div>
            
            <div class="form-group">
              <label for="tournament_type">Pairing system</label>
              <select 
                id="tournament_type" 
                v-model="formData.tournament_type" 
                required
                class="form-select"
                data-cy="single_round_robin-cypress-test"
              >
                <option value="SR">Round Robin</option>
                <option value="DR"> Double Round Robin</option>
                <option value="DD">Double Round Robin (same day)</option>
                <option value="SW">Swiss</option>
              </select>
            </div>
  
            <div class="form-group">
              <label for="board_type">Board type</label>
              <select 
                id="board_type" 
                v-model="formData.board_type" 
                required
                class="form-select"
                @change="handleBoardTypeChange"
                data-cy=boardtype-cypress-test
              >
                <option value="OTB">OTB (Over-the-board)</option>
                <option value="LIC">Lichess</option>
              </select>
              <p class="hint-text">Games played on lichess, OTB, etc.</p>
            </div>
          </div>
  
          <div class="form-card">
            <h3 class="section-title">Points System</h3>
            <p class="section-description">Provide points awarded to player if:</p>
            <div class="points-grid">
              <div class="points-item">
                <label>Win</label>
                <div class="points-input-container">
                  <input 
                    type="number" 
                    step="0.1" 
                    v-model="formData.win_points" 
                    required
                    class="points-input"
                  >
                  <span class="points-suffix">pts</span>
                </div>
              </div>
              <div class="points-item">
                <label>Draw</label>
                <div class="points-input-container">
                  <input 
                    type="number" 
                    step="0.1" 
                    v-model="formData.draw_points" 
                    required
                    class="points-input"
                  >
                  <span class="points-suffix">pts</span>
                </div>
              </div>
              <div class="points-item">
                <label>Loss</label>
                <div class="points-input-container">
                  <input 
                    type="number" 
                    step="0.1" 
                    v-model="formData.lose_points" 
                    required
                    class="points-input"
                  >
                  <span class="points-suffix">pts</span>
                </div>
              </div>
            </div>
          </div>
  
          <div class="form-card">
            <h3 class="section-title">Ranking Methods</h3>
            <p class="section-description">Select ranking methods (order will be applied as checked):</p>
            
            <div class="ranking-methods">
              <div 
                v-for="method in availableRankingMethods" 
                :key="method.value"
                class="ranking-method"
              >
                <input 
                  type="checkbox" 
                  :id="`-option-${method.value.toLowerCase()}`"  
                  :value="method.value" 
                  v-model="formData.rankingList"
                  class="ranking-checkbox"
                >
                <label :for="`-option-${method.value.toLowerCase()}`" class="ranking-label">
                  <span class="checkbox-custom"></span>
                  <span class="method-name">{{ method.label }}</span>
                </label>
              </div>
            </div>

            <div class="selected-order" v-if="formData.rankingList.length > 0">
              <h4 class="order-title">Application order:</h4>
              <ol class="order-list">
                <li v-for="(method, index) in formData.rankingList" :key="index">
                  {{ getMethodLabel(method) }}
                </li>
              </ol>
            </div>
          </div>

          <div class="form-group">
              <label for="tournament_speed">Tournament category</label>
              <select 
                id="tournament_speed" 
                v-model="formData.tournament_speed" 
                required
                class="form-select"
                data-cy="tournament_speed-cypress-test"
              >
                <option value="CL">Classical</option>
                <option value="RA"> Rapid</option>
                <option value="BL">Blitz</option>
                <option value="BU">Bullet</option>
              </select>
            </div>


  

            <div class="form-group">
            <label for="players">Players</label>
            <textarea
              id="input_9"
              v-model="formData.players"
              required
              class="form-input"
              :placeholder="playerPlaceholder"
              rows="5"
              data-cy="players-cypress-test"
            ></textarea>
            <p class="hint-text">{{ formatHint }}</p>
            <p v-if="formData.board_type === 'OTB'" class="hint-text">
            </p>
            <p v-if="errorMessage" class="error-message" :data-cy="`error-message`">
              {{ errorMessage }}
            </p>
            </div>
  
          <div class="form-actions">
            <button type="submit" class="submit-button" :disabled="isSubmitting">
              {{ isSubmitting ? 'Creating Tournament...' : 'Create Tournament' }}
              <span class="button-icon" v-if="!isSubmitting"></span>
            </button>
            <RouterLink to="/" class="cancel-button">Cancel</RouterLink>
          </div>
        </form>
      </section>
    </div>
  </template>
  
<script setup>
  import { ref, computed } from 'vue';
  import { useRouter } from 'vue-router';
  import api from '@/utils/api';
  const isSubmitting = ref(false);
  const errorMessage = ref('');
  const router = useRouter();

   // Métodos de clasificación disponibles
   const availableRankingMethods = [
    { value: 'BU', label: 'Buchholz (BU)' },
    { value: 'BC', label: 'Buchholz cut 1 (BC)' },
    { value: 'BA', label: 'Buchholz average (BA)' },
    { value: 'SB', label: 'Someborn-Berger (SB)' },
    { value: 'WI', label: 'Number of wins (WI)' },
    { value: 'BT', label: 'Number of times played as Black (BT)' },
  ];

  const getMethodLabel = (value) => {
  const method = availableRankingMethods.find(m => m.value === value);
  return method ? method.label : value;
};

  // Funcion para indicar el cvs
  const playerPlaceholder = computed(() => {
    return formData.value.board_type === 'LIC'
      ? 'lichess_username\nusername1\nusername2\nusername3'
      : 'name, gmail\nName1 Surname1, username1@email.com\nName2 Surname2, username2@email.com';
  });

  const formatHint = computed(() => {
    return formData.value.board_type === 'LIC'
      ? 'Enter your Lichess usernames, one per line'
      : 'Enter player names and emails, one per line';
  });


 // Formulario de creación de torneo
  const formData = ref({
    name: '',
    players : '',
    only_administrative: false,
    rankingList: [],
    tournament_type: '',
    tournament_speed: '',
    board_type: '',
    win_points: 1.0,
    draw_points: 0.5,
    lose_points: 0.0,
  });

// Funcion para subir un torneo
  const handleSubmit = async () => {
  isSubmitting.value = true;
  errorMessage.value = '';
  try {
    const playersLines = formData.value.players
      .split('\n')
      .map(line => line.trim())
      .filter(line => line.length > 0);

    let playersString = '';

    if (formData.value.board_type === 'LIC') {
      playersString = playersLines.join('\n');
    } else {
      playersString =playersLines.join('\n');
    }

    const tournamentData = {
      name: formData.value.name,
      only_administrative: formData.value.only_administrative,
      rankingList: formData.value.rankingList,
      tournament_type: formData.value.tournament_type,
      tournament_speed: formData.value.tournament_speed,
      board_type: formData.value.board_type,
      win_points: parseFloat(formData.value.win_points),
      draw_points: parseFloat(formData.value.draw_points),
      lose_points: parseFloat(formData.value.lose_points),
      players: playersString,
    };

    const response = await api.post('/v1/tournament_create/', tournamentData);
    const tournamentId = response.data.id;

    try {
      await api.post('/v1/create_round/', {
        tournament_id: tournamentId
      });
    } catch (err) {
      console.error("Error creating rounds:", err);
      try {
        await api.delete(`/v1/tournaments/${tournamentId}/`);
      } catch (deleteErr) {
        console.error("Error eliminando torneo:", deleteErr);
      }
      alert("Failed creating rounds. Please fix the data and try again.");
      return;
    }

    alert('Tournament created successfully!');
    router.push(`/tournamentdetail/${tournamentId}/`);
  } catch (error) {
    console.error('Error:', error);
    errorMessage.value = `Error: ${error.response?.data?.detail || error.message}`;
    alert(errorMessage.value);
  } finally {
    isSubmitting.value = false;
  }
};

  </script>

  <style scoped>
  .create-tournament-page {
    max-width: 800px;
    margin: 0 auto;
    padding: 2rem 1rem;
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
  }
  
  .header-container {
    text-align: center;
    margin-bottom: 2rem;
  }
  
  .header-container h1 {
    font-size: 2.5rem;
    color: #1d1e1f;
    margin-bottom: 0.5rem;
  }
  
  .subtitle {
    font-size: 1.1rem;
    color: #7f8c8d;
  }
  
  .form-card {
    background: white;
    border-radius: 10px;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
    padding: 1.5rem;
    margin-bottom: 1.5rem;
  }
  
  .form-title {
    font-size: 1.5rem;
    color: #1d1e1f;
    margin-bottom: 1.5rem;
    padding-bottom: 0.5rem;
    border-bottom: 1px solid #ecf0f1;
  }
  
  .section-title {
    font-size: 1.2rem;
    color: #1d1e1f;
    margin-bottom: 0.5rem;
  }
  
  .section-description {
    color: #7f8c8d;
    font-size: 0.9rem;
    margin-bottom: 1rem;
  }
  
  .form-group {
    margin-bottom: 1.5rem;
  }
  
  .form-group label {
    display: block;
    margin-bottom: 0.5rem;
    font-weight: 600;
    color: #1d1e1f;
  }
  
  .form-input, .form-select {
    width: 100%;
    padding: 0.75rem;
    border: 1px solid #ddd;
    border-radius: 6px;
    font-size: 1rem;
    transition: border-color 0.3s;
  }
  
  .form-input:focus, .form-select:focus {
    border-color: #0d5233;
    outline: none;
    box-shadow: 0 0 0 2px rgba(41, 115, 44, 0.2);
  }
  
  .hint-text {
    font-size: 0.85rem;
    color: #95a5a6;
    margin-top: 0.5rem;
  }


  .selected-order {
  margin-top: 1.5rem;
  border-top: 1px solid #eee;
  padding-top: 1rem;
}

.order-title {
  font-size: 1rem;
  color: #1d1e1f;
  margin-bottom: 0.5rem;
}

.order-list {
  padding-left: 1.5rem;
  color: #1d1e1f;
}

.order-list li {
  margin-bottom: 0.3rem;
}
  
  .points-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 1rem;
  }
  
  .points-item {
    background: #2780582f;
    padding: 1rem;
    border-radius: 6px;
    text-align: center;
  }
  
  .points-item label {
    display: block;
    margin-bottom: 0.5rem;
    font-weight: 600;
    color: #1d1e1f;
  }
  
  .points-input-container {
    position: relative;
  }
  
  .points-input {
    width: 100%;
    padding: 0.5rem;
    text-align: center;
    border: 1px solid #ddd;
    border-radius: 4px;
    font-size: 1rem;
  }
  
  .points-suffix {
    position: absolute;
    right: 10px;
    top: 50%;
    transform: translateY(-50%);
    color: #95a5a6;
    font-size: 0.9rem;
  }
  
  .ranking-methods {
    display: grid;
    grid-template-columns: 1fr;
    gap: 0.75rem;
  }
  
  .ranking-method {
    display: flex;
    align-items: center;
  }
  
  .ranking-checkbox {
    position: absolute;
    opacity: 0;
  }
  
  .ranking-label {
    display: flex;
    align-items: center;
    cursor: pointer;
    width: 100%;
    padding: 0.5rem;
    border-radius: 4px;
    transition: background 0.2s;
  }
  
  .ranking-label:hover {
    background: #2780582f;
  }
  
  .checkbox-custom {
    width: 18px;
    height: 18px;
    border: 2px solid #0d5233;
    border-radius: 4px;
    margin-right: 0.75rem;
    position: relative;
    transition: all 0.2s;
  }
  
  .ranking-checkbox:checked + .ranking-label .checkbox-custom {
    background: #0d5233;
  }
  
  .ranking-checkbox:checked + .ranking-label .checkbox-custom::after {
    content: '✓';
    position: absolute;
    color: white;
    font-size: 12px;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
  }
  
  .method-name {
    font-size: 0.95rem;
  }
  
  .lichess-verification {
    display: flex;
    gap: 0.5rem;
  }


  .hint-text {
  font-size: 0.85rem;
  color: #666;
  margin-top: 0.5rem;
}
  
.verify-button {
    padding: 0 1rem;
    background: #0d5233;
    color: white;
    border: none;
    border-radius: 6px;
    font-weight: 600;
    cursor: pointer;
    transition: background 0.2s;
    white-space: nowrap;
  }
  
  .verify-button:hover {
    background: #27805898;
  }
  
  .verify-button:disabled {
    background: #95a5a6;
    cursor: not-allowed;
  }
  
  .verification-status {
    margin-top: 0.5rem;
    font-size: 0.9rem;
    padding: 0.5rem;
    border-radius: 4px;
  }
  
  .verification-status.success {
    background: #e8f8f0;
    color: #0d5233;
  }
  
  .verification-status.error {
    background: #fdedee;
    color: #e74c3c;
  }
  
  .form-actions {
    display: flex;
    justify-content: flex-end;
    gap: 1rem;
    margin-top: 1.5rem;
  }
  
  .submit-button {
    padding: 0.75rem 1.5rem;
    background: #0d5233;
    color: white;
    border: none;
    border-radius: 6px;
    font-weight: 600;
    font-size: 1rem;
    cursor: pointer;
    transition: background 0.2s;
    display: flex;
    align-items: center;
    gap: 0.5rem;
  }
  
  .submit-button:hover {
    background: #27805898;
  }
  
  .submit-button:disabled {
    background: #95a5a6;
    cursor: not-allowed;
  }
  
  .button-icon {
    font-size: 1.1rem;
  }
  
  .cancel-button {
    padding: 0.75rem 1.5rem;
    background: white;
    color: #e74c3c;
    border: 1px solid #e74c3c;
    border-radius: 6px;
    font-weight: 600;
    font-size: 1rem;
    cursor: pointer;
    transition: all 0.2s;
    text-decoration: none;
    text-align: center;
  }
  
  .cancel-button:hover {
    background: #fdedee;
  }

  .checkbox-container {
  display: flex;
  align-items: center;
  margin-bottom: 0.3rem;
}

.simple-checkbox {
  width: 16px;
  height: 16px;
  margin-right: 8px;
  cursor: pointer;
}

.checkbox-label {
  font-weight: normal;
  color: #1d1e1f;
  cursor: pointer;
  user-select: none;
}

.hint-text {
  font-size: 0.85rem;
  color: #95a5a6;
  margin-left: 24px;
  margin-top: 0.3rem;
}
  
  
  @media (max-width: 600px) {
    .points-grid {
      grid-template-columns: 1fr;
    }
    
    .form-actions {
      flex-direction: column;
    }
    
    .submit-button, .cancel-button {
      width: 100%;
    }


  }
  </style>