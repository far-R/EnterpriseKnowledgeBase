<template>
  <el-tree-select
    :data="categories"
    :props="{ label: 'name', value: 'id', children: 'children' }"
    :model-value="modelValue"
    @update:model-value="$emit('update:modelValue', $event)"
    placeholder="选择分类目录"
    clearable
    filterable
    style="width: 100%"
  />
</template>

<script setup>
defineProps({
  modelValue: { type: String, default: '' },
  categories: { type: Array, default: () => [] },
})
defineEmits(['update:modelValue'])
</script>
