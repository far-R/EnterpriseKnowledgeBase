<template>
  <div v-loading="loading">
    <div class="page-header">
      <div>
        <el-breadcrumb separator="/" class="crumb">
          <el-breadcrumb-item :to="{ path: '/knowledge' }">知识库</el-breadcrumb-item>
          <el-breadcrumb-item
            v-for="(p, i) in category?.path || []"
            :key="p.id"
            :to="i === (category.path.length - 1) ? undefined : { path: `/knowledge/${p.id}` }"
          >
            {{ p.name }}
          </el-breadcrumb-item>
        </el-breadcrumb>
        <h1 class="page-title">{{ category?.name || '知识库' }}</h1>
        <p class="page-subtitle">{{ category?.description || '暂无描述' }}</p>
      </div>
      <div>
        <el-button @click="$router.push('/knowledge')">返回列表</el-button>
        <el-button :icon="Plus" @click="openCatForm(null)">新建子分类</el-button>
      </div>
    </div>

    <!-- 概览 -->
    <div class="stat-cards">
      <div class="stat-card">
        <div class="tile" style="background: linear-gradient(135deg, #4da2ff, #007aff)">
          <el-icon><Document /></el-icon>
        </div>
        <div class="label">直属文档</div>
        <div class="value">{{ category?.doc_count || 0 }}</div>
        <div class="caption">直接归属本分类</div>
      </div>
      <div class="stat-card">
        <div class="tile" style="background: linear-gradient(135deg, #5cd478, #34c759)">
          <el-icon><Files /></el-icon>
        </div>
        <div class="label">含子分类共计</div>
        <div class="value">{{ category?.total_doc_count || 0 }}</div>
        <div class="caption">含全部子孙分类</div>
      </div>
      <div class="stat-card">
        <div class="tile" style="background: linear-gradient(135deg, #ffb340, #ff9500)">
          <el-icon><Folder /></el-icon>
        </div>
        <div class="label">子分类</div>
        <div class="value">{{ category?.children?.length || 0 }}</div>
        <div class="caption">直属下级分类</div>
      </div>
    </div>

    <!-- 子分类 -->
    <section class="inset-group">
      <div class="inset-group-header">子分类</div>
      <div v-if="category?.children?.length" class="sub-list">
        <div v-for="sub in category.children" :key="sub.id" class="inset-row">
          <el-icon class="sub-icon" :size="16"><Folder /></el-icon>
          <div class="sub-main">
            <el-link type="primary" :underline="false" @click="$router.push(`/knowledge/${sub.id}`)">
              {{ sub.name }}
            </el-link>
            <em class="sub-desc">{{ sub.description || '暂无描述' }}</em>
          </div>
          <span class="sub-count">{{ sub.total_doc_count }} 篇</span>
          <div class="sub-ops">
            <el-button text type="primary" size="small" @click="openCatForm(sub)">编辑</el-button>
            <el-button text type="primary" size="small" @click="openCatForm(null, sub.id)">
              加子分类
            </el-button>
            <el-button text type="danger" size="small" @click="openDelete(sub)">删除</el-button>
          </div>
        </div>
      </div>
      <div v-else class="empty-hint">
        还没有子分类
        <el-button text type="primary" size="small" @click="openCatForm(null)">新建一个</el-button>
      </div>
    </section>

    <!-- 文档 -->
    <div class="toolbar doc-toolbar">
      <h3 class="section-title">文档列表</h3>
      <div>
        <el-button
          :disabled="!selectedIds.length"
          @click="openMove(selectedIds)"
        >
          移动 ({{ selectedIds.length }})
        </el-button>
        <el-button type="primary" :icon="Plus" @click="openAddDocs">加入已有文档</el-button>
      </div>
    </div>

    <div v-loading="docLoading" class="table-card">
      <el-table :data="docs" row-key="id" @selection-change="onSelect">
        <el-table-column type="selection" width="50" />
        <el-table-column prop="original_name" label="文件名" min-width="220">
          <template #default="{ row }">
            <el-link type="primary" :underline="false" @click="$router.push(`/documents/${row.id}`)">
              {{ row.original_name }}
            </el-link>
          </template>
        </el-table-column>
        <el-table-column prop="file_type" label="类型" width="90">
          <template #default="{ row }">
            <el-tag size="small" :type="row.file_type === 'pdf' ? 'danger' : 'primary'">
              {{ row.file_type?.toUpperCase() }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="chunk_count" label="切片" width="80" align="center" />
        <el-table-column label="上传时间" width="170">
          <template #default="{ row }">{{ formatTime(row.created_at) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <el-button text type="primary" size="small" @click="openMove([row.id])">移动</el-button>
            <el-button
              text
              type="warning"
              size="small"
              :disabled="isDefault"
              @click="handleMoveOut(row)"
            >
              移出
            </el-button>
          </template>
        </el-table-column>
        <template #empty>
          <el-empty description="该分类下暂无文档" />
        </template>
      </el-table>
      <div v-if="docTotal > pageSize" class="pager">
        <el-pagination
          v-model:current-page="page"
          :page-size="pageSize"
          :total="docTotal"
          layout="total, prev, pager, next"
          @current-change="fetchDocs"
        />
      </div>
    </div>

    <!-- 新建/编辑分类 -->
    <el-dialog v-model="catFormVisible" :title="catDialogTitle" width="440px">
      <el-form label-position="top">
        <el-form-item label="名称">
          <el-input v-model="catForm.name" maxlength="30" show-word-limit />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="catForm.description" type="textarea" :rows="3" />
        </el-form-item>
        <el-form-item v-if="editingCat" label="上级分类">
          <el-tree-select
            v-model="catForm.parent_id"
            :data="parentOptions"
            :props="{ label: 'name', value: 'id', children: 'children' }"
            check-strictly
            clearable
            placeholder="留空则移到顶层"
            style="width: 100%"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="catFormVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="submitCatForm">
          {{ editingCat ? '保存' : '创建' }}
        </el-button>
      </template>
    </el-dialog>

    <!-- 删除子分类 -->
    <el-dialog v-model="deleteVisible" title="删除分类" width="440px">
      <p class="del-text">
        确定删除「<strong>{{ deleteTarget?.name }}</strong>」？
      </p>
      <el-alert
        v-if="(deleteTarget?.total_doc_count || 0) > 0"
        type="warning"
        :closable="false"
        show-icon
        style="margin-bottom: 14px"
      >
        该分类下有 {{ deleteTarget?.total_doc_count }} 篇文档，子分类将一并删除，文档迁移到下面选择的分类。
      </el-alert>
      <el-form label-position="top">
        <el-form-item label="文档迁移到">
          <el-tree-select
            v-model="moveTo"
            :data="moveTargets"
            :props="{ label: 'name', value: 'id', children: 'children' }"
            check-strictly
            style="width: 100%"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="deleteVisible = false">取消</el-button>
        <el-button type="danger" :loading="submitting" @click="handleDelete">确认删除</el-button>
      </template>
    </el-dialog>

    <!-- 加入已有文档 -->
    <el-dialog v-model="addVisible" title="加入已有文档" width="620px">
      <el-input
        v-model="addKeyword"
        placeholder="搜索文件名"
        clearable
        :prefix-icon="Search"
        style="margin-bottom: 12px"
        @input="fetchCandidates"
      />
      <el-table
        :data="candidates"
        height="320"
        v-loading="candLoading"
        @selection-change="onCandSelect"
      >
        <el-table-column type="selection" width="50" />
        <el-table-column prop="original_name" label="文件名" min-width="220" />
        <el-table-column prop="category_name" label="当前分类" width="140" />
        <template #empty>
          <el-empty description="没有可加入的文档" />
        </template>
      </el-table>
      <el-alert
        type="info"
        :closable="false"
        show-icon
        style="margin-top: 12px"
        title="一篇文档只属于一个知识库，加入后将从原分类移出，其向量会同步迁移。"
      />
      <template #footer>
        <el-button @click="addVisible = false">取消</el-button>
        <el-button
          type="primary"
          :disabled="!candSelected.length"
          :loading="submitting"
          @click="handleAddDocs"
        >
          加入 {{ candSelected.length }} 篇
        </el-button>
      </template>
    </el-dialog>

    <!-- 移动文档 -->
    <el-dialog v-model="moveVisible" title="移动文档" width="440px">
      <el-form label-position="top">
        <el-form-item :label="`将 ${movingIds.length} 篇文档移动到`">
          <el-tree-select
            v-model="moveDocTarget"
            :data="allCategories"
            :props="{ label: 'name', value: 'id', children: 'children' }"
            check-strictly
            style="width: 100%"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="moveVisible = false">取消</el-button>
        <el-button
          type="primary"
          :disabled="!moveDocTarget"
          :loading="submitting"
          @click="handleMove"
        >
          确认移动
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Plus, Folder, Document, Files, Search } from '@element-plus/icons-vue'
import {
  getCategory,
  getCategories,
  createCategory,
  updateCategory,
  deleteCategory,
  getDocuments,
  moveDocuments,
} from '@/api/document'

const route = useRoute()
const catId = computed(() => route.params.id)
const isDefault = computed(() => catId.value === 'default')

const loading = ref(false)
const submitting = ref(false)
const category = ref(null)
const allCategories = ref([])

const docs = ref([])
const docTotal = ref(0)
const docLoading = ref(false)
const page = ref(1)
const pageSize = 20
const selectedIds = ref([])

const catFormVisible = ref(false)
const editingCat = ref(null)
const newParentId = ref(null)
const catForm = ref({ name: '', description: '', parent_id: null })

const deleteVisible = ref(false)
const deleteTarget = ref(null)
const moveTo = ref('default')

const addVisible = ref(false)
const addKeyword = ref('')
const candidates = ref([])
const candSelected = ref([])
const candLoading = ref(false)

const moveVisible = ref(false)
const movingIds = ref([])
const moveDocTarget = ref('')

const catDialogTitle = computed(() => {
  if (editingCat.value) return '编辑分类'
  return newParentId.value && newParentId.value !== catId.value
    ? '新建下级分类'
    : `在「${category.value?.name || ''}」下新建子分类`
})

// 编辑时可选的上级：排除自身及其子孙，避免形成环
const parentOptions = computed(() => {
  if (!editingCat.value) return allCategories.value
  return pruneTree(allCategories.value, editingCat.value.id)
})

// 删除时的迁移目标：排除被删分类及其子孙
const moveTargets = computed(() => {
  if (!deleteTarget.value) return allCategories.value
  return pruneTree(allCategories.value, deleteTarget.value.id)
})

function pruneTree(nodes, excludeId) {
  return nodes
    .filter((n) => n.id !== excludeId)
    .map((n) => ({ ...n, children: pruneTree(n.children || [], excludeId) }))
}

function formatTime(iso) {
  if (!iso) return '—'
  return iso.slice(0, 19).replace('T', ' ')
}

async function fetchAll() {
  loading.value = true
  try {
    const [cat, cats] = await Promise.all([getCategory(catId.value), getCategories()])
    category.value = cat
    allCategories.value = cats
  } catch (e) {
    console.error('加载分类失败:', e)
  } finally {
    loading.value = false
  }
  await fetchDocs()
}

async function fetchDocs() {
  docLoading.value = true
  try {
    const res = await getDocuments({
      page: page.value,
      page_size: pageSize,
      category_id: catId.value,
    })
    docs.value = res.items || []
    docTotal.value = res.total || 0
  } catch (e) {
    console.error('加载文档失败:', e)
    docs.value = []
  } finally {
    docLoading.value = false
  }
}

function onSelect(rows) {
  selectedIds.value = rows.map((r) => r.id)
}

// ===== 分类增删改 =====

function openCatForm(target, parentId = null) {
  editingCat.value = target
  newParentId.value = parentId
  if (target) {
    catForm.value = {
      name: target.name,
      description: target.description || '',
      parent_id: target.parent_id || null,
    }
  } else {
    catForm.value = { name: '', description: '', parent_id: null }
  }
  catFormVisible.value = true
}

async function submitCatForm() {
  if (!catForm.value.name.trim()) {
    ElMessage.warning('请输入名称')
    return
  }
  submitting.value = true
  try {
    if (editingCat.value) {
      await updateCategory(editingCat.value.id, {
        name: catForm.value.name,
        description: catForm.value.description,
        parent_id: catForm.value.parent_id || null,
        change_parent: true,
      })
      ElMessage.success('已保存')
    } else {
      // 关键：父分类取当前分类（或指定的子分类），不传就会建成顶级分类
      await createCategory({
        name: catForm.value.name,
        description: catForm.value.description,
        parent_id: newParentId.value || catId.value,
      })
      ElMessage.success('创建成功')
    }
    catFormVisible.value = false
    await fetchAll()
  } catch (e) {
    console.error('保存分类失败:', e)
  } finally {
    submitting.value = false
  }
}

function openDelete(sub) {
  deleteTarget.value = sub
  moveTo.value = catId.value
  deleteVisible.value = true
}

async function handleDelete() {
  submitting.value = true
  try {
    const res = await deleteCategory(deleteTarget.value.id, moveTo.value)
    ElMessage.success(
      res.moved_documents > 0 ? `已删除，${res.moved_documents} 篇文档已迁移` : '已删除',
    )
    deleteVisible.value = false
    await fetchAll()
  } catch (e) {
    console.error('删除分类失败:', e)
  } finally {
    submitting.value = false
  }
}

// ===== 文档归属 =====

function openAddDocs() {
  addKeyword.value = ''
  candSelected.value = []
  addVisible.value = true
  fetchCandidates()
}

async function fetchCandidates() {
  candLoading.value = true
  try {
    const res = await getDocuments({
      page: 1,
      page_size: 200,
      keyword: addKeyword.value || undefined,
    })
    // 只列出不在当前分类的文档
    candidates.value = (res.items || []).filter((d) => d.category_id !== catId.value)
  } catch (e) {
    console.error('加载候选文档失败:', e)
    candidates.value = []
  } finally {
    candLoading.value = false
  }
}

function onCandSelect(rows) {
  candSelected.value = rows.map((r) => r.id)
}

async function handleAddDocs() {
  submitting.value = true
  try {
    const res = await moveDocuments(candSelected.value, catId.value)
    ElMessage.success(`已加入 ${res.moved_count} 篇文档`)
    addVisible.value = false
    await fetchAll()
  } catch (e) {
    console.error('加入文档失败:', e)
  } finally {
    submitting.value = false
  }
}

function openMove(ids) {
  movingIds.value = ids
  moveDocTarget.value = ''
  moveVisible.value = true
}

async function handleMove() {
  submitting.value = true
  try {
    const res = await moveDocuments(movingIds.value, moveDocTarget.value)
    ElMessage.success(`已移动 ${res.moved_count} 篇文档`)
    moveVisible.value = false
    selectedIds.value = []
    await fetchAll()
  } catch (e) {
    console.error('移动文档失败:', e)
  } finally {
    submitting.value = false
  }
}

async function handleMoveOut(row) {
  try {
    await moveDocuments([row.id], 'default')
    ElMessage.success('已移出到默认分类')
    await fetchAll()
  } catch (e) {
    console.error('移出文档失败:', e)
  }
}

watch(catId, (id) => {
  if (id) {
    page.value = 1
    selectedIds.value = []
    fetchAll()
  }
}, { immediate: true })
</script>

<style scoped>
.crumb {
  margin-bottom: 6px;
}

.sub-list {
  padding-bottom: 4px;
}

.sub-icon {
  color: var(--ios-orange);
  flex-shrink: 0;
}

.sub-main {
  display: flex;
  flex-direction: column;
  gap: 2px;
  min-width: 0;
}

.sub-desc {
  font-size: var(--fs-footnote);
  font-style: normal;
  color: var(--label-tertiary);
}

.sub-count {
  margin-left: auto;
  font-size: var(--fs-subhead);
  color: var(--label-secondary);
  font-variant-numeric: tabular-nums;
  flex-shrink: 0;
}

.sub-ops {
  flex-shrink: 0;
}

.empty-hint {
  padding: 4px 20px 18px;
  font-size: var(--fs-subhead);
  color: var(--label-tertiary);
}

.doc-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin: 22px 2px 12px;
}

.section-title {
  margin: 0;
  font-size: var(--fs-title3, 18px);
  font-weight: var(--fw-semibold);
  letter-spacing: var(--tracking-tight);
  color: var(--label-primary);
}

.pager {
  display: flex;
  justify-content: flex-end;
  padding: 12px 16px;
}

.del-text {
  margin: 0 0 12px;
  font-size: var(--fs-body);
  color: var(--label-primary);
}
</style>
