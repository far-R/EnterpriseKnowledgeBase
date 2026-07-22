import { defineStore } from 'pinia'
import { ref } from 'vue'
import { getDocuments, getCategories } from '@/api/document'

export const useDocumentStore = defineStore('document', () => {
  const documentList = ref([])
  const total = ref(0)
  const categories = ref([])
  const currentDoc = ref(null)
  const loading = ref(false)

  async function fetchDocuments(params = {}) {
    loading.value = true
    try {
      const res = await getDocuments(params)
      documentList.value = res.items || []
      total.value = res.total || 0
      return res
    } finally {
      loading.value = false
    }
  }

  async function fetchCategories() {
    try {
      const res = await getCategories()
      categories.value = res || []
    } catch {
      categories.value = []
    }
  }

  return { documentList, total, categories, currentDoc, loading, fetchDocuments, fetchCategories }
})
