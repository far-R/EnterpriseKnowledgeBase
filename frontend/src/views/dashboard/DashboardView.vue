<template>
  <div>
    <div class="page-header">
      <div>
        <h1 class="page-title">系统概览</h1>
        <p class="page-subtitle">{{ greeting }}，{{ authStore.user?.display_name || '用户' }}</p>
      </div>
    </div>

    <!-- 统计 Widget -->
    <div class="stat-cards">
      <div v-for="s in visibleStats" :key="s.key" class="stat-card">
        <div class="tile" :style="{ background: s.gradient }">
          <el-icon><component :is="s.icon" /></el-icon>
        </div>
        <div class="label">{{ s.label }}</div>
        <div class="value">{{ formatNum(stats[s.key]) }}</div>
        <div class="caption">{{ s.caption }}</div>
      </div>
    </div>

    <div class="dash-grid">
      <!-- 最近上传 -->
      <section class="inset-group">
        <div class="inset-group-header">
          <span>最近上传</span>
          <el-button text type="primary" size="small" @click="$router.push('/documents')">
            全部文档
          </el-button>
        </div>
        <div class="group-body">
          <el-table :data="recentDocs" style="width: 100%" v-loading="loading">
            <el-table-column prop="original_name" label="文件名" min-width="180" show-overflow-tooltip />
            <el-table-column prop="file_type" label="类型" width="86">
              <template #default="{ row }">
                <el-tag :type="tagType(row.file_type)" size="small">
                  {{ (row.file_type || '').toUpperCase() }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="created_at" label="上传时间" width="170" />
            <template #empty>
              <div class="table-empty">暂无文档，先上传一份试试</div>
            </template>
          </el-table>
        </div>
      </section>

      <!-- 快捷操作 -->
      <section class="inset-group">
        <div class="inset-group-header">快捷操作</div>
        <div class="group-body">
          <div class="tile-grid">
            <button
              v-for="a in actions"
              :key="a.path"
              class="action-tile"
              @click="$router.push(a.path)"
            >
              <div class="tile" :style="{ background: a.gradient }">
                <el-icon><component :is="a.icon" /></el-icon>
              </div>
              <div>
                <div class="tile-title">{{ a.title }}</div>
                <div class="tile-desc">{{ a.desc }}</div>
              </div>
            </button>
          </div>
        </div>
      </section>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { getDocuments } from '@/api/document'
import { getUsers } from '@/api/user'
import { getIndexStatus } from '@/api/indexApi'
import { getQueryStats } from '@/api/log'
import { useAuthStore } from '@/stores/auth'
import {
  Upload,
  ChatDotRound,
  Search,
  Files,
  Grid,
  ChatLineSquare,
  UserFilled,
  Collection,
} from '@element-plus/icons-vue'

const authStore = useAuthStore()

const stats = ref({
  totalDocs: 0,
  totalChunks: 0,
  totalQueries: 0,
  totalUsers: 0,
})
const recentDocs = ref([])
const loading = ref(false)

// adminOnly 的指标普通员工无权访问对应接口，直接不展示
const statItems = [
  {
    key: 'totalDocs',
    label: '文档总数',
    caption: '已纳入知识库',
    icon: Files,
    gradient: 'linear-gradient(135deg, #4da2ff, #007aff)',
  },
  {
    key: 'totalChunks',
    label: '索引切片',
    caption: '可被检索的片段',
    icon: Grid,
    gradient: 'linear-gradient(135deg, #5cd478, #34c759)',
    adminOnly: true,
  },
  {
    key: 'totalQueries',
    label: '问答次数',
    caption: '累计提问',
    icon: ChatLineSquare,
    gradient: 'linear-gradient(135deg, #ffab33, #ff9500)',
    adminOnly: true,
  },
  {
    key: 'totalUsers',
    label: '用户数',
    caption: '系统成员',
    icon: UserFilled,
    gradient: 'linear-gradient(135deg, #c07ce8, #af52de)',
    adminOnly: true,
  },
]

const visibleStats = computed(() =>
  statItems.filter((s) => !s.adminOnly || authStore.isAdmin),
)

const actions = [
  {
    path: '/documents/upload',
    title: '上传文档',
    desc: '扩充知识库',
    icon: Upload,
    gradient: 'linear-gradient(135deg, #4da2ff, #007aff)',
  },
  {
    path: '/query',
    title: '开始问答',
    desc: '智能问答对话',
    icon: ChatDotRound,
    gradient: 'linear-gradient(135deg, #5ac8fa, #5856d6)',
  },
  {
    path: '/search',
    title: '检索知识',
    desc: '混合检索定位',
    icon: Search,
    gradient: 'linear-gradient(135deg, #5cd478, #34c759)',
  },
  {
    path: '/knowledge',
    title: '知识库',
    desc: '分类与目录',
    icon: Collection,
    gradient: 'linear-gradient(135deg, #ffab33, #ff9500)',
  },
]

const greeting = computed(() => {
  const h = new Date().getHours()
  if (h < 6) return '夜深了'
  if (h < 12) return '早上好'
  if (h < 14) return '午安'
  if (h < 18) return '下午好'
  return '晚上好'
})

function formatNum(n) {
  return (n ?? 0).toLocaleString('zh-CN')
}

function tagType(type) {
  const map = { pdf: 'danger', docx: 'primary', doc: 'primary', xlsx: 'success', md: 'warning' }
  return map[type] || 'info'
}

onMounted(async () => {
  loading.value = true

  // 各指标独立取数：单个接口失败不影响其余卡片
  const tasks = [
    getDocuments({ page: 1, page_size: 5 })
      .then((res) => {
        recentDocs.value = (res.items || []).slice(0, 5)
        stats.value.totalDocs = res.total || 0
      })
      .finally(() => {
        loading.value = false
      }),
  ]

  // 索引状态 / 用户数 / 问答统计需要管理权限，普通员工不请求
  if (authStore.isAdmin) {
    tasks.push(
      getIndexStatus().then((res) => {
        stats.value.totalChunks = res.total_chunks || 0
      }),
      getUsers().then((res) => {
        stats.value.totalUsers = (res || []).length
      }),
      getQueryStats().then((res) => {
        stats.value.totalQueries = res.total_queries || 0
      }),
    )
  }

  const results = await Promise.allSettled(tasks)
  results
    .filter((r) => r.status === 'rejected')
    .forEach((r) => console.error('加载仪表盘数据失败:', r.reason))
})
</script>

<style scoped>
.dash-grid {
  display: grid;
  grid-template-columns: 1.5fr 1fr;
  gap: 18px;
  align-items: start;
}

.inset-group-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.group-body {
  padding: 4px 20px 16px;
}

.table-empty {
  padding: 20px 0;
  font-size: var(--fs-callout);
  color: var(--label-tertiary);
}

@media (max-width: 1000px) {
  .dash-grid {
    grid-template-columns: 1fr;
  }
}
</style>
