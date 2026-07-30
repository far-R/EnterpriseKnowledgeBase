<template>
  <el-tag :type="tagType" size="small" effect="plain">
    {{ type?.toUpperCase() || 'FILE' }}
  </el-tag>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  type: { type: String, default: '' },
})

const tagType = computed(() => {
  const map = {
    pdf: 'danger',
    docx: 'primary',
    xlsx: 'success',
    txt: 'info',
    md: 'warning',
    html: '',
  }
  return map[props.type] || 'info'
})
</script>
