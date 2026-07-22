<template>
  <div v-if="questions.length > 0" class="similar-questions">
    <div class="similar-title">相关问题：</div>
    <div v-for="(q, i) in questions" :key="i" class="similar-item" @click="$emit('select', q)">
      <el-icon><QuestionFilled /></el-icon>
      <span>{{ q }}</span>
    </div>
  </div>
</template>

<script setup>
import { QuestionFilled } from '@element-plus/icons-vue'

defineProps({
  questions: { type: Array, default: () => [] },
})
defineEmits(['select'])
</script>

<style scoped>
.similar-questions {
  margin-top: 16px;
  padding: 12px;
  background: #f9f9f9;
  border-radius: 8px;
}
.similar-title {
  font-size: 13px;
  font-weight: 600;
  color: var(--text-secondary);
  margin-bottom: 8px;
}
.similar-item {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 0;
  cursor: pointer;
  color: var(--primary-color);
  font-size: 13px;
}
.similar-item:hover {
  text-decoration: underline;
}
</style>
