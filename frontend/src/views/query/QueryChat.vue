<template>
  <div class="page-container">
    <div class="page-header">
      <h2>智能问答</h2>
      <el-button :icon="Refresh" @click="clearMessages">清空对话</el-button>
    </div>

    <div class="chat-container">
      <div class="chat-messages" ref="messagesRef">
        <ChatMessage
          v-for="(msg, i) in messages"
          :key="i"
          :content="msg.content"
          :role="msg.role"
        />
        <ChatMessage v-if="loading" role="assistant" :loading="true" />
      </div>

      <div class="chat-input-area">
        <el-input
          v-model="question"
          type="textarea"
          :rows="3"
          placeholder="请输入您的问题..."
          @keydown.enter.prevent="handleSend"
          :disabled="loading"
        />
        <div style="display: flex; justify-content: space-between; margin-top: 8px">
          <span style="color: #999; font-size: 12px">按 Enter 发送</span>
          <el-button type="primary" :loading="loading" @click="handleSend">
            {{ loading ? '思考中...' : '发送' }}
          </el-button>
        </div>
      </div>

      <!-- 溯源信息 -->
      <div v-if="sources.length > 0" style="margin-top: 16px">
        <h4 style="margin: 0 0 8px; color: var(--text-secondary)">参考文档：</h4>
        <SourceCard
          v-for="(source, i) in sources"
          :key="i"
          :source="source"
          style="margin-bottom: 8px"
        />
      </div>

      <!-- 相似问题 -->
      <SimilarQuestions
        v-if="similarQuestions.length > 0"
        :questions="similarQuestions"
        @select="handleSelectQuestion"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, nextTick, onMounted } from 'vue'
import { Refresh } from '@element-plus/icons-vue'
import { chatConversation } from '@/api/query'
import ChatMessage from '@/components/query/ChatMessage.vue'
import SourceCard from '@/components/query/SourceCard.vue'
import SimilarQuestions from '@/components/query/SimilarQuestions.vue'

const messages = ref([])
const question = ref('')
const loading = ref(false)
const sources = ref([])
const similarQuestions = ref([])
const messagesRef = ref(null)
const sessionId = ref('')

onMounted(() => {
  // 添加欢迎消息
  messages.value.push({
    role: 'assistant',
    content: '您好！我是企业知识库智能助手。请提出您的问题，我将基于知识库中的文档为您解答。',
  })
})

async function handleSend() {
  const q = question.value.trim()
  if (!q || loading.value) return

  messages.value.push({ role: 'user', content: q })
  question.value = ''
  loading.value = true
  sources.value = []
  similarQuestions.value = []

  try {
    const res = await chatConversation({
      question: q,
      session_id: sessionId.value,
      history: messages.value.map((m) => ({
        role: m.role,
        content: m.content,
      })),
    })

    messages.value.push({ role: 'assistant', content: res.answer })
    sources.value = res.sources || []
    similarQuestions.value = res.similar_questions || []
    sessionId.value = res.session_id || ''
  } catch (err) {
    messages.value.push({
      role: 'assistant',
      content: '抱歉，回答时出现错误，请稍后重试。',
    })
  } finally {
    loading.value = false
    scrollToBottom()
  }
}

function clearMessages() {
  messages.value = [
    { role: 'assistant', content: '对话已清空，请提出新的问题。' },
  ]
  sources.value = []
  similarQuestions.value = []
  sessionId.value = ''
}

function handleSelectQuestion(q) {
  question.value = q
  handleSend()
}

function scrollToBottom() {
  nextTick(() => {
    if (messagesRef.value) {
      messagesRef.value.scrollTop = messagesRef.value.scrollHeight
    }
  })
}
</script>
