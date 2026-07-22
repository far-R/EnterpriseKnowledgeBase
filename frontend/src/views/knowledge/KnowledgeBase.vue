<template>
  <div class="page-container">
    <div class="page-header">
      <h2>知识库管理</h2>
      <el-button type="primary" :icon="Plus" @click="showCreate = true">新建知识库</el-button>
    </div>

    <el-table :data="kbList" stripe v-loading="loading">
      <el-table-column prop="name" label="知识库名称" min-width="200">
        <template #default="{ row }">
          <el-link type="primary" @click="$router.push(`/knowledge/${row.id}`)">{{ row.name }}</el-link>
        </template>
      </el-table-column>
      <el-table-column prop="description" label="描述" min-width="300" />
      <el-table-column prop="docCount" label="文档数" width="100" align="center" />
      <el-table-column label="操作" width="120">
        <template #default="{ row }">
          <el-button text type="primary" size="small" @click="$router.push(`/knowledge/${row.id}`)">
            管理
          </el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="showCreate" title="新建知识库" width="400px">
      <el-form :model="createForm">
        <el-form-item label="名称">
          <el-input v-model="createForm.name" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="createForm.description" type="textarea" :rows="3" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreate = false">取消</el-button>
        <el-button type="primary" @click="handleCreate">创建</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import { getCategories, createCategory } from '@/api/document'

const kbList = ref([])
const loading = ref(false)
const showCreate = ref(false)
const createForm = ref({ name: '', description: '' })

onMounted(async () => {
  await fetchKbList()
})

async function fetchKbList() {
  loading.value = true
  try {
    const cats = await getCategories()
    kbList.value = (cats || []).map((c) => ({
      ...c,
      id: c.id,
      name: c.name,
      description: c.description,
      docCount: 0,
    }))
  } catch {
    kbList.value = []
  } finally {
    loading.value = false
  }
}

async function handleCreate() {
  if (!createForm.value.name) {
    ElMessage.warning('请输入名称')
    return
  }
  try {
    await createCategory(createForm.value)
    ElMessage.success('创建成功')
    showCreate.value = false
    createForm.value = { name: '', description: '' }
    await fetchKbList()
  } catch {
    ElMessage.error('创建失败')
  }
}
</script>
