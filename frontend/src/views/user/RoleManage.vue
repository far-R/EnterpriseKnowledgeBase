<template>
  <div class="page-container">
    <div class="page-header">
      <h2>角色权限管理</h2>
    </div>

    <el-row :gutter="16">
      <el-col :span="8">
        <el-card>
          <template #header>
            <span>角色列表</span>
          </template>
          <el-menu :default-active="activeRole" @select="handleSelectRole">
            <el-menu-item v-for="role in roles" :key="role.id" :index="role.id">
              <template #title>
                <strong>{{ role.name }}</strong>
                <span style="color: #999; font-size: 12px; margin-left: 8px">{{ role.id }}</span>
              </template>
            </el-menu-item>
          </el-menu>
        </el-card>
      </el-col>
      <el-col :span="16">
        <el-card v-if="selectedRole">
          <template #header>
            <span>{{ selectedRole.name }} - 权限配置</span>
          </template>

          <el-form>
            <el-form-item label="描述">
              <el-input v-model="selectedRole.description" />
            </el-form-item>
          </el-form>

          <PermissionTree
            :model-value="selectedRole.permissions"
            @update:model-value="handlePermissionChange"
          />

          <div style="margin-top: 16px; text-align: right">
            <el-button type="primary" @click="handleSave">保存权限</el-button>
          </div>
        </el-card>
        <el-empty v-else description="请选择一个角色" />
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getRoles, updateRole } from '@/api/user'
import PermissionTree from '@/components/user/PermissionTree.vue'

const roles = ref([])
const activeRole = ref('')
const selectedRole = ref(null)

onMounted(async () => {
  try {
    roles.value = await getRoles()
    if (roles.value.length > 0) {
      activeRole.value = roles.value[0].id
      selectedRole.value = { ...roles.value[0] }
    }
  } catch {
    roles.value = []
  }
})

function handleSelectRole(id) {
  activeRole.value = id
  const r = roles.value.find((r) => r.id === id)
  if (r) {
    // 深拷贝，确保权限数组也被复制
    selectedRole.value = {
      ...r,
      permissions: [...(r.permissions || [])]
    }
  }
}

function handlePermissionChange(permissions) {
  if (selectedRole.value) {
    selectedRole.value.permissions = permissions
  }
}

async function handleSave() {
  if (!selectedRole.value) return
  try {
    await updateRole(selectedRole.value.id, {
      permissions: selectedRole.value.permissions,
      description: selectedRole.value.description,
    })
    ElMessage.success('权限已保存')
    // 刷新角色列表
    roles.value = await getRoles()
    // 更新当前选中角色的数据
    const updatedRole = roles.value.find(r => r.id === activeRole.value)
    if (updatedRole) {
      selectedRole.value = {
        ...updatedRole,
        permissions: [...(updatedRole.permissions || [])]
      }
    }
  } catch (err) {
    console.error('保存权限失败:', err)
    ElMessage.error('保存失败')
  }
}
</script>
