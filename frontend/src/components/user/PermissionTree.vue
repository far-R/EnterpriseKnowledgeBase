<template>
  <el-tree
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
import { computed } from 'vue'

const props = defineProps({
  modelValue: { type: Array, default: () => [] },
  permissions: { type: Array, default: () => [] },
})

const emit = defineEmits(['update:modelValue'])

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

function handleCheck() {
  // Tree 组件的 getCheckedKeys 需要通过 ref
  // 这里用事件传递，实际使用需要 ref
  emit('update:modelValue', props.modelValue)
}
</script>
