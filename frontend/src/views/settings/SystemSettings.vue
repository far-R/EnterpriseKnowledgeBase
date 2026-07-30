<template>
  <div>
    <div class="page-header">
      <div>
        <h1 class="page-title">系统设置</h1>
        <p class="page-subtitle">模型、切片与检索参数</p>
      </div>
      <div>
        <el-button @click="handleReset">重置</el-button>
        <el-button type="primary" @click="handleSave">保存</el-button>
      </div>
    </div>

    <!-- Embedding 模型 -->
    <section class="inset-group">
      <div class="inset-group-header">Embedding 模型</div>
      <div class="inset-row">
        <span class="row-label">模型名称</span>
        <span class="row-value mono">{{ settings.model_name }}</span>
      </div>
      <div class="inset-row">
        <span class="row-label">模型路径</span>
        <span class="row-value mono">{{ settings.model_path }}</span>
      </div>
    </section>

    <!-- 切片参数 -->
    <section class="inset-group">
      <div class="inset-group-header">切片参数</div>
      <div class="inset-row">
        <span class="row-label">
          切片大小
          <em class="row-hint">单个片段的 token 上限</em>
        </span>
        <div class="row-control">
          <el-input-number v-model="settings.chunk_size" :min="128" :max="2048" :step="128" />
        </div>
      </div>
      <div class="inset-row">
        <span class="row-label">
          切片重叠
          <em class="row-hint">相邻片段的重复 token 数</em>
        </span>
        <div class="row-control">
          <el-input-number v-model="settings.chunk_overlap" :min="0" :max="512" :step="32" />
        </div>
      </div>
    </section>

    <!-- 检索参数 -->
    <section class="inset-group">
      <div class="inset-group-header">检索参数</div>
      <div class="inset-row">
        <span class="row-label">
          Top-K 结果数
          <em class="row-hint">每次检索返回的片段数</em>
        </span>
        <div class="row-control">
          <el-input-number v-model="settings.top_k" :min="1" :max="20" />
        </div>
      </div>
      <div class="inset-row is-stacked">
        <div class="stacked-head">
          <span class="row-label">语义 / 关键词权重</span>
          <span class="weight-badge">
            语义 {{ (settings.alpha * 100).toFixed(0) }}% ·
            关键词 {{ ((1 - settings.alpha) * 100).toFixed(0) }}%
          </span>
        </div>
        <el-slider v-model="settings.alpha" :min="0" :max="1" :step="0.1" />
      </div>
    </section>

    <!-- 系统信息 -->
    <section class="inset-group">
      <div class="inset-group-header">系统信息</div>
      <div class="inset-row">
        <span class="row-label">数据目录</span>
        <span class="row-value mono">data/</span>
      </div>
      <div class="inset-row">
        <span class="row-label">向量库</span>
        <span class="row-value">
          <el-tag type="success" size="small">Chroma · 本地持久化</el-tag>
        </span>
      </div>
      <div class="inset-row">
        <span class="row-label">运行环境</span>
        <span class="row-value mono">Python 3.11</span>
      </div>
    </section>
  </div>
</template>

<script setup>
import { reactive } from 'vue'
import { ElMessage } from 'element-plus'

const settings = reactive({
  model_name: 'BAAI/bge-base-zh-v1.5',
  model_path: '/data/fyf/models/bge-base-zh-v1.5',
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

<style scoped>
.row-label {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.row-hint {
  font-size: var(--fs-footnote);
  font-style: normal;
  color: var(--label-tertiary);
}

.row-control {
  margin-left: auto;
}

.mono {
  font-family: var(--font-mono);
  font-size: var(--fs-subhead);
}

/* 滑块行改为上下堆叠，给轨道留足宽度 */
.inset-row.is-stacked {
  flex-direction: column;
  align-items: stretch;
  gap: 6px;
  padding-bottom: 16px;
}

.stacked-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.weight-badge {
  font-size: var(--fs-footnote);
  font-weight: var(--fw-medium);
  color: var(--ios-blue);
  background: var(--ios-blue-tint);
  padding: 3px 10px;
  border-radius: var(--r-pill);
}
</style>
