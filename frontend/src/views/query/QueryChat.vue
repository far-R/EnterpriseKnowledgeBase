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

      <!-- 自动模式下展示 Router 的选库结果 -->
      <div v-if="!loading && routingTip" class="routing-tip">
        <el-icon :size="13"><Guide /></el-icon>
        <span>{{ routingTip }}</span>
      </div>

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
      <div class="kb-scope-row">
        <el-icon :size="14" class="kb-scope-icon"><Collection /></el-icon>
        <span class="kb-scope-label">检索范围</span>
        <el-radio-group v-model="kbMode" size="small" :disabled="loading">
          <el-radio-button value="all">全部</el-radio-button>
          <el-radio-button value="auto">自动</el-radio-button>
          <el-radio-button value="manual">指定</el-radio-button>
        </el-radio-group>

        <el-tree-select
          v-if="kbMode === 'manual'"
          v-model="selectedCategories"
          :data="categoryTree"
          :props="treeProps"
          node-key="id"
          multiple
          show-checkbox
          check-strictly
          collapse-tags
          collapse-tags-tooltip
          :max-collapse-tags="2"
          clearable
          size="small"
          placeholder="选择知识库（选父分类含全部子分类）"
          class="kb-scope-select"
          :disabled="loading"
        />
        <span v-else-if="kbMode === 'auto'" class="kb-scope-hint">
          由 AI 分析问题后自动选择知识库
        </span>
      </div>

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
import { ref, computed, onMounted, nextTick } from 'vue'
import { storeToRefs } from 'pinia'
import {
  Refresh,
  MagicStick,
  Files,
  Loading,
  ArrowUpBold,
  Collection,
  Guide,
} from '@element-plus/icons-vue'
import { chatConversation } from '@/api/query'
import { getCategories } from '@/api/document'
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

// 检索范围：all=全部 / auto=Router 自动 / manual=手动指定
const kbMode = ref('all')
const selectedCategories = ref([])
const categoryTree = ref([])
const routing = ref(null)

const treeProps = { label: 'name', children: 'children' }

// check-strictly 下父子不联动，因为后端会自行把父分类展开成整个子树，
// 前端再勾上所有子节点只会让已选项看起来很冗长
const routingTip = computed(() => {
  const r = routing.value
  if (!r || r.mode !== 'auto') return ''
  return r.reason || ''
})

onMounted(async () => {
  try {
    categoryTree.value = await getCategories()
  } catch (err) {
    categoryTree.value = []
  }
})

async function handleSend() {
  const q = question.value.trim()
  if (!q || loading.value) return

  // 先取历史，避免把当前提问重复带入 history
  const history = messages.value.map((m) => ({ role: m.role, content: m.content }))

  queryStore.addMessage('user', q)
  question.value = ''
  loading.value = true
  sourceCollapseActive.value = [] // 重置为折叠状态
  routing.value = null
  scrollToBottom()

  try {
    const res = await chatConversation({
      question: q,
      session_id: sessionId.value,
      history,
      kb_mode: kbMode.value,
      category_ids: kbMode.value === 'manual' ? selectedCategories.value : null,
    })

    queryStore.addMessage('assistant', res.answer)
    queryStore.updateContext(res.sources, res.similar_questions, res.session_id)
    routing.value = res.routing || null
  } catch (err) {
    queryStore.addMessage('assistant', '抱歉，回答时出现错误，请稍后重试。')
  } finally {
    loading.value = false
    scrollToBottom()
  }
}

function clearMessages() {
  queryStore.clearChat()
  routing.value = null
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

/* ---------- 检索范围选择条 ---------- */
.kb-scope-row {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 10px;
  flex-wrap: wrap;
}

.kb-scope-icon {
  color: var(--text-secondary);
}

.kb-scope-label {
  font-size: var(--fs-caption);
  color: var(--text-secondary);
}

.kb-scope-select {
  flex: 1;
  min-width: 200px;
  max-width: 420px;
}

.kb-scope-hint {
  font-size: var(--fs-caption);
  color: var(--text-secondary);
}

/* ---------- 自动路由提示 ---------- */
.routing-tip {
  display: flex;
  align-items: flex-start;
  gap: 6px;
  margin: 2px 14px 0 46px;
  padding: 7px 11px;
  border-radius: var(--r-md);
  background: var(--fill-quaternary);
  color: var(--text-secondary);
  font-size: var(--fs-caption);
  line-height: 1.5;
}

.routing-tip .el-icon {
  margin-top: 2px;
  flex-shrink: 0;
  color: var(--text-secondary);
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
