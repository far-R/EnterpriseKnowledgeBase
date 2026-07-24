<template>
  <el-tree
    ref="treeRef"
    :data="treeData"
    :props="defaultProps"
    :default-checked-keys="modelValue"
    node-key="id"
    show-checkbox
    @check="handleCheck"
    default-expand-all
  />
</template>

<script setup>
import { ref, computed, watch, nextTick } from 'vue'

const props = defineProps({
  modelValue: { type: Array, default: () => [] },
  permissions: { type: Array, default: () => [] },
})

const emit = defineEmits(['update:modelValue'])

const treeRef = ref(null)

const defaultProps = {
  children: 'children',
  label: 'label',
}

// 权限树数据
const treeData = computed(() => [
  {
    id: 'document',
    label: '文档管理',
    children: [
      { id: 'document:view', label: '查看文档' },
      { id: 'document:upload', label: '上传文档' },
      { id: 'document:edit', label: '编辑文档' },
      { id: 'document:delete', label: '删除文档' },
    ],
  },
  {
    id: 'query',
    label: '智能问答',
    children: [
      { id: 'query:ask', label: '提问' },
      { id: 'query:history', label: '查看历史' },
      { id: 'query:all', label: '全库问答' },
    ],
  },
  {
    id: 'index',
    label: '索引管理',
    children: [
      { id: 'index:view', label: '查看状态' },
      { id: 'index:rebuild', label: '重建索引' },
      { id: 'index:clean', label: '清理索引' },
    ],
  },
  {
    id: 'user',
    label: '用户管理',
    children: [
      { id: 'user:view', label: '查看用户' },
      { id: 'user:edit', label: '编辑用户' },
    ],
  },
  {
    id: 'log',
    label: '日志审计',
    children: [
      { id: 'log:view', label: '查看日志' },
    ],
  },
])

// 监听 modelValue 变化，更新树的勾选状态
watch(() => props.modelValue, (newVal) => {
  if (treeRef.value && newVal) {
    nextTick(() => {
      // 清除当前勾选状态
      treeRef.value.setCheckedKeys([])
      // 设置新的勾选状态（只设置叶子节点）
      treeRef.value.setCheckedKeys(newVal, false)
    })
  }
}, { immediate: true })

function handleCheck() {
  if (treeRef.value) {
    // 获取所有被勾选的节点（包括半选状态的父节点）
    const checkedKeys = treeRef.value.getCheckedKeys()
    const halfCheckedKeys = treeRef.value.getHalfCheckedKeys()
    // 只返回叶子节点的权限（实际权限ID）
    const allCheckedKeys = [...checkedKeys, ...halfCheckedKeys]
    // 过滤出叶子节点（包含冒号的是实际权限）
    const leafKeys = allCheckedKeys.filter(key => key.includes(':'))
    emit('update:modelValue', leafKeys)
  }
}
</script>
