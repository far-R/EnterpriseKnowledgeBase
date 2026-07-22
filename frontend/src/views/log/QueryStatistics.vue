<template>
  <div>
    <div class="page-header">
      <h2>问答统计</h2>
    </div>

    <div class="stat-cards">
      <div class="stat-card">
        <div class="label">总问答次数</div>
        <div class="value">{{ stats.total_queries }}</div>
      </div>
      <div class="stat-card">
        <div class="label">活跃用户数</div>
        <div class="value">{{ stats.unique_users }}</div>
      </div>
    </div>

    <div class="page-container" style="margin-top: 16px">
      <h3 style="margin-top: 0">热门问题 TOP 10</h3>
      <el-table v-if="stats.top_questions?.length > 0" :data="stats.top_questions" stripe>
        <el-table-column type="index" label="排名" width="60" />
        <el-table-column prop="question" label="问题" min-width="400" />
        <el-table-column prop="count" label="提问次数" width="100" align="center">
          <template #default="{ row }">
            <el-tag type="primary">{{ row.count }}</el-tag>
          </template>
        </el-table-column>
      </el-table>
      <el-empty v-else description="暂无问答数据" />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getQueryStats } from '@/api/log'

const stats = ref({
  total_queries: 0,
  unique_users: 0,
  avg_time_cost: 0,
  top_questions: [],
})

onMounted(async () => {
  try {
    stats.value = await getQueryStats()
  } catch {
    // ignore
  }
})
</script>
