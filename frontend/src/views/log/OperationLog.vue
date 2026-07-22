<template>
  <div class="page-container">
    <div class="page-header">
      <h2>操作日志</h2>
    </div>

    <el-form :inline="true" size="small" @submit.prevent="fetchLogs">
      <el-form-item label="操作类型">
        <el-select v-model="filters.action" clearable placeholder="全部" style="width: 140px">
          <el-option label="登录" value="auth:login" />
          <el-option label="上传文档" value="document:upload" />
          <el-option label="删除文档" value="document:delete" />
          <el-option label="更新文档" value="document:update" />
          <el-option label="归档文档" value="document:archive" />
        </el-select>
      </el-form-item>
      <el-form-item label="日期">
        <el-date-picker v-model="dateRange" type="daterange" range-separator="至" start-placeholder="开始日期" end-placeholder="结束日期" />
      </el-form-item>
      <el-form-item>
        <el-button type="primary" @click="fetchLogs">查询</el-button>
      </el-form-item>
    </el-form>

    <el-table :data="logs" stripe v-loading="loading">
      <el-table-column prop="created_at" label="时间" width="160" />
      <el-table-column prop="username" label="操作人" width="120" />
      <el-table-column prop="action" label="操作" width="140">
        <template #default="{ row }">
          <el-tag size="small">{{ row.action }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="target" label="目标" min-width="200" />
      <el-table-column prop="detail" label="详情" min-width="300" />
      <el-table-column prop="ip_address" label="IP" width="140" />
    </el-table>

    <div style="margin-top: 16px; display: flex; justify-content: flex-end">
      <el-pagination
        v-model:current-page="page"
        :page-size="pageSize"
        :total="total"
        layout="total, prev, pager, next"
        @current-change="fetchLogs"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { getOperationLogs } from '@/api/log'

const logs = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(20)
const loading = ref(false)
const dateRange = ref(null)

const filters = reactive({
  action: '',
})

async function fetchLogs() {
  loading.value = true
  try {
    const params = {
      page: page.value,
      page_size: pageSize.value,
      action: filters.action || undefined,
      start_date: dateRange.value?.[0]?.toISOString(),
      end_date: dateRange.value?.[1]?.toISOString(),
    }
    const res = await getOperationLogs(params)
    logs.value = res.items || []
    total.value = res.total || 0
  } catch {
    logs.value = []
  } finally {
    loading.value = false
  }
}

// 初始加载
fetchLogs()
</script>
