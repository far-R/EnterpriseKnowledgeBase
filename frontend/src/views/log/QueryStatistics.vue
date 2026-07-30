<template>
  <div>
    <div class="page-header">
      <div>
        <h1 class="page-title">问答统计</h1>
      </div>
    </div>

    <!-- 统计 Widget -->
    <div class="stat-cards">
      <div class="stat-card">
        <div class="tile" style="background: linear-gradient(135deg, #4da2ff, #007aff)">
          <el-icon><ChatLineSquare /></el-icon>
        </div>
        <div class="label">总问答次数</div>
        <div class="value">{{ stats.total_queries }}</div>
        <div class="caption">累计提问</div>
      </div>
      <div class="stat-card">
        <div class="tile" style="background: linear-gradient(135deg, #5cd478, #34c759)">
          <el-icon><UserFilled /></el-icon>
        </div>
        <div class="label">活跃用户数</div>
        <div class="value">{{ stats.unique_users }}</div>
        <div class="caption">提过问题的用户</div>
      </div>
    </div>

    <section class="inset-group">
      <div class="inset-group-header">热门问题 TOP 10</div>
      <div style="padding: 0 20px 16px">
        <el-table
          v-if="stats.top_questions?.length > 0"
          :data="stats.top_questions"
          style="width: 100%"
        >
          <el-table-column type="index" label="#" width="50" />
          <el-table-column prop="question" label="问题" min-width="400" />
          <el-table-column prop="count" label="提问次数" width="100" align="center">
            <template #default="{ row }">
              <el-tag type="primary">{{ row.count }}</el-tag>
            </template>
          </el-table-column>
        </el-table>
        <el-empty v-else description="暂无问答数据" />
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ChatLineSquare, UserFilled } from '@element-plus/icons-vue'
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
