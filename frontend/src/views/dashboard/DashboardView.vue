<template>
  <div>
    <div class="page-header">
      <h2>系统概览</h2>
    </div>

    <div class="stat-cards">
      <div class="stat-card">
        <div class="label">文档总数</div>
        <div class="value">{{ stats.totalDocs }}</div>
      </div>
      <div class="stat-card">
        <div class="label">索引切片数</div>
        <div class="value">{{ stats.totalChunks }}</div>
      </div>
      <div class="stat-card">
        <div class="label">问答次数</div>
        <div class="value">{{ stats.totalQueries }}</div>
      </div>
      <div class="stat-card">
        <div class="label">用户数</div>
        <div class="value">{{ stats.totalUsers }}</div>
      </div>
    </div>

    <el-row :gutter="16">
      <el-col :span="12">
        <div class="page-container">
          <h3 style="margin-top: 0">最近上传的文档</h3>
          <el-table :data="recentDocs" style="width: 100%" v-loading="loading">
            <el-table-column prop="original_name" label="文件名" min-width="180" />
            <el-table-column prop="file_type" label="类型" width="80">
              <template #default="{ row }">
                <el-tag :type="row.file_type === 'pdf' ? 'danger' : 'primary'" size="small">
                  {{ row.file_type?.toUpperCase() }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="created_at" label="上传时间" width="160" />
          </el-table>
        </div>
      </el-col>
      <el-col :span="12">
        <div class="page-container">
          <h3 style="margin-top: 0">快速操作</h3>
          <el-space direction="vertical" fill style="width: 100%">
            <el-button type="primary" @click="$router.push('/documents/upload')" :icon="Upload" size="large">
              上传文档
            </el-button>
            <el-button @click="$router.push('/query')" :icon="ChatDotRound" size="large">
              开始问答
            </el-button>
            <el-button @click="$router.push('/search')" :icon="Search" size="large">
              检索知识库
            </el-button>
          </el-space>
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getDocuments } from '@/api/document'
import { getUsers } from '@/api/user'
import { Upload, ChatDotRound, Search } from '@element-plus/icons-vue'

const stats = ref({
  totalDocs: 0,
  totalChunks: 0,
  totalQueries: 0,
  totalUsers: 0,
})
const recentDocs = ref([])
const loading = ref(false)

onMounted(async () => {
  try {
    const [docRes, userRes] = await Promise.all([
      getDocuments({ page: 1, page_size: 5 }),
      getUsers(),
    ])
    recentDocs.value = (docRes.items || []).slice(0, 5)
    stats.value.totalDocs = docRes.total || 0
    stats.value.totalUsers = (userRes || []).length
  } catch (e) {
    console.error('加载仪表盘数据失败:', e)
  }
})
</script>
