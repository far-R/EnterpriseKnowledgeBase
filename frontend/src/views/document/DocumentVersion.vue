<template>
  <div class="page-container" v-loading="loading">
    <div class="page-header">
      <h2>版本管理</h2>
      <el-button @click="$router.back()">返回</el-button>
    </div>

    <el-table v-if="versions.length > 0" :data="versions" stripe>
      <el-table-column prop="version" label="版本号" width="80" align="center" />
      <el-table-column prop="filename" label="文件名" />
      <el-table-column prop="file_size" label="大小" width="100">
        <template #default="{ row }">{{ formatFileSize(row.file_size) }}</template>
      </el-table-column>
      <el-table-column prop="created_at" label="创建时间" width="160" />
    </el-table>
    <el-empty v-else description="暂无版本记录" />
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { getDocumentVersions } from '@/api/document'
import { formatFileSize } from '@/utils/format'

const route = useRoute()
const docId = route.params.id
const versions = ref([])
const loading = ref(true)

onMounted(async () => {
  try {
    versions.value = await getDocumentVersions(docId)
  } catch {
    versions.value = []
  } finally {
    loading.value = false
  }
})
</script>
