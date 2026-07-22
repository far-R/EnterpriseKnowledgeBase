import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useKnowledgeStore = defineStore('knowledge', () => {
  const kbList = ref([
    { id: 'default', name: '默认知识库', description: '系统默认知识库', docCount: 0 },
  ])
  const currentKb = ref(null)

  function setCurrentKb(kb) {
    currentKb.value = kb
  }

  return { kbList, currentKb, setCurrentKb }
})
