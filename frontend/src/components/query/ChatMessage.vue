<template>
  <div class="chat-message" :class="role">
    <div class="chat-avatar" :class="role">
      <el-icon v-if="role === 'assistant'" :size="15"><MagicStick /></el-icon>
      <el-icon v-else :size="15"><User /></el-icon>
    </div>
    <div class="chat-bubble" :class="role">
      <div v-if="role === 'assistant' && loading" class="typing-dots">
        <i></i><i></i><i></i>
      </div>
      <div v-else v-html="renderedContent"></div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import MarkdownIt from 'markdown-it'
import { MagicStick, User } from '@element-plus/icons-vue'

const props = defineProps({
  content: { type: String, default: '' },
  role: { type: String, default: 'user' },
  loading: { type: Boolean, default: false },
})

const md = new MarkdownIt({ html: false, linkify: true, breaks: true })

const renderedContent = computed(() => {
  if (!props.content) return ''
  return md.render(props.content)
})
</script>
