<!-- 工单详情页 —— 顶部返回 + 基本信息 + AI 建议 + 相似工单/知识库 -->
<template>
  <div class="detail-page" v-loading="loading">
    <!-- 顶部返回与标题 -->
    <div class="detail-top">
      <button class="back-btn" @click="$router.back()">
        <el-icon><ArrowLeft /></el-icon>
        <span>返回</span>
      </button>

      <div class="detail-heading">
        <div class="heading-main">
          <span class="ticket-no">#{{ ticket.id }}</span>
          <h2>{{ ticket.title || '工单详情' }}</h2>
        </div>
        <div class="heading-tags">
          <span :class="['status-pill', statusClass[ticket.status] || 'closed']">
            {{ statusLabel[ticket.status] || ticket.status || '-' }}
          </span>
          <span v-if="ticket.faultType" class="fault-chip">
            {{ faultLabel(ticket.faultType) }}
          </span>
        </div>
      </div>
    </div>

    <div v-if="ticket" class="detail-grid">
      <!-- 左列：基本信息与处理结果 -->
      <div class="col-main">
        <section class="panel">
          <div class="panel-head">
            <span class="panel-icon"><el-icon><Document /></el-icon></span>
            <h3>基本信息</h3>
          </div>

          <div class="info-grid">
            <div class="info-item">
              <span class="info-label">故障类型</span>
              <span class="info-value">{{ faultLabel(ticket.faultType) || '未识别' }}</span>
            </div>
            <div class="info-item">
              <span class="info-label">状态</span>
              <!-- 管理员视角：可修改状态下拉框 -->
              <el-select
                v-if="isAdmin"
                v-model="ticket.status"
                size="small"
                style="width: 130px"
                @change="onSave"
              >
                <el-option label="待处理" value="PENDING" />
                <el-option label="处理中" value="PROCESSING" />
                <el-option label="已解决" value="RESOLVED" />
                <el-option label="已关闭" value="CLOSED" />
              </el-select>
              <!-- 非管理员视角：只读显示 -->
              <span v-else class="info-value">{{ statusLabel[ticket.status] }}</span>
            </div>
            <div class="info-item">
              <span class="info-label">提交人ID</span>
              <span class="info-value mono">{{ ticket.submitterId }}</span>
            </div>
            <div class="info-item">
              <span class="info-label">提交时间</span>
              <span class="info-value">{{ ticket.createTime }}</span>
            </div>
          </div>

          <div class="desc-block">
            <span class="info-label">故障描述</span>
            <p class="desc-text">{{ ticket.description || '暂无描述' }}</p>
          </div>
        </section>

        <section class="panel">
          <div class="panel-head">
            <span class="panel-icon emerald"><el-icon><CircleCheck /></el-icon></span>
            <h3>处理结果</h3>
          </div>

          <!-- 管理员视角：可编辑 -->
          <template v-if="isAdmin">
            <el-input
              v-model="resolution"
              type="textarea"
              :rows="4"
              placeholder="请填写处理结果"
              @blur="onSave"
            />
            <div class="save-hint">
              <el-icon><InfoFilled /></el-icon>
              <span>修改状态或处理结果后会自动保存</span>
            </div>
          </template>
          <!-- 非管理员视角：只读显示 -->
          <p v-else class="resolution-text">{{ resolution || '暂无处理结果' }}</p>
        </section>
      </div>

      <!-- 右列：AI 建议 + 相似工单 + 知识库 -->
      <div class="col-side">
        <!-- AI 初步建议 -->
        <section class="ai-panel">
          <div class="ai-head">
            <span class="ai-icon"><el-icon><MagicStick /></el-icon></span>
            <div>
              <h3>AI 初步建议</h3>
              <span>由 AI Agent 根据故障描述自动生成</span>
            </div>
          </div>
          <p v-if="ticket.aiSuggestion" class="ai-text">{{ ticket.aiSuggestion }}</p>
          <p v-else class="ai-empty">暂无 AI 建议</p>
        </section>

        <!-- 相似历史工单 -->
        <section class="panel">
          <div class="panel-head">
            <span class="panel-icon amber"><el-icon><Tickets /></el-icon></span>
            <h3>相似历史工单</h3>
            <span class="panel-count">{{ similarTickets.length }}</span>
          </div>

          <div v-if="similarTickets.length" class="match-list">
            <div v-for="s in similarTickets" :key="'t-' + s.id" class="match-item">
              <div class="match-head">
                <span class="match-id">#{{ s.id }}</span>
                <span class="match-title">{{ s.title }}</span>
                <span class="score-chip">相似度 {{ scoreText(s.score) }}%</span>
              </div>
              <p class="match-content">{{ s.content }}</p>
              <div class="score-bar">
                <span :style="{ width: scorePercent(s.score) + '%' }"></span>
              </div>
            </div>
          </div>
          <el-empty v-else description="暂无相似历史工单（可多提交几条工单试试）" :image-size="64" />
        </section>

        <!-- 知识库参考 -->
        <section class="panel">
          <div class="panel-head">
            <span class="panel-icon emerald"><el-icon><Collection /></el-icon></span>
            <h3>知识库参考</h3>
            <span class="panel-count">{{ similarKnowledge.length }}</span>
          </div>

          <div v-if="similarKnowledge.length" class="match-list">
            <div v-for="(s, i) in similarKnowledge" :key="'k-' + i" class="match-item">
              <div class="match-head">
                <span class="match-title">{{ s.title }}</span>
                <span class="score-chip success">相似度 {{ scoreText(s.score) }}%</span>
              </div>
              <p class="match-content">{{ s.content }}</p>
              <div class="score-bar success">
                <span :style="{ width: scorePercent(s.score) + '%' }"></span>
              </div>
            </div>
          </div>
          <el-empty v-else description="暂无知识库命中" :image-size="64" />
        </section>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { useRoute } from 'vue-router'
import { getTicket, updateTicket } from '@/api/ticket'

const route = useRoute()

// 状态/分类 中文映射
const statusLabel = { PENDING: '待处理', PROCESSING: '处理中', RESOLVED: '已解决', CLOSED: '已关闭' }
const statusClass = { PENDING: 'pending', PROCESSING: 'processing', RESOLVED: 'resolved', CLOSED: 'closed' }
const categoryLabel = { network: '网络', hardware: '硬件', software: '软件', account: '账号' }
const faultLabel = (v) => categoryLabel[v] || v || ''

// 用户信息
const user = JSON.parse(localStorage.getItem('ticket_user') || '{}')
const isAdmin = computed(() => user?.role === 'admin')

// 工单详情
const ticket = ref({})

// 处理结果 —— 独立 ref
const resolution = ref('')

// 加载状态
const loading = ref(false)

// 解析相似历史工单（后端返回 JSON 字符串）
const similarTickets = computed(() => {
  try {
    return JSON.parse(ticket.value.similarTickets || '[]')
  } catch (e) {
    return []
  }
})

// 解析知识库参考（后端返回 JSON 字符串）
const similarKnowledge = computed(() => {
  try {
    return JSON.parse(ticket.value.similarKnowledge || '[]')
  } catch (e) {
    return []
  }
})

// 相似度展示工具
const scorePercent = (score) => {
  const n = Number(score) || 0
  const pct = n <= 1 ? n * 100 : n
  return Math.max(0, Math.min(100, Math.round(pct)))
}
const scoreText = (score) => {
  const n = Number(score) || 0
  return n <= 1 ? n.toFixed(2) : n
}

// 保存处理结果
const onSave = async () => {
  try {
    await updateTicket(route.params.id, {
      status: ticket.value.status,
      resolution: resolution.value,
    })
    ElMessage.success('已保存')
  } catch (e) {
    ElMessage.error('保存工单失败')
  }
}

const load = async () => {
  loading.value = true
  try {
    const res = await getTicket(route.params.id)
    console.log(res, 'res')
    ticket.value = res
    // 初始化处理结果为工单当前处理结果
    resolution.value = res.resolution || ''
  } catch (e) {
    ElMessage.error('获取工单详情失败')
  } finally {
    loading.value = false
  }
}

onMounted(load)
</script>

<style scoped>
.detail-page {
  min-height: 200px;
}

/* 顶部 */
.detail-top {
  margin-bottom: 18px;
}
.back-btn {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 5px 10px 5px 8px;
  margin-left: -8px;
  border-radius: 8px;
  font-size: 13px;
  color: var(--slate-500);
  transition: all 0.2s ease;
}
.back-btn:hover {
  color: var(--ink-900);
  background: #e8edf4;
}
.detail-heading {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  flex-wrap: wrap;
  margin-top: 8px;
}
.heading-main {
  display: flex;
  align-items: baseline;
  gap: 10px;
  min-width: 0;
}
.ticket-no {
  font-family: var(--font-mono);
  font-size: 15px;
  font-weight: 700;
  color: var(--primary);
  flex-shrink: 0;
}
.heading-main h2 {
  font-size: 21px;
  font-weight: 700;
  color: var(--ink-900);
  letter-spacing: -0.01em;
  margin: 0;
}
.heading-tags {
  display: flex;
  align-items: center;
  gap: 8px;
}
.fault-chip {
  display: inline-flex;
  padding: 3px 10px;
  border-radius: 99px;
  font-size: 12.5px;
  font-weight: 500;
  color: var(--ink-700);
  background: #e8edf4;
}

/* 布局 */
.detail-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.15fr) minmax(0, 1fr);
  gap: 20px;
  align-items: start;
}
.col-main,
.col-side {
  display: flex;
  flex-direction: column;
  gap: 18px;
  min-width: 0;
}

/* 面板 */
.panel {
  background: #fff;
  border: 1px solid var(--line-soft);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-sm);
  padding: 22px 24px;
}
.panel-head {
  display: flex;
  align-items: center;
  gap: 9px;
  margin-bottom: 18px;
}
.panel-icon {
  width: 30px;
  height: 30px;
  border-radius: 9px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 15px;
  color: var(--primary-dark);
  background: var(--primary-soft);
  flex-shrink: 0;
}
.panel-icon.emerald {
  color: #047857;
  background: #d1fae5;
}
.panel-icon.amber {
  color: #b45309;
  background: #fef3c7;
}
.panel-head h3 {
  font-size: 15px;
  font-weight: 700;
  color: var(--ink-900);
}
.panel-count {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 20px;
  height: 20px;
  padding: 0 6px;
  border-radius: 99px;
  font-size: 11px;
  font-weight: 600;
  color: var(--slate-500);
  background: #f1f5f9;
}

/* 基本信息 */
.info-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px 20px;
  padding-bottom: 18px;
  border-bottom: 1px solid var(--line-soft);
}
.info-item {
  display: flex;
  flex-direction: column;
  gap: 5px;
  min-width: 0;
}
.info-label {
  font-size: 12px;
  color: var(--slate-400);
  letter-spacing: 0.02em;
}
.info-value {
  font-size: 14px;
  font-weight: 500;
  color: var(--ink-900);
}
.info-value.mono {
  font-family: var(--font-mono);
  font-size: 13px;
}

.desc-block {
  padding-top: 16px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.desc-text {
  margin: 0;
  padding: 13px 15px;
  border-radius: 11px;
  background: #f8fafc;
  border: 1px solid var(--line-soft);
  font-size: 14px;
  line-height: 1.75;
  color: var(--ink-800);
  white-space: pre-wrap;
  word-break: break-word;
}
.resolution-text {
  margin: 0;
  padding: 13px 15px;
  border-radius: 11px;
  background: #ecfdf5;
  border: 1px solid #d1fae5;
  font-size: 14px;
  line-height: 1.75;
  color: #065f46;
  white-space: pre-wrap;
  word-break: break-word;
}
.save-hint {
  display: flex;
  align-items: center;
  gap: 5px;
  margin-top: 10px;
  font-size: 12px;
  color: var(--slate-400);
}

/* AI 建议面板 */
.ai-panel {
  position: relative;
  border-radius: var(--radius-lg);
  padding: 22px 24px;
  background:
    radial-gradient(360px 180px at 100% 0%, rgba(99, 102, 241, 0.22), transparent 70%),
    linear-gradient(150deg, #0f172a 0%, #16243d 100%);
  color: #e2e8f0;
  overflow: hidden;
  box-shadow: var(--shadow-md);
}
.ai-head {
  display: flex;
  align-items: center;
  gap: 11px;
  margin-bottom: 14px;
}
.ai-icon {
  width: 34px;
  height: 34px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  background: linear-gradient(135deg, #0ea5e9, #6366f1);
  box-shadow: 0 6px 14px -4px rgba(14, 165, 233, 0.55);
  flex-shrink: 0;
}
.ai-head h3 {
  font-size: 15px;
  font-weight: 700;
  color: #fff;
}
.ai-head span {
  font-size: 11.5px;
  color: #7c8ba1;
}
.ai-text {
  margin: 0;
  font-size: 14px;
  line-height: 1.8;
  color: #cbd5e1;
  white-space: pre-wrap;
}
.ai-empty {
  margin: 0;
  font-size: 13px;
  color: #64748b;
}

/* 相似项 */
.match-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.match-item {
  padding: 12px 14px;
  border-radius: 12px;
  background: #fcfdfe;
  border: 1px solid var(--line-soft);
  transition: all 0.2s ease;
}
.match-item:hover {
  border-color: #bae6fd;
  box-shadow: var(--shadow-sm);
}
.match-head {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}
.match-id {
  font-family: var(--font-mono);
  font-size: 12px;
  color: var(--slate-500);
}
.match-title {
  font-size: 13.5px;
  font-weight: 600;
  color: var(--ink-900);
  flex: 1;
  min-width: 0;
}
.score-chip {
  font-size: 11.5px;
  font-weight: 600;
  padding: 2px 8px;
  border-radius: 99px;
  color: #b45309;
  background: #fef3c7;
}
.score-chip.success {
  color: #047857;
  background: #d1fae5;
}
.match-content {
  margin: 6px 0 10px;
  font-size: 12.5px;
  color: var(--slate-600);
  line-height: 1.65;
  white-space: pre-wrap;
}
.score-bar {
  height: 4px;
  border-radius: 99px;
  background: #f1f5f9;
  overflow: hidden;
}
.score-bar span {
  display: block;
  height: 100%;
  border-radius: 99px;
  background: linear-gradient(90deg, #fbbf24, #f59e0b);
}
.score-bar.success span {
  background: linear-gradient(90deg, #34d399, #10b981);
}

@media (max-width: 1080px) {
  .detail-grid {
    grid-template-columns: 1fr;
  }
}
@media (max-width: 640px) {
  .info-grid {
    grid-template-columns: 1fr;
  }
}
</style>
