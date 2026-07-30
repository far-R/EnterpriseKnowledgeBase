<template>
  <div class="source-card" @click="handleClick">
    <div class="source-head">
      <el-icon :size="14" color="var(--ios-blue)"><Document /></el-icon>
      <span class="source-title">{{ source.document_name || '未知文档' }}</span>
      <span class="source-score">{{ scorePercent }}%</span>
    </div>
    <div class="source-text">{{ source.chunk_text || '' }}</div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { Document } from '@element-plus/icons-vue'

const props = defineProps({
  source: { type: Object, default: () => ({}) },
})

const emit = defineEmits(['click'])

const scorePercent = computed(() => ((props.source.score || 0) * 100).toFixed(0))

function handleClick() {
  if (props.source.document_id) {
    emit('click', props.source)
  }
}
</script>
