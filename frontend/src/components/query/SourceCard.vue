<template>
  <div class="source-card" @click="handleClick">
    <div class="source-title">
      <el-icon style="vertical-align: middle"><Document /></el-icon>
      {{ source.document_name || '未知文档' }}
      <el-tag size="small" type="info" style="margin-left: 8px">
        相似度: {{ (source.score * 100).toFixed(0) }}%
      </el-tag>
    </div>
    <div class="source-text">{{ source.chunk_text || '' }}</div>
  </div>
</template>

<script setup>
import { Document } from '@element-plus/icons-vue'

const props = defineProps({
  source: { type: Object, default: () => ({}) },
})

const emit = defineEmits(['click'])

function handleClick() {
  if (props.source.document_id) {
    emit('click', props.source)
  }
}
</script>
