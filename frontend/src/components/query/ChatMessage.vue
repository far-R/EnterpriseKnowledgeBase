<template>
  <div class="chat-message" :class="role">
    <div class="chat-avatar" :class="role">
      <el-icon v-if="role === 'assistant'"><Promotion /></el-icon>
      <el-icon v-else><User /></el-icon>
    </div>
    <div class="chat-bubble" :class="role">
      <div v-if="role === 'assistant' && loading" class="loading-dots">
        <span>.</span><span>.</span><span>.</span>
      </div>
      <div v-else v-html="renderedContent"></div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import MarkdownIt from 'markdown-it'
import { Promotion } from '@element-plus/icons-vue'

const props = defineProps({
  content: { type: String, default: '' },
  role: { type: String, default: 'user' },
  loading: { type: Boolean, default: false },
})

const md = new MarkdownIt({ html: false })

const renderedContent = computed(() => {
  if (!props.content) return ''
  return md.render(props.content)
})
</script>

<style scoped>
.loading-dots span {
  animation: blink 1.4s infinite both;
  font-size: 24px;
  line-height: 1;
}
.loading-dots span:nth-child(2) { animation-delay: 0.2s; }
.loading-dots span:nth-child(3) { animation-delay: 0.4s; }
@keyframes blink {
  0% { opacity: 0.2; }
  20% { opacity: 1; }
  100% { opacity: 0.2; }
}
</style>
