<template>
  <div>
    <div class="page-header">
      <div>
        <h1 class="page-title">知识库管理</h1>
        <p class="page-subtitle">每个知识库是一个独立的文档分区与向量集合</p>
      </div>
      <el-button type="primary" :icon="Plus" @click="openCreate">新建知识库</el-button>
    </div>

    <div v-loading="loading" class="table-card">
      <el-table :data="kbList" row-key="id">
        <el-table-column prop="name" label="知识库" min-width="200" class-name="kb-name-cell">
          <template #default="{ row }">
            <div class="kb-name">
              <span class="kb-dot" :style="{ background: dotColor(row) }"></span>
              <el-link type="primary" :underline="false" @click="goDetail(row)">
                {{ row.name }}
              </el-link>
              <el-tag v-if="row.is_default" type="info" size="small">默认</el-tag>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="description" label="描述" min-width="240">
          <template #default="{ row }">
            <span :class="{ 'text-muted': !row.description }">
              {{ row.description || '—' }}
            </span>
          </template>
        </el-table-column>
        <el-table-column label="子分类" width="90" align="center">
          <template #default="{ row }">{{ row.children?.length || 0 }}</template>
        </el-table-column>
        <el-table-column label="文档数" width="120" align="center">
          <template #default="{ row }">
            <span class="num">{{ row.total_doc_count }}</span>
            <em v-if="row.total_doc_count !== row.doc_count" class="num-sub">
              直属 {{ row.doc_count }}
            </em>
          </template>
        </el-table-column>
        <el-table-column label="创建时间" width="170">
          <template #default="{ row }">{{ formatTime(row.created_at) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button text type="primary" size="small" @click="goDetail(row)">管理</el-button>
            <el-tooltip
              :disabled="!row.is_default"
              content="默认分类为系统内置，不可改名或删除"
              placement="top"
            >
              <span>
                <el-button
                  text
                  type="primary"
                  size="small"
                  :disabled="row.is_default"
                  @click="openEdit(row)"
                >
                  编辑
                </el-button>
                <el-button
                  text
                  type="danger"
                  size="small"
                  :disabled="row.is_default"
                  @click="openDelete(row)"
                >
                  删除
                </el-button>
              </span>
            </el-tooltip>
          </template>
        </el-table-column>
        <template #empty>
          <el-empty description="还没有知识库，先新建一个" />
        </template>
      </el-table>
    </div>

    <!-- 新建 / 编辑 -->
    <el-dialog
      v-model="formVisible"
      :title="editing ? '编辑知识库' : '新建知识库'"
      width="440px"
    >
      <el-form label-position="top">
        <el-form-item label="名称">
          <el-input v-model="form.name" placeholder="如：员工手册" maxlength="30" show-word-limit />
        </el-form-item>
        <el-form-item label="描述">
          <el-input
            v-model="form.description"
            type="textarea"
            :rows="3"
            placeholder="这个知识库放什么内容"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="formVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleSubmit">
          {{ editing ? '保存' : '创建' }}
        </el-button>
      </template>
    </el-dialog>

    <!-- 删除 -->
    <el-dialog v-model="deleteVisible" title="删除知识库" width="440px">
      <p class="del-text">
        确定删除「<strong>{{ deleteTarget?.name }}</strong>」？
      </p>
      <el-alert
        v-if="deleteHasContent"
        type="warning"
        :closable="false"
        show-icon
        style="margin-bottom: 14px"
      >
        该知识库下有 {{ deleteTarget?.total_doc_count }} 篇文档、{{
          deleteTarget?.children?.length || 0
        }}
        个子分类。子分类将一并删除，文档会迁移到下面选择的分类。
      </el-alert>
      <el-form v-if="deleteHasContent" label-position="top">
        <el-form-item label="文档迁移到">
          <el-select v-model="moveTo" style="width: 100%">
            <el-option
              v-for="opt in moveOptions"
              :key="opt.id"
              :label="opt.label"
              :value="opt.id"
            />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="deleteVisible = false">取消</el-button>
        <el-button type="danger" :loading="submitting" @click="handleDelete">确认删除</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import {
  getCategories,
  createCategory,
  updateCategory,
  deleteCategory,
} from '@/api/document'

const router = useRouter()
const kbList = ref([])
const loading = ref(false)
const submitting = ref(false)

const formVisible = ref(false)
const editing = ref(null)
const form = ref({ name: '', description: '' })

const deleteVisible = ref(false)
const deleteTarget = ref(null)
const moveTo = ref('default')

const TILE_COLORS = ['#007aff', '#34c759', '#ff9500', '#af52de', '#5ac8fa', '#ff3b30']

const deleteHasContent = computed(
  () =>
    (deleteTarget.value?.total_doc_count || 0) > 0 ||
    (deleteTarget.value?.children?.length || 0) > 0,
)

// 目标分类不能是被删除的分类本身或其子孙，这里只列同级顶层分类
const moveOptions = computed(() => {
  const excluded = deleteTarget.value?.id
  return kbList.value
    .filter((c) => c.id !== excluded)
    .map((c) => ({ id: c.id, label: c.name }))
})

function dotColor(row) {
  if (row.is_default) return 'var(--label-tertiary)'
  const i = kbList.value.findIndex((c) => c.id === row.id)
  return TILE_COLORS[i % TILE_COLORS.length]
}

function formatTime(iso) {
  if (!iso) return '—'
  return iso.slice(0, 19).replace('T', ' ')
}

function goDetail(row) {
  router.push(`/knowledge/${row.id}`)
}

async function fetchList() {
  loading.value = true
  try {
    kbList.value = await getCategories()
  } catch (e) {
    console.error('加载知识库失败:', e)
    kbList.value = []
  } finally {
    loading.value = false
  }
}

function openCreate() {
  editing.value = null
  form.value = { name: '', description: '' }
  formVisible.value = true
}

function openEdit(row) {
  editing.value = row
  form.value = { name: row.name, description: row.description || '' }
  formVisible.value = true
}

async function handleSubmit() {
  if (!form.value.name.trim()) {
    ElMessage.warning('请输入名称')
    return
  }
  submitting.value = true
  try {
    if (editing.value) {
      await updateCategory(editing.value.id, {
        name: form.value.name,
        description: form.value.description,
      })
      ElMessage.success('已保存')
    } else {
      // 顶层知识库：不传 parent_id
      await createCategory({
        name: form.value.name,
        description: form.value.description,
      })
      ElMessage.success('创建成功')
    }
    formVisible.value = false
    await fetchList()
  } catch (e) {
    console.error('保存知识库失败:', e)
  } finally {
    submitting.value = false
  }
}

function openDelete(row) {
  deleteTarget.value = row
  moveTo.value = moveOptions.value.some((o) => o.id === 'default')
    ? 'default'
    : moveOptions.value[0]?.id || ''
  deleteVisible.value = true
}

async function handleDelete() {
  submitting.value = true
  try {
    const res = await deleteCategory(deleteTarget.value.id, moveTo.value)
    ElMessage.success(
      res.moved_documents > 0
        ? `已删除，${res.moved_documents} 篇文档已迁移`
        : '已删除',
    )
    deleteVisible.value = false
    await fetchList()
  } catch (e) {
    console.error('删除知识库失败:', e)
  } finally {
    submitting.value = false
  }
}

fetchList()
</script>

<style scoped>
/* 树形表格的展开箭头与缩进块是 .cell 的兄弟节点，
   .cell 默认非 flex，块级内容会被挤到下一行 */
:deep(.kb-name-cell .cell) {
  display: flex;
  align-items: center;
}

:deep(.kb-name-cell .el-table__indent),
:deep(.kb-name-cell .el-table__placeholder),
:deep(.kb-name-cell .el-table__expand-icon) {
  flex-shrink: 0;
}

:deep(.kb-name-cell .el-table__expand-icon) {
  margin-right: 4px;
}

.kb-name {
  display: flex;
  align-items: center;
  gap: 8px;
  min-width: 0;
}

.kb-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  flex-shrink: 0;
}

.text-muted {
  color: var(--label-tertiary);
}

.num {
  font-weight: var(--fw-semibold);
  font-variant-numeric: tabular-nums;
}

.num-sub {
  display: block;
  font-size: var(--fs-footnote);
  font-style: normal;
  color: var(--label-tertiary);
}

.del-text {
  margin: 0 0 12px;
  font-size: var(--fs-body);
  color: var(--label-primary);
}
</style>
