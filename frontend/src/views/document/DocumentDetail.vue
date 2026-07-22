<template>
  <div class="page-container" v-loading="loading">
    <div class="page-header">
      <h2>{{ doc?.original_name || '文档详情' }}</h2>
      <el-space>
        <el-button @click="$router.push('/documents')">返回列表</el-button>
        <el-button type="primary" @click="$router.push(`/documents/${docId}/versions`)">版本管理</el-button>
      </el-space>
    </div>

    <el-descriptions v-if="doc" :column="2" border>
      <el-descriptions-item label="文件名" :span="2">{{ doc.original_name }}</el-descriptions-item>
      <el-descriptions-item label="文件类型">{{ doc.file_type?.toUpperCase() }}</el-descriptions-item>
      <el-descriptions-item label="文件大小">{{ formatFileSize(doc.file_size) }}</el-descriptions-item>
      <el-descriptions-item label="分类">{{ doc.category_name || '未分类' }}</el-descriptions-item>
      <el-descriptions-item label="版本">{{ doc.version }}</el-descriptions-item>
      <el-descriptions-item label="切片数">{{ doc.chunk_count }}</el-descriptions-item>
      <el-descriptions-item label="标签">{{ doc.tags?.join(', ') || '-' }}</el-descriptions-item>
      <el-descriptions-item label="权重">{{ doc.weight }}</el-descriptions-item>
      <el-descriptions-item label="状态">
        <el-tag v-if="doc.is_archived" type="warning">已归档</el-tag>
        <el-tag v-else type="success">正常</el-tag>
      </el-descriptions-item>
      <el-descriptions-item label="上传时间">{{ doc.created_at }}</el-descriptions-item>
      <el-descriptions-item label="更新时间">{{ doc.updated_at }}</el-descriptions-item>
    </el-descriptions>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { getDocument } from '@/api/document'
import { formatFileSize } from '@/utils/format'

const route = useRoute()
const docId = route.params.id
const doc = ref(null)
const loading = ref(true)

onMounted(async () => {
  try {
    doc.value = await getDocument(docId)
  } catch (e) {
    console.error('获取文档详情失败', e)
  } finally {
    loading.value = false
  }
})
</script>
