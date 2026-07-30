<template>
  <div v-if="questions.length > 0" class="similar-questions">
    <div class="sq-label">相关问题</div>
    <div class="sq-list">
      <button
        v-for="(q, i) in questions"
        :key="i"
        class="sq-chip"
        @click="$emit('select', q)"
      >
        {{ q }}
      </button>
    </div>
  </div>
</template>

<script setup>
defineProps({
  questions: { type: Array, default: () => [] },
})
defineEmits(['select'])
</script>
