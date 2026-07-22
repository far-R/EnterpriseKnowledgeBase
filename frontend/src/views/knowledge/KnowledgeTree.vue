<template>
  <div class="page-container">
    <div class="page-header">
      <h2>分类目录管理</h2>
      <el-space>
        <el-button :icon="Plus" @click="showCreateDialog = true">新建子分类</el-button>
        <el-button @click="$router.back()">返回</el-button>
      </el-space>
    </div>

    <el-tree
      :data="treeData"
      :props="{ label: 'name', children: 'children' }"
      default-expand-all
      highlight-current
    >
      <template #default="{ node, data }">
        <span style="display: flex; align-items: center; gap: 8px">
          <el-icon><Folder /></el-icon>
          <span>{{ data.name }}</span>
          <span style="color: #999; font-size: 12px">{{ data.description }}</span>
        </span>
      </template>
    </el-tree>

    <el-dialog v-model="showCreateDialog" title="新建子分类" width="400px">
      <el-form :model="subForm">
        <el-form-item label="名称">
          <el-input v-model="subForm.name" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="subForm.description" type="textarea" :rows="3" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreateDialog = false">取消</el-button>
        <el-button type="primary" @click="handleCreateSub">创建</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Plus, Folder } from '@element-plus/icons-vue'
import { getCategories, createCategory } from '@/api/document'

const treeData = ref([])
const showCreateDialog = ref(false)
const subForm = ref({ name: '', description: '' })

onMounted(async () => {
  await fetchTree()
})

async function fetchTree() {
  try {
    treeData.value = await getCategories()
  } catch {
    treeData.value = []
  }
}

async function handleCreateSub() {
  if (!subForm.value.name) {
    ElMessage.warning('请输入名称')
    return
  }
  try {
    await createCategory(subForm.value)
    ElMessage.success('创建成功')
    showCreateDialog.value = false
    subForm.value = { name: '', description: '' }
    await fetchTree()
  } catch {
    ElMessage.error('创建失败')
  }
}
</script>
