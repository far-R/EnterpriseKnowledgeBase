<template>
  <div class="page-container">
    <div class="page-header">
      <h2>文档管理</h2>
      <el-space>
        <el-button type="primary" @click="$router.push('/documents/upload')" :icon="Upload">
          上传文档
        </el-button>
        <el-button :disabled="!selectedIds.length" type="danger" @click="handleBatchDelete" :icon="Delete">
          批量删除 ({{ selectedIds.length }})
        </el-button>
      </el-space>
    </div>

    <!-- 筛选栏 -->
    <el-form :inline="true" size="small" style="margin-bottom: 16px">
      <el-form-item label="分类">
        <el-select v-model="filters.category_id" clearable placeholder="全部" style="width: 160px">
          <el-option v-for="c in categories" :key="c.id" :label="c.name" :value="c.id" />
        </el-select>
      </el-form-item>
      <el-form-item label="类型">
        <el-select v-model="filters.file_type" clearable placeholder="全部" style="width: 120px">
          <el-option label="PDF" value="pdf" />
          <el-option label="Word" value="docx" />
          <el-option label="Excel" value="xlsx" />
          <el-option label="TXT" value="txt" />
          <el-option label="Markdown" value="md" />
          <el-option label="HTML" value="html" />
        </el-select>
      </el-form-item>
      <el-form-item label="状态">
        <el-select v-model="filters.is_archived" clearable placeholder="全部" style="width: 120px">
          <el-option label="正常" :value="false" />
          <el-option label="已归档" :value="true" />
        </el-select>
      </el-form-item>
      <el-form-item label="搜索">
        <el-input v-model="filters.keyword" placeholder="文件名关键字" style="width: 200px" clearable />
      </el-form-item>
      <el-form-item>
        <el-button type="primary" @click="handleSearch">查询</el-button>
        <el-button @click="resetFilters">重置</el-button>
      </el-form-item>
    </el-form>

    <el-table
      :data="documentList"
      v-loading="loading"
      @selection-change="handleSelectionChange"
      stripe
      style="width: 100%"
    >
      <el-table-column type="selection" width="50" />
      <el-table-column prop="original_name" label="文件名" min-width="200">
        <template #default="{ row }">
          <el-link type="primary" @click="$router.push(`/documents/${row.id}`)">
            {{ row.original_name }}
          </el-link>
        </template>
      </el-table-column>
      <el-table-column prop="file_type" label="类型" width="80">
        <template #default="{ row }">
          <el-tag :type="row.file_type === 'pdf' ? 'danger' : 'primary'" size="small">
            {{ row.file_type?.toUpperCase() }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="category_name" label="分类" width="120" />
      <el-table-column prop="chunk_count" label="切片数" width="80" align="center" />
      <el-table-column prop="version" label="版本" width="60" align="center" />
      <el-table-column prop="is_archived" label="状态" width="80">
        <template #default="{ row }">
          <el-tag v-if="row.is_archived" type="warning" size="small">已归档</el-tag>
          <el-tag v-else type="success" size="small">正常</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="created_at" label="上传时间" width="160" />
      <el-table-column label="操作" width="150" fixed="right">
        <template #default="{ row }">
          <el-button text type="primary" size="small" @click="$router.push(`/documents/${row.id}`)">详情</el-button>
          <el-button text type="warning" size="small" @click="handleToggleArchive(row)">
            {{ row.is_archived ? '恢复' : '归档' }}
          </el-button>
          <el-popconfirm title="确定删除此文档？" @confirm="handleDelete(row.id)">
            <template #reference>
              <el-button text type="danger" size="small">删除</el-button>
            </template>
          </el-popconfirm>
        </template>
      </el-table-column>
    </el-table>

    <div style="margin-top: 16px; display: flex; justify-content: flex-end">
      <el-pagination
        v-model:current-page="page"
        :page-size="pageSize"
        :total="total"
        layout="total, prev, pager, next"
        @current-change="fetchData"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Upload, Delete } from '@element-plus/icons-vue'
import { getDocuments, getCategories, deleteDocument, archiveDocument, restoreDocument, batchDeleteDocuments } from '@/api/document'
import { useDocumentStore } from '@/stores/document'

const docStore = useDocumentStore()
const documentList = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(20)
const loading = ref(false)
const selectedIds = ref([])
const categories = ref([])

const filters = reactive({
  category_id: '',
  file_type: '',
  is_archived: undefined,
  keyword: '',
})

onMounted(async () => {
  await Promise.all([fetchData(), loadCategories()])
})

async function fetchData() {
  loading.value = true
  try {
    const params = {
      page: page.value,
      page_size: pageSize.value,
      ...filters,
    }
    if (filters.is_archived === undefined) delete params.is_archived
    const res = await getDocuments(params)
    documentList.value = res.items || []
    total.value = res.total || 0
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

async function loadCategories() {
  try {
    categories.value = await getCategories()
  } catch {}
}

function handleSearch() {
  page.value = 1
  fetchData()
}

function resetFilters() {
  filters.category_id = ''
  filters.file_type = ''
  filters.is_archived = undefined
  filters.keyword = ''
  page.value = 1
  fetchData()
}

function handleSelectionChange(rows) {
  selectedIds.value = rows.map((r) => r.id)
}

async function handleDelete(id) {
  try {
    await deleteDocument(id)
    ElMessage.success('文档已删除')
    fetchData()
  } catch {
    ElMessage.error('删除失败')
  }
}

async function handleToggleArchive(row) {
  try {
    if (row.is_archived) {
      await restoreDocument(row.id)
    } else {
      await archiveDocument(row.id)
    }
    ElMessage.success(row.is_archived ? '已恢复' : '已归档')
    fetchData()
  } catch {
    ElMessage.error('操作失败')
  }
}

async function handleBatchDelete() {
  try {
    await ElMessageBox.confirm(`确定删除选中的 ${selectedIds.value.length} 个文档？`, '确认')
    await batchDeleteDocuments(selectedIds.value)
    ElMessage.success('批量删除成功')
    selectedIds.value = []
    fetchData()
  } catch {
    // cancelled
  }
}
</script>
