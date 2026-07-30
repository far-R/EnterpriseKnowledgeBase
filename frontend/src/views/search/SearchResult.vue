<template>
  <div>
    <div class="page-header">
      <div>
        <h1 class="page-title">检索中心</h1>
        <p class="page-subtitle">在知识库中定位原文片段</p>
      </div>
    </div>

    <!-- 搜索栏 -->
    <section class="inset-group search-panel">
      <div class="search-row">
        <el-input
          v-model="query"
          placeholder="输入关键词或自然语言描述…"
          size="large"
          clearable
          :prefix-icon="SearchIcon"
          @keyup.enter="handleSearch"
        />
        <el-button type="primary" size="large" :loading="searching" @click="handleSearch">
          检索
        </el-button>
      </div>
      <!-- 检索模式：iOS 分段控件 -->
      <el-radio-group v-model="mode" class="mode-seg">
        <el-radio-button value="hybrid">混合检索</el-radio-button>
        <el-radio-button value="semantic">语义检索</el-radio-button>
        <el-radio-button value="keyword">关键词检索</el-radio-button>
      </el-radio-group>
    </section>

    <!-- 结果区 -->
    <div v-if="total > 0" class="result-count">共找到 {{ total }} 条结果</div>

    <div v-if="results.length > 0" class="result-list" v-loading="searching">
      <article v-for="(row, i) in results" :key="i" class="result-card">
        <div class="result-head">
          <el-icon :size="15" color="var(--ios-blue)"><Document /></el-icon>
          <span class="result-name">{{ row.document_name || '未知文档' }}</span>
          <el-tag v-if="row.category" type="info" size="small">{{ row.category }}</el-tag>
          <span class="result-score" :style="{ color: scoreColor(row.score) }">
            {{ (row.score * 100).toFixed(0) }}%
          </span>
        </div>
        <p class="result-text">{{ row.chunk_text }}</p>
      </article>
    </div>

    <section v-else-if="searched && !searching" class="inset-group">
      <el-empty description="未找到相关内容" />
    </section>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { Search as SearchIcon, Document } from '@element-plus/icons-vue'
import request from '@/api/request'

const query = ref('')
const mode = ref('hybrid')
const results = ref([])
const total = ref(0)
const searching = ref(false)
const searched = ref(false)

function scoreColor(score) {
  if (score > 0.8) return 'var(--ios-green)'
  if (score > 0.5) return 'var(--ios-orange)'
  return 'var(--label-tertiary)'
}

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

<style scoped>
.search-panel {
  padding: 18px 20px;
}

.search-row {
  display: flex;
  gap: 10px;
  margin-bottom: 14px;
}

.search-row :deep(.el-input) {
  flex: 1;
}

.result-count {
  margin: 18px 2px 10px;
  font-size: var(--fs-subhead);
  color: var(--label-secondary);
}

.result-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.result-card {
  background: var(--bg-elevated);
  border-radius: var(--r-lg);
  box-shadow: var(--shadow-card);
  padding: 14px 18px;
  transition: transform var(--dur-fast) var(--ease-out-ios),
    box-shadow var(--dur-fast) var(--ease-out-ios);
}

.result-card:hover {
  transform: translateY(-1px);
  box-shadow: var(--shadow-raised);
}

.result-head {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}

.result-name {
  font-size: var(--fs-callout);
  font-weight: var(--fw-semibold);
  color: var(--label-primary);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.result-score {
  margin-left: auto;
  flex-shrink: 0;
  font-size: var(--fs-subhead);
  font-weight: var(--fw-semibold);
  font-variant-numeric: tabular-nums;
}

.result-text {
  margin: 0;
  font-size: var(--fs-subhead);
  line-height: 1.6;
  color: var(--label-secondary);
  display: -webkit-box;
  -webkit-line-clamp: 3;
  line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
</style>
