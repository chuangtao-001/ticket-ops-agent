<!-- 提交工单页 —— 表单 + AI 分析结果区 -->
<template>
  <div class="submit-page">
    <!-- 页面头 -->
    <div class="page-head">
      <div>
        <h2>提交工单</h2>
        <p class="page-sub">提交后 AI Agent 会自动分析你的故障描述，并返回建议与相似历史工单</p>
      </div>
    </div>

    <div class="submit-layout">
      <!-- 主表单卡片 -->
      <div class="form-card">
        <el-form
          :model="form"
          label-position="top"
          v-loading="loading"
          class="submit-form"
          @submit.prevent
        >
          <el-form-item label="故障类型">
            <p class="field-hint">若不确定可不选，AI 会自动识别</p>
            <div class="type-grid">
              <button
                v-for="t in faultTypes"
                :key="t.value"
                type="button"
                :class="['type-card', { active: form.faultType === t.value }]"
                :style="{ '--type-color': t.color, '--type-soft': t.soft }"
                @click="toggleType(t.value)"
              >
                <span class="type-icon">
                  <el-icon :size="20"><component :is="t.icon" /></el-icon>
                </span>
                <span class="type-text">
                  <strong>{{ t.label }}</strong>
                  <span>{{ t.desc }}</span>
                </span>
                <el-icon class="type-check"><CircleCheck /></el-icon>
              </button>
            </div>
          </el-form-item>

          <el-form-item label="标题" required>
            <el-input
              v-model="form.title"
              size="large"
              maxlength="80"
              show-word-limit
              placeholder="如：电脑无法连接公司内网"
            />
          </el-form-item>

          <el-form-item label="故障描述" required>
            <el-input
              v-model="form.description"
              type="textarea"
              :rows="7"
              maxlength="1000"
              show-word-limit
              placeholder="详细描述现象、出现时间、已尝试的操作（描述越详细，AI 建议越准确）"
            />
          </el-form-item>

          <div class="form-actions">
            <el-button type="primary" size="large" :loading="loading" @click="onSubmit">
              <el-icon style="margin-right: 6px"><MagicStick /></el-icon>
              提交并让 AI 分析
            </el-button>
            <el-button size="large" @click="resetForm">重置</el-button>
          </div>
        </el-form>
      </div>

      <!-- 侧边提示卡片 -->
      <aside class="tip-card">
        <div class="tip-head">
          <span class="tip-icon"><el-icon><Lightning /></el-icon></span>
          <span class="tip-title">写好故障描述的技巧</span>
        </div>
        <ul class="tip-list">
          <li>
            <span class="tip-num">1</span>
            <div>
              <strong>现象是什么</strong>
              <span>例如：无法打开网页、提示 DNS 解析失败</span>
            </div>
          </li>
          <li>
            <span class="tip-num">2</span>
            <div>
              <strong>什么时候开始的</strong>
              <span>例如：今天上午更新系统后出现</span>
            </div>
          </li>
          <li>
            <span class="tip-num">3</span>
            <div>
              <strong>已经尝试过什么</strong>
              <span>例如：已重启路由器、已清理 DNS 缓存</span>
            </div>
          </li>
        </ul>
        <div class="tip-foot">
          <el-icon><InfoFilled /></el-icon>
          <span>提交后会自动跳转到工单详情页，可查看完整 AI 分析结果。</span>
        </div>
      </aside>
    </div>

    <!-- AI 分析结果区：仅在提交后显示 -->
    <transition name="result">
      <div v-if="result" class="result-section">
        <div class="result-title">
          <span class="result-title-icon"><el-icon><MagicStick /></el-icon></span>
          <h3>AI 分析结果</h3>
        </div>

        <div class="result-grid">
          <div class="result-card">
            <div class="result-label">识别故障类型</div>
            <span class="type-chip-lg">{{ faultLabel(result.fault_type) }}</span>
          </div>
          <div class="result-card suggestion-card">
            <div class="result-label">初步建议</div>
            <p class="suggestion-text">{{ result.suggestion }}</p>
          </div>
        </div>

        <div class="result-section-block">
          <div class="block-head">
            <el-icon><Tickets /></el-icon>
            <h4>相似历史工单</h4>
            <span class="block-count">{{ result.similar_tickets.length }}</span>
          </div>
          <div v-if="result.similar_tickets.length" class="match-list">
            <div v-for="s in result.similar_tickets" :key="'t-' + s.id" class="match-item">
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
          <el-empty v-else description="暂无相似历史工单" :image-size="64" />
        </div>

        <div class="result-section-block">
          <div class="block-head">
            <el-icon><Collection /></el-icon>
            <h4>知识库参考</h4>
            <span class="block-count">{{ result.similar_knowledge.length }}</span>
          </div>
          <div v-if="result.similar_knowledge.length" class="match-list">
            <div v-for="(s, i) in result.similar_knowledge" :key="'k-' + i" class="match-item">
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
        </div>
      </div>
    </transition>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import { submitTicket, getTicket } from '@/api/ticket'
import { useRouter } from 'vue-router'

const router = useRouter()

// 表单数据 —— 初始为空，由用户填写
const form = ref({ title: '', description: '', faultType: '' })

// 提交加载状态
const loading = ref(false)

// AI 分析结果 —— 初始为空，结果区隐藏
const result = ref(null)

// 故障类型选项
const faultTypes = [
  { value: 'network', label: '网络', desc: '断网、DNS、VPN 等', icon: 'Connection', color: '#0ea5e9', soft: '#eff9fe' },
  { value: 'hardware', label: '硬件', desc: '电脑、显示器、外设', icon: 'Monitor', color: '#f59e0b', soft: '#fffbeb' },
  { value: 'software', label: '软件', desc: '系统、应用、驱动', icon: 'Setting', color: '#6366f1', soft: '#eef2ff' },
  { value: 'account', label: '账号', desc: '登录、权限、密码', icon: 'User', color: '#10b981', soft: '#ecfdf5' },
]

// 故障类型中文映射
const faultLabelMap = { network: '网络', hardware: '硬件', software: '软件', account: '账号' }
const faultLabel = (v) => faultLabelMap[v] || v || '未识别'

// 选择 / 取消选择故障类型
const toggleType = (val) => {
  form.value.faultType = form.value.faultType === val ? '' : val
}

// 重置表单
const resetForm = () => {
  form.value = { title: '', description: '', faultType: '' }
}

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

// 提交：非空校验后调用接口
const onSubmit = async () => {
  if (!form.value.title || !form.value.description) {
    ElMessage.warning('请填写完整')
    return
  }
  const ticket = await submitTicket(form.value)
  const detail = await getTicket(ticket.id)
  console.log(detail)
  result.value = {
    fault_type: detail.faultType,
    suggestion: detail.aiSuggestion,
    similar_tickets: detail.similarTickets ? JSON.parse(detail.similarTickets) : [],
    similar_knowledge: detail.similarKnowledge ? JSON.parse(detail.similarKnowledge) : [],
  }

  ElMessage.success('工单已提交，工单号 #' + ticket.id)
  // 跳转到工单详情页
  setTimeout(() => {
    router.push(`/ticket/${ticket.id}`)
  }, 1200)
}
</script>

<style scoped>
.submit-layout {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 300px;
  gap: 20px;
  align-items: start;
}
.form-card {
  background: #fff;
  border: 1px solid var(--line-soft);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-sm);
  padding: 26px 28px 8px;
}
.submit-form :deep(.el-form-item__label) {
  font-weight: 600;
  color: var(--ink-900);
  font-size: 13.5px;
}
.field-hint {
  font-size: 12px;
  color: var(--slate-400);
  margin: -4px 0 10px;
  line-height: 1.4;
}

/* 故障类型卡片 */
.type-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 10px;
  width: 100%;
}
.type-card {
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 8px;
  padding: 14px 12px;
  border-radius: 12px;
  border: 1.5px solid var(--line-soft);
  background: #fcfdfe;
  text-align: left;
  transition: all 0.2s ease;
}
.type-card:hover {
  border-color: #cbd5e1;
  transform: translateY(-2px);
  box-shadow: var(--shadow-md);
}
.type-card.active {
  border-color: var(--type-color);
  background: var(--type-soft);
  box-shadow: 0 6px 16px -6px var(--type-color);
}
.type-icon {
  width: 34px;
  height: 34px;
  border-radius: 9px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--type-color);
  background: var(--type-soft);
  transition: all 0.2s ease;
}
.type-card.active .type-icon {
  background: var(--type-color);
  color: #fff;
}
.type-text {
  display: flex;
  flex-direction: column;
  line-height: 1.4;
}
.type-text strong {
  font-size: 14px;
  color: var(--ink-900);
  font-weight: 600;
}
.type-text span {
  font-size: 11.5px;
  color: var(--slate-500);
}
.type-check {
  position: absolute;
  top: 10px;
  right: 10px;
  font-size: 16px;
  color: var(--type-color);
  opacity: 0;
  transform: scale(0.6);
  transition: all 0.2s ease;
}
.type-card.active .type-check {
  opacity: 1;
  transform: scale(1);
}

.form-actions {
  display: flex;
  gap: 10px;
  padding: 8px 0 18px;
}
.form-actions .el-button {
  height: 42px;
  padding: 0 22px;
  font-size: 14px;
}

/* 侧边提示 */
.tip-card {
  background: linear-gradient(170deg, #0f172a 0%, #14213a 100%);
  border-radius: var(--radius-lg);
  padding: 22px 20px;
  color: #cbd5e1;
  position: sticky;
  top: 0;
  overflow: hidden;
}
.tip-card::before {
  content: '';
  position: absolute;
  top: -60px;
  right: -60px;
  width: 180px;
  height: 180px;
  border-radius: 50%;
  background: radial-gradient(circle, rgba(14, 165, 233, 0.28), transparent 70%);
  pointer-events: none;
}
.tip-head {
  display: flex;
  align-items: center;
  gap: 9px;
  margin-bottom: 18px;
  position: relative;
}
.tip-icon {
  width: 30px;
  height: 30px;
  border-radius: 9px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(14, 165, 233, 0.18);
  color: #38bdf8;
}
.tip-title {
  font-size: 14.5px;
  font-weight: 600;
  color: #fff;
}
.tip-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
  position: relative;
}
.tip-list li {
  display: flex;
  gap: 10px;
  align-items: flex-start;
}
.tip-num {
  width: 22px;
  height: 22px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 11px;
  font-weight: 700;
  color: #38bdf8;
  background: rgba(14, 165, 233, 0.14);
  border: 1px solid rgba(14, 165, 233, 0.25);
  flex-shrink: 0;
  margin-top: 1px;
}
.tip-list div {
  display: flex;
  flex-direction: column;
  gap: 2px;
}
.tip-list strong {
  font-size: 13px;
  color: #e2e8f0;
  font-weight: 600;
}
.tip-list span {
  font-size: 12px;
  color: #7c8ba1;
  line-height: 1.55;
}
.tip-foot {
  display: flex;
  gap: 7px;
  align-items: flex-start;
  margin-top: 20px;
  padding-top: 14px;
  border-top: 1px solid rgba(148, 163, 184, 0.14);
  font-size: 11.5px;
  color: #64748b;
  line-height: 1.6;
  position: relative;
}
.tip-foot .el-icon {
  margin-top: 2px;
  flex-shrink: 0;
  color: #38bdf8;
}

/* ================= AI 结果区 ================= */
.result-section {
  margin-top: 24px;
  padding-top: 22px;
  border-top: 1px dashed var(--line);
}
.result-title {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 16px;
}
.result-title-icon {
  width: 34px;
  height: 34px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  background: linear-gradient(135deg, #0ea5e9, #6366f1);
  box-shadow: 0 6px 14px -4px rgba(14, 165, 233, 0.5);
}
.result-title h3 {
  font-size: 17px;
  font-weight: 700;
  color: var(--ink-900);
}
.result-grid {
  display: grid;
  grid-template-columns: 200px 1fr;
  gap: 14px;
  margin-bottom: 20px;
}
.result-card {
  background: #f8fafc;
  border: 1px solid var(--line-soft);
  border-radius: 12px;
  padding: 14px 16px;
}
.result-label {
  font-size: 12px;
  color: var(--slate-400);
  margin-bottom: 8px;
  letter-spacing: 0.02em;
}
.type-chip-lg {
  display: inline-flex;
  padding: 4px 12px;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 600;
  color: var(--primary-dark);
  background: var(--primary-soft);
}
.suggestion-card {
  background: linear-gradient(120deg, #f0f9ff 0%, #f5f3ff 100%);
  border-color: #dbeafe;
}
.suggestion-text {
  margin: 0;
  font-size: 14px;
  color: var(--ink-800);
  line-height: 1.75;
  white-space: pre-wrap;
}

.result-section-block {
  margin-top: 18px;
}
.block-head {
  display: flex;
  align-items: center;
  gap: 7px;
  margin-bottom: 10px;
  color: var(--ink-900);
}
.block-head .el-icon {
  color: var(--primary);
  font-size: 16px;
}
.block-head h4 {
  font-size: 14px;
  font-weight: 700;
}
.block-count {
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

.result-enter-active {
  transition: all 0.35s ease;
}
.result-enter-from {
  opacity: 0;
  transform: translateY(10px);
}

@media (max-width: 1080px) {
  .submit-layout {
    grid-template-columns: 1fr;
  }
  .tip-card {
    position: static;
    order: -1;
  }
}
@media (max-width: 720px) {
  .type-grid {
    grid-template-columns: repeat(2, 1fr);
  }
  .result-grid {
    grid-template-columns: 1fr;
  }
}
</style>
