<template>
  <div class="page-container">
    <div class="page-header">
      <h2>检索中心</h2>
    </div>

    <el-form :inline="true" @submit.prevent="handleSearch">
      <el-form-item style="flex: 1">
        <el-input
          v-model="query"
          placeholder="输入关键词或自然语言描述..."
          size="large"
          clearable
          :prefix-icon="SearchIcon"
        />
      </el-form-item>
      <el-form-item>
        <el-select v-model="mode" style="width: 140px">
          <el-option label="混合检索" value="hybrid" />
          <el-option label="语义检索" value="semantic" />
          <el-option label="关键词检索" value="keyword" />
        </el-select>
      </el-form-item>
      <el-form-item>
        <el-button type="primary" size="large" @click="handleSearch" :icon="SearchIcon">检索</el-button>
      </el-form-item>
    </el-form>

    <div v-if="total > 0" style="margin-bottom: 12px; color: var(--text-secondary)">
      共找到 {{ total }} 条结果
    </div>

    <el-table v-if="results.length > 0" :data="results" stripe v-loading="searching">
      <el-table-column label="相关度" width="80" align="center">
        <template #default="{ row }">
          <el-tag :type="row.score > 0.8 ? 'success' : row.score > 0.5 ? 'warning' : 'info'" size="small">
            {{ (row.score * 100).toFixed(0) }}%
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="document_name" label="文档名" min-width="200" />
      <el-table-column label="内容片段" min-width="400">
        <template #default="{ row }">
          <div style="font-size: 13px; color: var(--text-regular); line-height: 1.5">
            {{ row.chunk_text?.length > 200 ? row.chunk_text.slice(0, 200) + '...' : row.chunk_text }}
          </div>
        </template>
      </el-table-column>
      <el-table-column prop="category" label="分类" width="100" />
    </el-table>
    <el-empty v-else-if="searched && !searching" description="未找到相关内容" />
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { Search as SearchIcon } from '@element-plus/icons-vue'
import request from '@/api/request'

const query = ref('')
const mode = ref('hybrid')
const results = ref([])
const total = ref(0)
const searching = ref(false)
const searched = ref(false)

async function handleSearch() {
  if (!query.value.trim()) return
  searching.value = true
  searched.value = true
  try {
    const res = await request.get('/search', {
      params: { q: query.value, mode: mode.value },
    })
    results.value = res.items || []
    total.value = res.total || 0
  } catch (e) {
    console.error('检索失败:', e)
    results.value = []
    total.value = 0
  } finally {
    searching.value = false
  }
}
</script>
