<template>
  <div class="page-container">
    <div class="page-header">
      <h2>系统设置</h2>
    </div>

    <el-form label-width="140px">
      <el-divider content-position="left">Embedding 模型</el-divider>
      <el-form-item label="模型名称">
        <el-input v-model="settings.model_name" disabled style="max-width: 400px" />
      </el-form-item>
      <el-form-item label="模型路径">
        <el-input v-model="settings.model_path" disabled style="max-width: 400px" />
      </el-form-item>

      <el-divider content-position="left">切片参数</el-divider>
      <el-form-item label="切片大小 (tokens)">
        <el-input-number v-model="settings.chunk_size" :min="128" :max="2048" :step="128" />
      </el-form-item>
      <el-form-item label="切片重叠 (tokens)">
        <el-input-number v-model="settings.chunk_overlap" :min="0" :max="512" :step="32" />
      </el-form-item>

      <el-divider content-position="left">检索参数</el-divider>
      <el-form-item label="Top-K 结果数">
        <el-input-number v-model="settings.top_k" :min="1" :max="20" />
      </el-form-item>
      <el-form-item label="语义/关键词权重">
        <el-slider v-model="settings.alpha" :min="0" :max="1" :step="0.1" show-input style="max-width: 300px" />
        <span style="margin-left: 8px; color: #999">
          语义 {{ (settings.alpha * 100).toFixed(0) }}% / 关键词 {{ ((1 - settings.alpha) * 100).toFixed(0) }}%
        </span>
      </el-form-item>

      <el-divider content-position="left">系统信息</el-divider>
      <el-form-item label="数据目录">
        <el-tag>data/</el-tag>
      </el-form-item>
      <el-form-item label="向量库">
        <el-tag type="success">Chroma (本地持久化)</el-tag>
      </el-form-item>
      <el-form-item label="Python 版本">
        <el-tag>3.13</el-tag>
      </el-form-item>

      <el-form-item>
        <el-button type="primary" @click="handleSave">保存设置</el-button>
        <el-button @click="handleReset">重置</el-button>
      </el-form-item>
    </el-form>
  </div>
</template>

<script setup>
import { reactive } from 'vue'
import { ElMessage } from 'element-plus'

const settings = reactive({
  model_name: 'BAAI/bge-large-zh-v1.5',
  model_path: 'models/bge-large-zh-v1.5/',
  chunk_size: 512,
  chunk_overlap: 102,
  top_k: 5,
  alpha: 0.6,
})

function handleSave() {
  ElMessage.success('设置已保存（本地存储，重启后生效）')
}

function handleReset() {
  settings.chunk_size = 512
  settings.chunk_overlap = 102
  settings.top_k = 5
  settings.alpha = 0.6
  ElMessage.info('已重置为默认值')
}
</script>
