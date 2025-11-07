<template>
  <div class="accordion-item">
    <div class="accordion-header" @click="isOpen = !isOpen">
      <h3>{{ question }}</h3>
      <span class="arrow">{{ isOpen ? '▼' : '►' }}</span>
    </div>
    <div class="accordion-content" v-show="isOpen">
      <slot />
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue';

defineProps({
  question: String
});

const isOpen = ref(false);
</script>
  <style scoped>
  .accordion-item {
    margin-bottom: 10px;
    border: 1px solid #ddd;
    border-radius: 5px;
  }
  
  .accordion-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 15px;
    background-color: #f8f9fa;
    cursor: pointer;
  }
  
  .accordion-header h3 {
    margin: 0;
  }
  
  .accordion-content {
    padding: 15px;
    border-top: 1px solid #ddd;
  }
  </style>