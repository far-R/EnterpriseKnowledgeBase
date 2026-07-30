<template>
  <div class="chat-shell">
    <!-- 顶部条 -->
    <div class="chat-topbar">
      <div class="chat-avatar assistant" style="width: 34px; height: 34px">
        <el-icon :size="17"><MagicStick /></el-icon>
      </div>
      <div>
        <div class="chat-title">智能问答</div>
        <div class="chat-sub">基于企业知识库检索增强生成</div>
      </div>
      <el-button
        text
        :icon="Refresh"
        style="margin-left: auto"
        :disabled="messages.length === 0"
        @click="clearMessages"
      >
        清空
      </el-button>
    </div>

    <!-- 消息区 -->
    <div class="chat-messages" ref="messagesRef">
      <div v-if="messages.length === 0 && !loading" class="chat-empty">
        <div class="empty-icon">
          <el-icon><MagicStick /></el-icon>
        </div>
        <div class="empty-title">有什么可以帮你？</div>
        <div class="empty-desc">
          提出关于企业内部文档的问题，我会检索知识库并给出带来源的回答。
        </div>
      </div>

      <ChatMessage
        v-for="(msg, i) in messages"
        :key="i"
        :content="msg.content"
        :role="msg.role"
      />
      <ChatMessage v-if="loading" role="assistant" :loading="true" />

      <!-- 溯源与相关问题跟随在对话流末尾 -->
      <div v-if="!loading && sources.length > 0" class="chat-extra">
        <el-collapse v-model="sourceCollapseActive">
          <el-collapse-item name="sources">
            <template #title>
              <span class="collapse-title">
                <el-icon :size="14"><Files /></el-icon>
                参考文档 {{ sources.length }}
              </span>
            </template>
            <div class="source-list">
              <SourceCard v-for="(source, i) in sources" :key="i" :source="source" />
            </div>
          </el-collapse-item>
        </el-collapse>

        <SimilarQuestions
          v-if="similarQuestions.length > 0"
          :questions="similarQuestions"
          @select="handleSelectQuestion"
        />
      </div>
    </div>

    <!-- 输入区 -->
    <div class="chat-input-area">
      <div class="chat-input-row">
        <el-input
          v-model="question"
          class="chat-field"
          type="textarea"
          :autosize="{ minRows: 1, maxRows: 5 }"
          placeholder="输入你的问题…"
          :disabled="loading"
          @keydown.enter.exact.prevent="handleSend"
        />
        <button
          class="chat-send-btn"
          :disabled="loading || !question.trim()"
          :title="loading ? '思考中' : '发送'"
          @click="handleSend"
        >
          <el-icon v-if="loading" class="is-loading"><Loading /></el-icon>
          <el-icon v-else><ArrowUpBold /></el-icon>
        </button>
      </div>
      <div class="chat-input-hint">Enter 发送 · Shift + Enter 换行</div>
    </div>
  </div>
</template>

<script setup>
import { ref, nextTick } from 'vue'
import { storeToRefs } from 'pinia'
import {
  Refresh,
  MagicStick,
  Files,
  Loading,
  ArrowUpBold,
} from '@element-plus/icons-vue'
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

  // 先取历史，避免把当前提问重复带入 history
  const history = messages.value.map((m) => ({ role: m.role, content: m.content }))

  queryStore.addMessage('user', q)
  question.value = ''
  loading.value = true
  sourceCollapseActive.value = [] // 重置为折叠状态
  scrollToBottom()

  try {
    const res = await chatConversation({
      question: q,
      session_id: sessionId.value,
      history,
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

<style scoped>
.chat-extra {
  margin-top: 4px;
  padding: 4px 14px 8px 46px;
}

.collapse-title {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: var(--fs-subhead);
  font-weight: var(--fw-medium);
  color: var(--label-secondary);
}

.source-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

@media (max-width: 700px) {
  .chat-extra {
    padding-left: 14px;
  }
}
</style>
