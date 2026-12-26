<!-- 登录页 —— 左侧品牌展示 + 右侧登录表单 -->
<template>
  <div class="login-page">
    <!-- 左侧品牌区 -->
    <section class="brand-panel">
      <div class="brand-panel-bg"></div>
      <div class="brand-body">
        <div class="brand-logo">
          <div class="logo-mark">
            <el-icon :size="24"><Cpu /></el-icon>
          </div>
          <span class="logo-name">OpsPilot</span>
        </div>

        <h1 class="hero-title">
          IT 运维智能<br />
          <span class="hero-accent">工单 Agent</span>
        </h1>
        <p class="hero-desc">
          提交故障描述，AI 自动完成分类、检索相似历史工单与知识库，并给出可执行的排查建议。
        </p>

        <ul class="feature-list">
          <li>
            <span class="feature-icon"><el-icon><MagicStick /></el-icon></span>
            <div>
              <strong>智能分析与分诊</strong>
              <span>自动识别故障类型，生成初步建议</span>
            </div>
          </li>
          <li>
            <span class="feature-icon"><el-icon><Collection /></el-icon></span>
            <div>
              <strong>知识库 + 历史工单</strong>
              <span>向量检索相似案例，沉淀运维经验</span>
            </div>
          </li>
          <li>
            <span class="feature-icon"><el-icon><ChatDotRound /></el-icon></span>
            <div>
              <strong>对话式工单助手</strong>
              <span>自然语言查单、建单、更新与答疑</span>
            </div>
          </li>
        </ul>
      </div>
      <div class="brand-foot">© 2026 IT 运维智能工单系统</div>
    </section>

    <!-- 右侧登录区 -->
    <section class="form-panel">
      <div class="login-card">
        <div class="card-head">
          <h2>欢迎回来</h2>
          <p>登录后即可体验 AI 自动工单分析</p>
        </div>

        <!-- 登录表单 -->
        <el-form :model="form" class="login-form" @submit.prevent>
          <div class="field">
            <label>账号</label>
            <el-input
              v-model="form.username"
              size="large"
              placeholder="请输入账号"
              :prefix-icon="User"
            />
          </div>
          <div class="field">
            <label>密码</label>
            <el-input
              v-model="form.password"
              size="large"
              type="password"
              show-password
              placeholder="请输入密码"
              :prefix-icon="Lock"
              @keyup.enter="onLogin"
            />
          </div>

          <el-button
            type="primary"
            size="large"
            class="login-btn"
            :loading="loading"
            @click="onLogin"
          >
            登录系统
          </el-button>
        </el-form>

        <!-- 演示账号：点击一键填充 -->
        <div class="demo-box">
          <div class="demo-title">演示账号（点击填充）</div>
          <div class="demo-list">
            <button
              v-for="acc in demoAccounts"
              :key="acc.username"
              type="button"
              class="demo-chip"
              @click="fillDemo(acc)"
            >
              <span class="chip-avatar" :class="acc.type">{{ acc.label }}</span>
              <span class="chip-info">
                <strong>{{ acc.username }}</strong>
                <span>{{ acc.password }}</span>
              </span>
            </button>
          </div>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import { User, Lock } from '@element-plus/icons-vue'
import { login } from '@/api/user'
import { useRouter } from 'vue-router'

// 路由实例，用于登录成功跳转主页面
const router = useRouter()

// 表单数据 —— 演示数据写死
const form = ref({ username: 'employee', password: '123456' })

// 按钮加载状态
const loading = ref(false)

// 演示账号
const demoAccounts = [
  { label: '员', username: 'employee', password: '123456', type: 'staff' },
  { label: '管', username: 'admin', password: 'admin123', type: 'admin' },
]

// 一键填充演示账号
const fillDemo = (acc) => {
  form.value.username = acc.username
  form.value.password = acc.password
}

// 登录 —— 非空校验后调用接口
const onLogin = async () => {
  if (!form.value.username || !form.value.password) {
    ElMessage.warning('请输入账号密码')
    return
  }
  loading.value = true
  try {
    const data = await login(form.value)
    console.log(data)
    localStorage.setItem('ticket_token', data.token)
    localStorage.setItem('ticket_user', JSON.stringify(data))
    ElMessage.success('登录成功')
    router.push('/ticket/list')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-page {
  display: flex;
  min-height: 100vh;
  background: var(--canvas);
}

/* ================= 左侧品牌区 ================= */
.brand-panel {
  position: relative;
  flex: 1.1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  padding: 48px 56px 32px;
  background: linear-gradient(160deg, #0f172a 0%, #0b1220 60%, #0c1a2e 100%);
  color: #fff;
  overflow: hidden;
}
.brand-panel-bg {
  position: absolute;
  inset: 0;
  pointer-events: none;
  background:
    radial-gradient(600px 400px at 85% 15%, rgba(14, 165, 233, 0.28), transparent 65%),
    radial-gradient(500px 380px at 10% 90%, rgba(16, 185, 129, 0.14), transparent 65%);
}
.brand-panel-bg::after {
  content: '';
  position: absolute;
  inset: 0;
  background-image:
    linear-gradient(rgba(148, 163, 184, 0.055) 1px, transparent 1px),
    linear-gradient(90deg, rgba(148, 163, 184, 0.055) 1px, transparent 1px);
  background-size: 44px 44px;
  mask-image: radial-gradient(ellipse at 40% 35%, #000 0%, transparent 78%);
}
.brand-body {
  position: relative;
  z-index: 1;
  max-width: 480px;
  margin-top: 6vh;
}
.brand-logo {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 48px;
}
.logo-mark {
  width: 46px;
  height: 46px;
  border-radius: 13px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #0ea5e9 0%, #2563eb 100%);
  box-shadow: 0 10px 24px -6px rgba(14, 165, 233, 0.65);
}
.logo-name {
  font-size: 20px;
  font-weight: 700;
  letter-spacing: 0.03em;
}

.hero-title {
  font-size: 44px;
  line-height: 1.22;
  font-weight: 800;
  letter-spacing: -0.02em;
  margin: 0 0 20px;
  color: #fff;
}
.hero-accent {
  background: linear-gradient(90deg, #38bdf8 0%, #34d399 100%);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
}
.hero-desc {
  font-size: 15px;
  line-height: 1.8;
  color: #94a3b8;
  margin: 0 0 44px;
}

.feature-list {
  display: flex;
  flex-direction: column;
  gap: 22px;
}
.feature-list li {
  display: flex;
  align-items: flex-start;
  gap: 14px;
}
.feature-icon {
  width: 38px;
  height: 38px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
  color: #38bdf8;
  background: rgba(14, 165, 233, 0.12);
  border: 1px solid rgba(14, 165, 233, 0.22);
  flex-shrink: 0;
}
.feature-list div {
  display: flex;
  flex-direction: column;
  gap: 2px;
}
.feature-list strong {
  font-size: 14.5px;
  font-weight: 600;
  color: #e2e8f0;
}
.feature-list span {
  font-size: 13px;
  color: #64748b;
}

.brand-foot {
  position: relative;
  z-index: 1;
  font-size: 12px;
  color: #475569;
}

/* ================= 右侧登录区 ================= */
.form-panel {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 40px 32px;
  background:
    radial-gradient(520px 360px at 80% 0%, rgba(14, 165, 233, 0.08), transparent 70%),
    var(--canvas);
}
.login-card {
  width: 100%;
  max-width: 400px;
  background: #fff;
  border-radius: 22px;
  padding: 40px 36px 32px;
  border: 1px solid var(--line-soft);
  box-shadow: var(--shadow-lg);
  animation: card-in 0.5s cubic-bezier(0.22, 1, 0.36, 1);
}
@keyframes card-in {
  from {
    opacity: 0;
    transform: translateY(14px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}
.card-head h2 {
  font-size: 24px;
  font-weight: 700;
  color: var(--ink-900);
  letter-spacing: -0.01em;
  margin: 0 0 6px;
}
.card-head p {
  color: var(--slate-500);
  font-size: 13.5px;
  margin: 0;
}

.login-form {
  margin-top: 28px;
}
.field {
  margin-bottom: 18px;
}
.field label {
  display: block;
  font-size: 13px;
  font-weight: 600;
  color: var(--ink-700);
  margin-bottom: 7px;
}
.login-btn {
  width: 100%;
  height: 44px;
  margin-top: 8px;
  font-size: 15px;
  font-weight: 600;
  border-radius: 11px;
}

.demo-box {
  margin-top: 26px;
  padding-top: 20px;
  border-top: 1px dashed var(--line);
}
.demo-title {
  font-size: 12px;
  color: var(--slate-400);
  margin-bottom: 10px;
  letter-spacing: 0.02em;
}
.demo-list {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
}
.demo-chip {
  display: flex;
  align-items: center;
  gap: 9px;
  padding: 8px 10px;
  border-radius: 11px;
  background: #f8fafc;
  border: 1px solid var(--line-soft);
  text-align: left;
  transition: all 0.2s ease;
}
.demo-chip:hover {
  border-color: #bae6fd;
  background: var(--primary-soft);
  transform: translateY(-1px);
  box-shadow: 0 4px 12px -4px rgba(14, 165, 233, 0.25);
}
.chip-avatar {
  width: 28px;
  height: 28px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  font-weight: 700;
  color: #fff;
  flex-shrink: 0;
}
.chip-avatar.staff {
  background: linear-gradient(135deg, #0ea5e9, #6366f1);
}
.chip-avatar.admin {
  background: linear-gradient(135deg, #f59e0b, #ef4444);
}
.chip-info {
  display: flex;
  flex-direction: column;
  line-height: 1.3;
  min-width: 0;
}
.chip-info strong {
  font-size: 12.5px;
  color: var(--ink-900);
  font-weight: 600;
}
.chip-info span {
  font-size: 11px;
  color: var(--slate-500);
  font-family: var(--font-mono);
}

/* ================= 响应式 ================= */
@media (max-width: 920px) {
  .brand-panel {
    display: none;
  }
  .form-panel {
    padding: 24px 18px;
  }
  .login-card {
    padding: 32px 24px 26px;
  }
}
</style>
