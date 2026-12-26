<template>
  <div class="chat-page">
    <!-- 顶部 -->
    <div class="chat-head">
      <div class="chat-title">
        <div class="ai-avatar">
          <el-icon :size="18"><MagicStick /></el-icon>
        </div>
        <div class="title-text">
          <h2>AI 助手</h2>
          <span>支持查单、建单、更新工单与知识检索</span>
        </div>
      </div>
      <div class="head-actions">
        <span class="session-tag">
          <span class="session-dot"></span>
          会话 {{ sessionId ? sessionId.slice(-6) : '-' }}
        </span>
        <el-button size="small" @click="newSession">
          <el-icon style="margin-right: 4px"><Plus /></el-icon>
          新建会话
        </el-button>
      </div>
    </div>

    <!-- 对话区 -->
    <div ref="scrollRef" class="chat-body">
      <!-- 欢迎区 + 快捷能力卡片 -->
      <div v-if="messages.length === 1" class="welcome">
        <div class="welcome-orb">
          <el-icon :size="26"><MagicStick /></el-icon>
        </div>
        <h3>你好，我是 IT 运维 AI 助手</h3>
        <p>点击下方能力卡片直接体验，或输入问题与我对话</p>

        <div class="quick-actions">
          <div
            v-for="(q, i) in quickActions"
            :key="i"
            class="quick-card"
            :style="{ '--q-color': q.color, '--q-soft': q.soft }"
            @click="fillExample(q.example)"
          >
            <div class="quick-icon">{{ q.emoji }}</div>
            <div class="quick-body">
              <div class="quick-name">{{ q.name }}</div>
              <div class="quick-example">{{ q.example }}</div>
            </div>
            <el-icon class="quick-arrow"><ArrowRight /></el-icon>
          </div>
        </div>
      </div>

      <!-- 消息列表 -->
      <template v-for="(m, idx) in messages" :key="idx">
        <div
          v-if="!(idx === 0 && messages.length === 1)"
          :class="['msg', m.role]"
        >
          <!-- 头像 -->
          <div v-if="m.role === 'assistant'" class="msg-avatar assistant-avatar">
            <el-icon :size="16"><Cpu /></el-icon>
          </div>

          <div class="bubble">
            <!-- 用户气泡：只显示文字 -->
            <div v-if="m.role === 'user'" class="content">{{ m.content }}</div>
            <div v-else>
              <!-- 工具调用 -->
              <div v-if="m.toolCalls && m.toolCalls.length" class="tool-chain">
                <div class="chain-header">
                  <span class="chain-icon">
                    <el-icon><Lightning /></el-icon>
                  </span>
                  <span>调用了 <b>{{ m.toolCalls.length }}</b> 个工具</span>
                  <span :class="['chain-status', m.finished ? 'done' : 'stopped']">
                    {{ m.finished ? '已完成' : '中断' }}
                  </span>
                </div>
                <div class="step-list">
                  <div
                    v-for="(tc, i) in m.toolCalls"
                    :key="i"
                    :class="['step', 'step-' + stepType(tc)]"
                  >
                    <div class="step-marker">
                      <div class="step-num">{{ i + 1 }}</div>
                      <div v-if="i < m.toolCalls.length - 1" class="step-line"></div>
                    </div>
                    <div class="step-body">
                      <div class="step-title">
                        <span class="step-emoji">{{ toolEmoji(tc.tool) }}</span>
                        <span class="step-name">{{ toolDisplayName(tc.tool) }}</span>
                        <code class="step-tool-raw" :title="'原始工具名：' + tc.tool">{{ tc.tool }}</code>
                        <span v-if="tc.needs_confirm" class="op-tag write">写操作</span>
                        <span v-else class="op-tag read">只读</span>
                      </div>
                      <el-collapse v-model="tc._open" class="step-collapse">
                        <el-collapse-item title="参数与返回" name="data">
                          <div class="kv">
                            <div class="kv-label">入参</div>
                            <pre class="kv-val">{{ formatJson(tc.args) }}</pre>
                          </div>
                          <div class="kv">
                            <div class="kv-label">返回</div>
                            <pre class="kv-val">{{ formatJson(tc.result_preview) }}</pre>
                          </div>
                        </el-collapse-item>
                      </el-collapse>
                    </div>
                  </div>
                </div>
              </div>

              <!-- AI 回复 -->
              <div v-if="m.content" class="content final-answer">
                <div v-if="m.toolCalls && m.toolCalls.length" class="answer-divider">
                  <span>AI 回复</span>
                </div>
                {{ m.content }}
              </div>
            </div>
          </div>

          <div v-if="m.role === 'user'" class="msg-avatar user-avatar">
            {{ userInitial }}
          </div>
        </div>
      </template>

      <!-- 加载中 -->
      <div v-if="loading" class="msg assistant">
        <div class="msg-avatar assistant-avatar">
          <el-icon :size="16"><Cpu /></el-icon>
        </div>
        <div class="bubble loading-bubble">
          <span class="typing-dots"><span></span><span></span><span></span></span>
          <span>AI 正在思考与调用工具…</span>
        </div>
      </div>
    </div>

    <!-- 输入区 -->
    <div class="composer-wrap">
      <div class="composer">
        <el-input
          v-model="input"
          type="textarea"
          :rows="2"
          resize="none"
          placeholder="试试：今天有哪些工单？/ 工单 #3 怎么处理的？/ 帮我新建一个网络故障工单"
          @keydown.enter.exact.prevent="onSend"
        />
        <div class="composer-bar">
          <span class="composer-tip">Enter 发送 · Shift + Enter 换行</span>
          <el-button type="primary" :loading="loading" class="send-btn" @click="onSend">
            <el-icon v-if="!loading" style="margin-right: 5px"><Promotion /></el-icon>
            发送
          </el-button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, nextTick, ref } from 'vue'
import { chat } from '@/api/chat'

const input = ref('')
const messages = ref([{
    role: 'assistant',
    content: '你好！我是 IT 运维 AI 助手，点击下方能力卡片直接体验，或输入问题与我对话：'
}])
const loading = ref(false)
const scrollRef = ref(null)

// 用户头像首字
const currentUser = JSON.parse(localStorage.getItem('ticket_user') || '{}')
const userInitial = computed(() => String(currentUser.realName || currentUser.username || '我').slice(0, 1))

// 会话id
const sessionId = ref('sess-' + Date.now() + '-' + Math.floor(Math.random() * 1000))

// 快捷能力卡片
const quickActions = [
  { emoji: '📄', name: '查询工单', example: '今天有哪些待处理的网络工单？', color: '#0ea5e9', soft: '#eff9fe' },
  { emoji: '✏️', name: '创建工单', example: '我电脑开不了机，帮我报个硬件故障', color: '#f59e0b', soft: '#fffbeb' },
  { emoji: '🔄', name: '更新工单', example: '把工单 #3 标为已解决，重启路由好了', color: '#10b981', soft: '#ecfdf5' },
  { emoji: '📚', name: '检索知识', example: '笔记本电池不充电怎么排查？', color: '#6366f1', soft: '#eef2ff' },
]

// 步骤状态（驱动颜色）
const stepType = (tc) => (tc.needs_confirm ? 'warning' : 'primary')

// 工具 emoji 图标
const TOOL_EMOJI = {
  list_tickets:          '📄',
  get_ticket_detail:     '🔍',
  create_ticket:         '✏️',
  update_ticket:         '🔄',
  query_knowledge:       '📚',
  query_history_tickets: '🔁',
}
const toolEmoji = (name) => TOOL_EMOJI[name] || '🔧'

// 工具中文名
const TOOL_DISPLAY = {
  list_tickets:          '查询工单列表',
  get_ticket_detail:     '查询工单详情',
  create_ticket:         '创建工单',
  update_ticket:         '更新工单',
  query_knowledge:       '检索知识库',
  query_history_tickets: '检索历史相似工单',
}
const toolDisplayName = (name) => TOOL_DISPLAY[name] || name

// JSON数据处理
const formatJson = (v) => {
  if (v == null) return '（空）'
  if (typeof v === 'object') {
    try { return JSON.stringify(v, null, 2) } catch { return String(v) }
  }
  const s = String(v)
  if ((s.startsWith('{') && s.endsWith('}')) || (s.startsWith('[') && s.endsWith(']'))) {
    try { return JSON.stringify(JSON.parse(s), null, 2) } catch {}
  }
  return s
}

const fillExample = (text) => {
  input.value = text
  // 自动滚动到输入框
  nextTick(() => {
    const el = document.querySelector('.composer .el-textarea textarea')
    if (el) el.focus()
  })
}

const newSession = () => {
  const sid = 'sess-' + Date.now() + '-' + Math.floor(Math.random() * 1000)
  messages.value = [{
    role: 'assistant',
    content: '你好！我是 IT 运维 AI 助手，点击下方能力卡片直接体验，或输入问题与我对话：'
  }]
  sessionId.value = sid
}

const scrollBottom = () => {
  nextTick(() => {
    if (scrollRef.value) scrollRef.value.scrollTop = scrollRef.value.scrollHeight
  })
}

const onSend = async () => {
  const text = input.value.trim()
  if (!text || loading.value) return
  if (!sessionId) return

  messages.value.push({ role: 'user', content: text })
  input.value = ''
  loading.value = true
  scrollBottom()
  // 调用接口获取回复（带上当前用户角色，供 Agent 做工具层权限隔离）
  const user = JSON.parse(localStorage.getItem('ticket_user') || '{}')
  const res = await chat({
    sessionId: sessionId.value,
    message: text,
    role: user.role || 'employee'
  })
  console.log(res, 'res')
  // 渲染AI回复
  messages.value.push({ role: 'assistant', content: res.reply, toolCalls: dedupeToolCalls(res.tool_calls || []), finished: res.finished })
  loading.value = false
  scrollBottom()
}

// 前端去重 —— 同一个工具的多次调用（重试/失败）只展示最后一次成功的
const dedupeToolCalls = (calls) => {
  if (!calls || !calls.length) return []
  const byTool = {}
  for (const tc of calls) byTool[tc.tool] = tc
  const result = []
  for (const tool of Object.keys(byTool)) {
    const allOfTool = calls.filter(t => t.tool === tool)
    const successes = allOfTool.filter(t => t.success === true)
    if (successes.length) {
      result.push({ ...successes[successes.length - 1], success: true })
    } else {
      result.push({ ...allOfTool[allOfTool.length - 1], success: false })
    }
  }
  return result
}
</script>

<style scoped>
.chat-page {
  height: calc(100vh - 70px - 56px);
  min-height: 520px;
  display: flex;
  flex-direction: column;
  background: #fff;
  border: 1px solid var(--line-soft);
  border-radius: 18px;
  box-shadow: var(--shadow-sm);
  overflow: hidden;
}

/* ================= 顶部 ================= */
.chat-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 14px 22px;
  border-bottom: 1px solid var(--line-soft);
  background: #fff;
  flex-shrink: 0;
}
.chat-title {
  display: flex;
  align-items: center;
  gap: 11px;
  min-width: 0;
}
.ai-avatar {
  width: 38px;
  height: 38px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  background: linear-gradient(135deg, #0ea5e9, #6366f1);
  box-shadow: 0 6px 14px -4px rgba(14, 165, 233, 0.5);
  flex-shrink: 0;
}
.title-text {
  display: flex;
  flex-direction: column;
  line-height: 1.35;
  min-width: 0;
}
.title-text h2 {
  font-size: 16px;
  font-weight: 700;
  color: var(--ink-900);
  margin: 0;
}
.title-text span {
  font-size: 12px;
  color: var(--slate-400);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.head-actions {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-shrink: 0;
}
.session-tag {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 4px 10px;
  border-radius: 99px;
  font-size: 12px;
  font-family: var(--font-mono);
  color: var(--slate-500);
  background: #f1f5f9;
}
.session-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #10b981;
}

/* ================= 对话区 ================= */
.chat-body {
  flex: 1;
  min-height: 0;
  overflow-y: auto;
  padding: 24px 26px;
  background:
    radial-gradient(600px 300px at 100% 0%, rgba(14, 165, 233, 0.05), transparent 65%),
    #f8fafc;
}

/* 欢迎区 */
.welcome {
  max-width: 720px;
  margin: 0 auto 10px;
  text-align: center;
  padding-top: 2vh;
  animation: fade-up 0.45s cubic-bezier(0.22, 1, 0.36, 1);
}
@keyframes fade-up {
  from {
    opacity: 0;
    transform: translateY(12px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}
.welcome-orb {
  width: 58px;
  height: 58px;
  margin: 0 auto 14px;
  border-radius: 18px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  background: linear-gradient(135deg, #0ea5e9, #6366f1);
  box-shadow: 0 14px 30px -10px rgba(14, 165, 233, 0.6);
}
.welcome h3 {
  font-size: 20px;
  font-weight: 700;
  color: var(--ink-900);
  margin-bottom: 6px;
}
.welcome p {
  font-size: 13.5px;
  color: var(--slate-500);
}

/* 快捷能力卡片 */
.quick-actions {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 12px;
  margin: 26px 0 8px;
  text-align: left;
}
.quick-card {
  display: flex;
  align-items: center;
  gap: 11px;
  padding: 14px 14px;
  background: #fff;
  border: 1px solid var(--line-soft);
  border-radius: 14px;
  cursor: pointer;
  transition: all 0.22s ease;
  position: relative;
}
.quick-card:hover {
  border-color: var(--q-color);
  transform: translateY(-3px);
  box-shadow: 0 12px 26px -12px var(--q-color);
}
.quick-icon {
  width: 38px;
  height: 38px;
  border-radius: 11px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
  background: var(--q-soft);
  flex-shrink: 0;
}
.quick-body {
  flex: 1;
  min-width: 0;
}
.quick-name {
  font-size: 13.5px;
  font-weight: 700;
  color: var(--ink-900);
}
.quick-example {
  font-size: 12px;
  color: var(--slate-400);
  margin-top: 2px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.quick-arrow {
  color: var(--slate-300, #cbd5e1);
  font-size: 14px;
  transition: all 0.2s ease;
}
.quick-card:hover .quick-arrow {
  color: var(--q-color);
  transform: translateX(3px);
}

/* 消息 */
.msg {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  margin-bottom: 18px;
  animation: msg-in 0.25s ease;
}
@keyframes msg-in {
  from {
    opacity: 0;
    transform: translateY(6px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}
.msg.user {
  justify-content: flex-end;
}
.msg.assistant {
  justify-content: flex-start;
}
.msg-avatar {
  width: 32px;
  height: 32px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 13px;
  font-weight: 700;
  color: #fff;
  flex-shrink: 0;
  margin-top: 1px;
}
.assistant-avatar {
  background: linear-gradient(135deg, #0ea5e9, #6366f1);
  box-shadow: 0 4px 10px -4px rgba(14, 165, 233, 0.5);
}
.user-avatar {
  background: linear-gradient(135deg, #1e293b, #334155);
}

.bubble {
  max-width: min(78%, 760px);
  padding: 12px 16px;
  border-radius: 4px 14px 14px 14px;
  background: #fff;
  border: 1px solid var(--line-soft);
  box-shadow: var(--shadow-sm);
  word-break: break-word;
  line-height: 1.7;
  font-size: 14px;
  color: var(--ink-800);
  min-width: 0;
}
.msg.user .bubble {
  max-width: 72%;
  background: linear-gradient(135deg, #0ea5e9, #0284c7);
  border-color: transparent;
  color: #fff;
  border-radius: 14px 4px 14px 14px;
  box-shadow: 0 8px 18px -8px rgba(14, 165, 233, 0.6);
}
.content {
  white-space: pre-wrap;
}
.final-answer {
  color: var(--ink-800);
}
.answer-divider {
  display: flex;
  align-items: center;
  gap: 8px;
  margin: 12px 0 8px;
  font-size: 11.5px;
  font-weight: 600;
  letter-spacing: 0.05em;
  color: var(--slate-400);
}
.answer-divider::before,
.answer-divider::after {
  content: '';
  flex: 1;
  height: 1px;
  background: var(--line-soft);
}

/* 加载气泡 */
.loading-bubble {
  display: inline-flex;
  align-items: center;
  gap: 9px;
  color: var(--slate-500);
  font-size: 13px;
}
.typing-dots {
  display: inline-flex;
  gap: 3px;
}
.typing-dots span {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #38bdf8;
  animation: blink 1.2s infinite ease-in-out;
}
.typing-dots span:nth-child(2) {
  animation-delay: 0.15s;
}
.typing-dots span:nth-child(3) {
  animation-delay: 0.3s;
}
@keyframes blink {
  0%,
  80%,
  100% {
    opacity: 0.25;
    transform: scale(0.85);
  }
  40% {
    opacity: 1;
    transform: scale(1);
  }
}

/* ================= 工具链 ================= */
.tool-chain {
  padding-bottom: 2px;
}
.chain-header {
  display: flex;
  align-items: center;
  gap: 7px;
  font-size: 13px;
  color: var(--slate-600);
  font-weight: 600;
  margin-bottom: 12px;
}
.chain-icon {
  width: 22px;
  height: 22px;
  border-radius: 7px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  color: #0369a1;
  background: #e0f2fe;
}
.chain-header b {
  color: var(--primary-dark);
}
.chain-status {
  margin-left: auto;
  font-size: 11px;
  font-weight: 600;
  padding: 2px 8px;
  border-radius: 99px;
}
.chain-status.done {
  color: #047857;
  background: #d1fae5;
}
.chain-status.stopped {
  color: #b45309;
  background: #fef3c7;
}

.step-list {
  padding-left: 2px;
}
.step {
  display: flex;
}
.step:last-child .step-line {
  display: none;
}
.step-marker {
  position: relative;
  width: 28px;
  flex-shrink: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
}
.step-num {
  width: 22px;
  height: 22px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 11px;
  font-weight: 700;
  color: #fff;
  background: var(--primary);
  flex-shrink: 0;
  z-index: 1;
}
.step-warning .step-num {
  background: var(--amber);
}
.step-line {
  width: 2px;
  flex: 1;
  min-height: 14px;
  background: #e2e8f0;
  margin: 2px 0;
}
.step-body {
  flex: 1;
  min-width: 0;
  background: #f8fafc;
  border: 1px solid var(--line-soft);
  border-radius: 10px;
  padding: 9px 11px;
  margin: 0 0 10px 6px;
  border-left: 3px solid var(--primary);
}
.step-warning .step-body {
  border-left-color: var(--amber);
}
.step-title {
  display: flex;
  align-items: center;
  gap: 6px;
  flex-wrap: wrap;
  font-size: 13px;
  font-weight: 500;
}
.step-emoji {
  font-size: 15px;
}
.step-name {
  color: var(--ink-900);
  font-weight: 600;
}
.step-tool-raw {
  font-family: var(--font-mono);
  font-size: 11px;
  color: var(--slate-500);
  background: #fff;
  border: 1px solid var(--line);
  padding: 0 6px;
  border-radius: 5px;
  line-height: 18px;
}
.op-tag {
  margin-left: auto;
  font-size: 11px;
  font-weight: 600;
  padding: 1px 7px;
  border-radius: 99px;
}
.op-tag.write {
  color: #b45309;
  background: #fef3c7;
}
.op-tag.read {
  color: var(--slate-500);
  background: #e2e8f0;
}

.step-collapse {
  margin-top: 7px;
}
.step-collapse :deep(.el-collapse-item__header) {
  background: transparent;
  border: none;
  font-size: 12px;
  color: var(--slate-400);
  padding: 0;
  height: 26px;
  line-height: 26px;
}
.step-collapse :deep(.el-collapse-item__arrow) {
  margin-right: 4px;
}
.step-collapse :deep(.el-collapse-item__wrap) {
  border: none;
  background: transparent;
}
.step-collapse :deep(.el-collapse-item__content) {
  padding-bottom: 0;
}

.kv {
  margin: 6px 0;
}
.kv-label {
  font-size: 11.5px;
  font-weight: 600;
  color: var(--slate-400);
  margin-bottom: 4px;
  letter-spacing: 0.03em;
}
.kv-val {
  font-family: var(--font-mono);
  font-size: 12px;
  color: #334155;
  background: #fff;
  border: 1px solid var(--line-soft);
  padding: 8px 10px;
  border-radius: 8px;
  max-height: 200px;
  overflow: auto;
  margin: 0;
  white-space: pre-wrap;
  line-height: 1.6;
}

/* ================= 输入区 ================= */
.composer-wrap {
  flex-shrink: 0;
  padding: 14px 20px 16px;
  border-top: 1px solid var(--line-soft);
  background: #fff;
}
.composer {
  border: 1.5px solid var(--line);
  border-radius: 14px;
  padding: 8px 10px 8px;
  transition: all 0.2s ease;
  background: #fcfdfe;
}
.composer:focus-within {
  border-color: var(--primary);
  background: #fff;
  box-shadow: 0 0 0 3px rgba(14, 165, 233, 0.12);
}
.composer :deep(.el-textarea__inner) {
  box-shadow: none !important;
  background: transparent;
  padding: 4px 4px;
  font-size: 14px;
  resize: none;
}
.composer-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-top: 4px;
}
.composer-tip {
  font-size: 11.5px;
  color: var(--slate-400);
  padding-left: 4px;
}
.send-btn {
  height: 34px;
  padding: 0 16px;
  border-radius: 9px;
}

@media (max-width: 720px) {
  .quick-actions {
    grid-template-columns: 1fr;
  }
  .bubble {
    max-width: 88%;
  }
  .chat-body {
    padding: 16px 14px;
  }
  .composer-tip {
    display: none;
  }
}
</style>
