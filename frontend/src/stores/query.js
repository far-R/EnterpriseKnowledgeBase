import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useQueryStore = defineStore('query', () => {
  // 从 localStorage 恢复状态
  const loadFromStorage = () => {
    try {
      const saved = localStorage.getItem('query-chat-state')
      return saved ? JSON.parse(saved) : null
    } catch {
      return null
    }
  }

  const savedState = loadFromStorage()

  const messages = ref(savedState?.messages || [
    {
      role: 'assistant',
      content: '您好！我是企业知识库智能助手。请提出您的问题，我将基于知识库中的文档为您解答。',
    },
  ])
  const sources = ref(savedState?.sources || [])
  const similarQuestions = ref(savedState?.similarQuestions || [])
  const sessionId = ref(savedState?.sessionId || '')

  // 保存到 localStorage
  function saveToStorage() {
    try {
      localStorage.setItem(
        'query-chat-state',
        JSON.stringify({
          messages: messages.value,
          sources: sources.value,
          similarQuestions: similarQuestions.value,
          sessionId: sessionId.value,
        })
      )
    } catch (e) {
      console.error('保存对话状态失败:', e)
    }
  }

  // 添加消息
  function addMessage(role, content) {
    messages.value.push({ role, content })
    saveToStorage()
  }

  // 更新来源和相似问题
  function updateContext(newSources, newSimilarQuestions, newSessionId) {
    sources.value = newSources || []
    similarQuestions.value = newSimilarQuestions || []
    if (newSessionId) sessionId.value = newSessionId
    saveToStorage()
  }

  // 清空对话
  function clearChat() {
    messages.value = [
      { role: 'assistant', content: '对话已清空，请提出新的问题。' },
    ]
    sources.value = []
    similarQuestions.value = []
    sessionId.value = ''
    saveToStorage()
  }

  return {
    messages,
    sources,
    similarQuestions,
    sessionId,
    addMessage,
    updateContext,
    clearChat,
  }
})
