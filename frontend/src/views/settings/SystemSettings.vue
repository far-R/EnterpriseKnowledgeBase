<template>
  <div v-loading="loading">
    <div class="page-header">
      <div>
        <h1 class="page-title">系统设置</h1>
        <p class="page-subtitle">模型、切片、检索与问答参数</p>
      </div>
      <div>
        <el-button @click="handleReset">重置</el-button>
        <el-button type="primary" @click="handleSave" :loading="saving">保存</el-button>
      </div>
    </div>

    <!-- Embedding 模型（只读） -->
    <section class="inset-group">
      <div class="inset-group-header">Embedding 模型（只读）</div>
      <div class="inset-row">
        <span class="row-label">模型名称</span>
        <span class="row-value mono">{{ readonly.embedding_model_name }}</span>
      </div>
      <div class="inset-row">
        <span class="row-label">模型路径</span>
        <span class="row-value mono">{{ readonly.embedding_model_path }}</span>
      </div>
    </section>

    <!-- 切片参数 -->
    <section class="inset-group">
      <div class="inset-group-header">
        切片参数
        <span class="header-hint">修改后需重建索引</span>
      </div>
      <div class="inset-row">
        <span class="row-label">
          切片大小
          <em class="row-hint">单个片段的 token 上限</em>
        </span>
        <div class="row-control">
          <el-input-number v-model="chunking.chunk_size" :min="128" :max="2048" :step="128" />
        </div>
      </div>
      <div class="inset-row">
        <span class="row-label">
          切片重叠
          <em class="row-hint">相邻片段的重复 token 数</em>
        </span>
        <div class="row-control">
          <el-input-number v-model="chunking.chunk_overlap" :min="0" :max="512" :step="32" />
        </div>
      </div>
      <div class="inset-row rebuild-row">
        <span class="row-label">
          重建索引
          <em class="row-hint">应用新切片参数到已有文档</em>
        </span>
        <div class="row-control">
          <el-button
            @click="handleRebuildIndex"
            :loading="rebuilding"
            size="small"
          >
            重建全部分类索引
          </el-button>
        </div>
      </div>
    </section>

    <!-- 检索参数 -->
    <section class="inset-group">
      <div class="inset-group-header">
        检索参数
        <span class="header-hint">实时生效</span>
      </div>
      <div class="inset-row">
        <span class="row-label">
          Top-K 结果数
          <em class="row-hint">每次检索返回的片段数</em>
        </span>
        <div class="row-control">
          <el-input-number v-model="retrieval.top_k" :min="1" :max="20" />
        </div>
      </div>
      <div class="inset-row">
        <span class="row-label">
          问答检索数
          <em class="row-hint">问答时检索的片段数</em>
        </span>
        <div class="row-control">
          <el-input-number v-model="retrieval.retrieval_top_k" :min="1" :max="20" />
        </div>
      </div>
      <div class="inset-row is-stacked">
        <div class="stacked-head">
          <span class="row-label">语义 / 关键词权重</span>
          <span class="weight-badge">
            语义 {{ (retrieval.alpha * 100).toFixed(0) }}% ·
            关键词 {{ ((1 - retrieval.alpha) * 100).toFixed(0) }}%
          </span>
        </div>
        <el-slider v-model="retrieval.alpha" :min="0" :max="1" :step="0.1" />
      </div>
    </section>

    <!-- 问答参数 -->
    <section class="inset-group">
      <div class="inset-group-header">
        问答参数
        <span class="header-hint">实时生效</span>
      </div>
      <div class="inset-row">
        <span class="row-label">
          DeepSeek 模型
          <em class="row-hint">选择使用的大语言模型</em>
        </span>
        <div class="row-control">
          <el-select v-model="qa.deepseek_model" style="width: 200px">
            <el-option label="deepseek-chat" value="deepseek-chat" />
            <el-option label="deepseek-reasoner" value="deepseek-reasoner" />
          </el-select>
        </div>
      </div>
      <div class="inset-row">
        <span class="row-label">
          对话历史轮数
          <em class="row-hint">多轮对话时保留的轮数</em>
        </span>
        <div class="row-control">
          <el-input-number v-model="qa.max_history_turns" :min="1" :max="20" />
        </div>
      </div>
      <div class="inset-row">
        <span class="row-label">
          总结字符限制
          <em class="row-hint">文档总结的最大字符数</em>
        </span>
        <div class="row-control">
          <el-input-number v-model="qa.summarize_max_chars" :min="1000" :max="20000" :step="1000" />
        </div>
      </div>
    </section>

    <!-- 系统信息 -->
    <section class="inset-group">
      <div class="inset-group-header">系统信息</div>
      <div class="inset-row">
        <span class="row-label">向量库</span>
        <span class="row-value">
          <el-tag type="success" size="small">Chroma · 本地持久化</el-tag>
        </span>
      </div>
      <div class="inset-row">
        <span class="row-label">数据目录</span>
        <span class="row-value mono">{{ readonly.documents_dir }}</span>
      </div>
      <div class="inset-row">
        <span class="row-label">索引状态</span>
        <span class="row-value mono" v-if="indexStatus">
          {{ indexStatus.total_collections }} 个分类，{{ indexStatus.total_chunks }} 个切片
        </span>
        <span class="row-value" v-else>加载中...</span>
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getSettings, updateSettings, rebuildIndex, getIndexStatus } from '@/api/settings'

const loading = ref(false)
const saving = ref(false)
const rebuilding = ref(false)

// 只读参数（展示用）
const readonly = reactive({
  embedding_model_name: '',
  embedding_model_path: '',
  chroma_persist_dir: '',
  documents_dir: '',
})

// 切片参数（需重建索引）
const chunking = reactive({
  chunk_size: 512,
  chunk_overlap: 102,
})

// 检索参数（实时生效）
const retrieval = reactive({
  top_k: 5,
  alpha: 0.6,
  retrieval_top_k: 5,
})

// 问答参数（实时生效）
const qa = reactive({
  deepseek_model: 'deepseek-chat',
  max_history_turns: 10,
  summarize_max_chars: 8000,
})

// 索引状态
const indexStatus = ref(null)

// 加载配置
async function loadSettings() {
  loading.value = true
  try {
    const res = await getSettings()
    const data = res.data || res

    // 只读参数
    Object.assign(readonly, data.readonly)

    // 切片参数
    Object.assign(chunking, data.chunking)

    // 检索参数
    Object.assign(retrieval, data.retrieval)

    // 问答参数
    Object.assign(qa, data.qa)
  } catch (error) {
    ElMessage.error('加载设置失败: ' + (error.message || error))
  } finally {
    loading.value = false
  }
}

// 加载索引状态
async function loadIndexStatus() {
  try {
    const res = await getIndexStatus()
    indexStatus.value = res.data || res
  } catch (error) {
    console.error('加载索引状态失败:', error)
  }
}

// 保存配置
async function handleSave() {
  saving.value = true
  try {
    const res = await updateSettings({
      chunking,
      retrieval,
      qa,
    })
    const data = res.data || res
    ElMessage.success(data.message || '设置已保存')

    // 如果修改了切片参数，提示需要重建索引
    if (data.needs_rebuild) {
      ElMessageBox.confirm(
        '切片参数已修改，需要重建索引以应用到已有文档。是否立即重建？',
        '提示',
        {
          confirmButtonText: '立即重建',
          cancelButtonText: '稍后重建',
          type: 'warning',
        }
      )
        .then(() => {
          handleRebuildIndex()
        })
        .catch(() => {
          // 用户选择稍后重建
        })
    }
  } catch (error) {
    ElMessage.error('保存失败: ' + (error.message || error))
  } finally {
    saving.value = false
  }
}

// 重置为默认值
function handleReset() {
  chunking.chunk_size = 512
  chunking.chunk_overlap = 102
  retrieval.top_k = 5
  retrieval.alpha = 0.6
  retrieval.retrieval_top_k = 5
  qa.deepseek_model = 'deepseek-chat'
  qa.max_history_turns = 10
  qa.summarize_max_chars = 8000
  ElMessage.info('已重置为默认值')
}

// 重建索引
async function handleRebuildIndex() {
  ElMessageBox.confirm(
    '重建索引将删除并重新创建所有向量数据，可能需要较长时间。确认继续？',
    '重建索引',
    {
      confirmButtonText: '确认重建',
      cancelButtonText: '取消',
      type: 'warning',
    }
  )
    .then(async () => {
      rebuilding.value = true
      try {
        await rebuildIndex('default')
        ElMessage.success('索引重建成功')
        // 刷新索引状态
        await loadIndexStatus()
      } catch (error) {
        ElMessage.error('索引重建失败: ' + (error.message || error))
      } finally {
        rebuilding.value = false
      }
    })
    .catch(() => {
      // 用户取消
    })
}

onMounted(() => {
  loadSettings()
  loadIndexStatus()
})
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

.inset-group-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.header-hint {
  font-size: var(--fs-footnote);
  font-weight: var(--fw-regular);
  color: var(--label-secondary);
  background: var(--fill-quaternary);
  padding: 2px 8px;
  border-radius: var(--r-pill);
}

.rebuild-row {
  border-top: 1px solid var(--separator-opaque);
  padding-top: 12px;
  margin-top: 4px;
}
</style>
