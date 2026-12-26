<!-- 工单列表页 —— 标题行 + 搜索条件 + 表格 + 分页 -->
<template>
  <div class="ticket-list-page">
    <!-- 页面头 -->
    <div class="page-head">
      <div>
        <h2>工单列表</h2>
        <p class="page-sub">查看、筛选并跟进所有 IT 运维工单</p>
      </div>
      <el-button type="primary" @click="$router.push('/ticket/submit')">
        <el-icon style="margin-right: 6px"><Plus /></el-icon>
        新建工单
      </el-button>
    </div>

    <!-- 搜索栏 -->
    <div class="filter-card">
      <el-form :inline="true" :model="query" class="search-bar" @submit.prevent>
        <el-form-item label="状态">
          <el-select v-model="query.status" placeholder="全部状态" clearable style="width: 160px">
            <el-option label="待处理" value="PENDING" />
            <el-option label="处理中" value="PROCESSING" />
            <el-option label="已解决" value="RESOLVED" />
            <el-option label="已关闭" value="CLOSED" />
          </el-select>
        </el-form-item>
        <el-form-item label="提交时间">
          <el-date-picker
            v-model="query.dateRange"
            type="daterange"
            value-format="YYYY-MM-DD"
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            style="width: 260px"
          />
        </el-form-item>
        <el-form-item class="filter-actions">
          <el-button type="primary" @click="onSearch">
            <el-icon style="margin-right: 5px"><Search /></el-icon>
            查询
          </el-button>
          <el-button @click="onReset">
            <el-icon style="margin-right: 5px"><Refresh /></el-icon>
            重置
          </el-button>
        </el-form-item>
      </el-form>
    </div>

    <!-- 表格卡片 -->
    <div class="table-card">
      <div class="table-head">
        <div class="table-title">
          工单记录
          <span class="count-badge">{{ total }}</span>
        </div>
        <div class="table-legend">
          <span class="status-pill pending">待处理</span>
          <span class="status-pill processing">处理中</span>
          <span class="status-pill resolved">已解决</span>
          <span class="status-pill closed">已关闭</span>
        </div>
      </div>

      <el-table :data="list" v-loading="loading" class="ticket-table">
        <el-table-column prop="id" label="ID" width="82">
          <template #default="{ row }">
            <span class="id-cell">#{{ row.id }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="title" label="标题" min-width="220">
          <template #default="{ row }">
            <span class="title-cell">{{ row.title }}</span>
          </template>
        </el-table-column>
        <el-table-column label="类型" width="110">
          <template #default="{ row }">
            <span v-if="row.faultType" class="type-chip">{{ row.faultType }}</span>
            <span v-else class="muted">-</span>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="120">
          <template #default="{ row }">
            <span :class="['status-pill', statusClass[row.status] || 'closed']">
              {{ statusLabel[row.status] || row.status }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="createTime" label="提交时间" width="190">
          <template #default="{ row }">
            <span class="time-cell">
              <el-icon><Clock /></el-icon>
              {{ row.createTime }}
            </span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="110" align="right">
          <template #default="{ row }">
            <button class="detail-btn" @click="$router.push(`/ticket/${row.id}`)">
              详情
              <el-icon><ArrowRight /></el-icon>
            </button>
          </template>
        </el-table-column>

        <template #empty>
          <el-empty description="暂无工单数据" :image-size="90" />
        </template>
      </el-table>

      <!-- 分页 -->
      <div class="pager">
        <el-pagination
          v-model:current-page="page"
          v-model:page-size="size"
          :page-sizes="[10, 20, 50]"
          layout="total, sizes, prev, pager, next"
          :total="total"
          @current-change="load"
          @size-change="onSearch"
        />
      </div>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref, onMounted } from 'vue'
import { listTickets } from '@/api/ticket'

// 搜索表单：status 单选，dateRange 为 [开始日期, 结束日期]（YYYY-MM-DD）
const query = reactive({ status: '', dateRange: [] })

// 列表数据
const list = ref([])

// 分页与加载状态
const total = ref(6)
const page = ref(1)
const size = ref(10)
const loading = ref(false)

// 状态文案映射
const statusLabel = {
  PENDING: '待处理',
  PROCESSING: '处理中',
  RESOLVED: '已解决',
  CLOSED: '已关闭',
}

// 状态样式映射
const statusClass = {
  PENDING: 'pending',
  PROCESSING: 'processing',
  RESOLVED: 'resolved',
  CLOSED: 'closed',
}

// 查询 / 切换每页条数：回到第 1 页
const onSearch = () => {
  page.value = 1
  load()
}

// 重置：清空搜索条件后触发查询
const onReset = () => {
  query.status = ''
  query.dateRange = []
  onSearch()
}

// 调用列表接口获取数据
const load = async () => {
  loading.value = true
  try {
    const [dateFrom, dateTo] = query.dateRange
    const res = await listTickets({
      page: page.value,
      size: size.value,
      status: query.status,
      dateFrom,
      dateTo,
    })
    list.value = res.list || []
    total.value = res.total || 0
  } finally {
    loading.value = false
  }
}

onMounted(load)
</script>

<style scoped>
.filter-card {
  background: #fff;
  border: 1px solid var(--line-soft);
  border-radius: var(--radius-lg);
  padding: 18px 20px 0;
  box-shadow: var(--shadow-sm);
  margin-bottom: 18px;
}
.search-bar {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-end;
}
.search-bar :deep(.el-form-item) {
  margin-bottom: 18px;
  margin-right: 18px;
}
.search-bar :deep(.el-form-item__label) {
  font-size: 13px;
  color: var(--slate-500);
}

.table-card {
  background: #fff;
  border: 1px solid var(--line-soft);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-sm);
  padding: 20px 22px 18px;
}
.table-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 14px;
  flex-wrap: wrap;
}
.table-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 15px;
  font-weight: 700;
  color: var(--ink-900);
}
.count-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 22px;
  height: 22px;
  padding: 0 7px;
  border-radius: 99px;
  font-size: 12px;
  font-weight: 600;
  color: var(--primary-dark);
  background: var(--primary-soft);
}
.table-legend {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}
.table-legend .status-pill {
  font-size: 11.5px;
  padding: 2px 8px;
}

.ticket-table {
  width: 100%;
}
.id-cell {
  font-family: var(--font-mono);
  font-size: 12.5px;
  font-weight: 600;
  color: var(--slate-500);
}
.title-cell {
  font-weight: 600;
  color: var(--ink-900);
}
.type-chip {
  display: inline-flex;
  align-items: center;
  padding: 2px 9px;
  border-radius: 6px;
  font-size: 12px;
  font-weight: 500;
  color: var(--ink-700);
  background: #f1f5f9;
  border: 1px solid var(--line-soft);
}
.muted {
  color: var(--slate-400);
}
.time-cell {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  font-size: 12.5px;
  color: var(--slate-500);
  font-variant-numeric: tabular-nums;
}
.time-cell .el-icon {
  color: var(--slate-400);
}

.detail-btn {
  display: inline-flex;
  align-items: center;
  gap: 3px;
  padding: 5px 11px;
  border-radius: 8px;
  font-size: 12.5px;
  font-weight: 600;
  color: var(--primary-dark);
  background: transparent;
  transition: all 0.2s ease;
}
.detail-btn:hover {
  background: var(--primary-soft);
  gap: 6px;
}

.pager {
  display: flex;
  justify-content: flex-end;
  margin-top: 16px;
}
</style>
