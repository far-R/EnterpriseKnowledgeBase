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
        <el-collapse v-model="sourceCollapseActive">
          <el-collapse-item name="sources">
            <template #title>
              <span style="color: var(--text-secondary); font-weight: 500">
                参考文档 ({{ sources.length }})
              </span>
            </template>
            <SourceCard
              v-for="(source, i) in sources"
              :key="i"
              :source="source"
              style="margin-bottom: 8px"
            />
          </el-collapse-item>
        </el-collapse>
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
import { ref, nextTick } from 'vue'
import { storeToRefs } from 'pinia'
import { Refresh } from '@element-plus/icons-vue'
import { chatConversation } from '@/api/query'
import { useQueryStore } from '@/stores/query'
import ChatMessage from '@/components/query/ChatMessage.vue'
import SourceCard from '@/components/query/SourceCard.vue'
import SimilarQuestions from '@/components/query/SimilarQuestions.vue'

const queryStore = useQueryStore()
// 使用 storeToRefs 保持响应式
const { messages, sources, similarQuestions, sessionId } = storeToRefs(queryStore)

const question = ref('')
const loading = ref(false)
const messagesRef = ref(null)
const sourceCollapseActive = ref([]) // 默认折叠（空数组表示所有项都折叠）

async function handleSend() {
  const q = question.value.trim()
  if (!q || loading.value) return

  queryStore.addMessage('user', q)
  question.value = ''
  loading.value = true
  sourceCollapseActive.value = [] // 重置为折叠状态

  try {
    const res = await chatConversation({
      question: q,
      session_id: sessionId.value,
      history: messages.value.map((m) => ({
        role: m.role,
        content: m.content,
      })),
    })

    queryStore.addMessage('assistant', res.answer)
    queryStore.updateContext(res.sources, res.similar_questions, res.session_id)
  } catch (err) {
    queryStore.addMessage('assistant', '抱歉，回答时出现错误，请稍后重试。')
  } finally {
    loading.value = false
    scrollToBottom()
  }
}

function clearMessages() {
  queryStore.clearChat()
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
