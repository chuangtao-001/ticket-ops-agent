<!-- 主布局组件 —— 深色侧边栏 + 毛玻璃顶栏 + 内容区 -->
<template>
  <div class="app-shell">
    <!-- 左侧侧边栏 -->
    <aside class="sidebar">
      <!-- 品牌区 -->
      <div class="brand">
        <div class="brand-mark">
          <el-icon :size="20"><Cpu /></el-icon>
        </div>
        <div class="brand-text">
          <span class="brand-name">OpsPilot</span>
          <span class="brand-sub">IT 运维智能工单</span>
        </div>
      </div>

      <!-- 导航分组标签 -->
      <div class="nav-label">工作台</div>

      <!-- 侧边导航菜单 -->
      <el-menu
        router
        :default-active="activeMenu"
        class="side-menu"
        background-color="transparent"
        text-color="#94a3b8"
        active-text-color="#ffffff"
      >
        <el-menu-item index="/ticket/list">
          <el-icon><Document /></el-icon>
          <span>工单列表</span>
        </el-menu-item>
        <el-menu-item index="/ticket/submit">
          <el-icon><Edit /></el-icon>
          <span>提交工单</span>
        </el-menu-item>
        <!-- 知识库管理仅管理员可见 -->
        <el-menu-item v-if="isAdmin" index="/knowledge">
          <el-icon><Reading /></el-icon>
          <span>知识库管理</span>
        </el-menu-item>
        <el-menu-item index="/chat">
          <el-icon><ChatDotRound /></el-icon>
          <span>AI 助手</span>
        </el-menu-item>
      </el-menu>

      <!-- 侧栏底部 -->
      <div class="sidebar-foot">
        <div class="agent-status">
          <span class="pulse-dot"></span>
          <span>AI Agent 在线</span>
        </div>
        <span class="version">v1.0</span>
      </div>
    </aside>

    <!-- 右侧主区域 -->
    <div class="main-area">
      <!-- 顶部栏 -->
      <header class="topbar">
        <div class="topbar-left">
          <h1 class="topbar-title">{{ pageTitle }}</h1>
          <span class="topbar-crumb">智能工单工作台</span>
        </div>

        <div class="topbar-right">
          <div class="user-chip">
            <div class="avatar">{{ avatarText }}</div>
            <div class="user-meta">
              <span class="user-name">{{ user.realName || user.username || '用户' }}</span>
              <span class="user-role">{{ isAdmin ? '管理员' : '普通用户' }}</span>
            </div>
          </div>
          <button class="logout-btn" @click="onLogout">
            <el-icon><SwitchButton /></el-icon>
            <span>退出登录</span>
          </button>
        </div>
      </header>

      <!-- 主内容区 -->
      <main class="content">
        <router-view />
      </main>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessageBox } from 'element-plus'

// 当前路由对象，用于菜单高亮当前路径
const route = useRoute()

// 路由实例，用于退出登录后跳转登录页
const router = useRouter()

// 用户信息
const user = JSON.parse(localStorage.getItem('ticket_user') || '{}')

// 是否管理员 —— 控制知识库管理菜单的显示
const isAdmin = user.role === 'admin'

// 头像文字：取姓名首字
const avatarText = computed(() => {
  const name = user.realName || user.username || '用'
  return String(name).slice(0, 1).toUpperCase()
})

// 菜单高亮：工单详情页归到「工单列表」
const activeMenu = computed(() => {
  const p = route.path
  if (/^\/ticket\/\d+/.test(p)) return '/ticket/list'
  return p
})

// 顶栏标题
const pageTitle = computed(() => {
  const p = route.path
  if (p.startsWith('/ticket/submit')) return '提交工单'
  if (/^\/ticket\/\d+/.test(p)) return '工单详情'
  if (p.startsWith('/ticket/list')) return '工单列表'
  if (p.startsWith('/knowledge')) return '知识库管理'
  if (p.startsWith('/chat')) return 'AI 助手'
  return 'IT 运维智能工单系统'
})

// 退出登录 —— 二次确认后跳转登录页
const onLogout = () => {
  ElMessageBox.confirm('确定要退出登录吗？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning',
  })
    .then(() => {
      localStorage.removeItem('ticket_token')
      localStorage.removeItem('ticket_user')
      router.push('/login')
    })
    .catch(() => {})
}
</script>

<style scoped>
.app-shell {
  display: flex;
  height: 100vh;
  overflow: hidden;
  background: var(--canvas);
}

/* ================= 侧边栏 ================= */
.sidebar {
  width: 232px;
  flex-shrink: 0;
  display: flex;
  flex-direction: column;
  padding: 20px 14px 16px;
  background:
    radial-gradient(circle at 20% 0%, rgba(14, 165, 233, 0.18), transparent 45%),
    linear-gradient(180deg, #0f172a 0%, #0b1220 100%);
  color: #fff;
  position: relative;
}
.sidebar::after {
  content: '';
  position: absolute;
  inset: 0;
  pointer-events: none;
  background-image:
    linear-gradient(rgba(148, 163, 184, 0.04) 1px, transparent 1px),
    linear-gradient(90deg, rgba(148, 163, 184, 0.04) 1px, transparent 1px);
  background-size: 28px 28px;
  mask-image: linear-gradient(180deg, #000 0%, transparent 70%);
}

.brand {
  display: flex;
  align-items: center;
  gap: 11px;
  padding: 4px 8px 22px;
  position: relative;
  z-index: 1;
}
.brand-mark {
  width: 38px;
  height: 38px;
  border-radius: 11px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  background: linear-gradient(135deg, #0ea5e9 0%, #2563eb 100%);
  box-shadow: 0 6px 16px -4px rgba(14, 165, 233, 0.6);
  flex-shrink: 0;
}
.brand-text {
  display: flex;
  flex-direction: column;
  line-height: 1.3;
}
.brand-name {
  font-size: 16px;
  font-weight: 700;
  letter-spacing: 0.02em;
  color: #fff;
}
.brand-sub {
  font-size: 11px;
  color: #64748b;
  letter-spacing: 0.04em;
}

.nav-label {
  padding: 6px 12px 8px;
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 0.12em;
  color: #475569;
  text-transform: uppercase;
  position: relative;
  z-index: 1;
}

.side-menu {
  border-right: none;
  position: relative;
  z-index: 1;
  flex: 1;
}
.side-menu :deep(.el-menu-item) {
  height: 44px;
  line-height: 44px;
  margin-bottom: 4px;
  border-radius: 10px;
  font-size: 14px;
  font-weight: 500;
  transition: all 0.2s ease;
  position: relative;
  padding-left: 14px !important;
}
.side-menu :deep(.el-menu-item .el-icon) {
  font-size: 17px;
  margin-right: 10px;
  transition: transform 0.2s ease;
}
.side-menu :deep(.el-menu-item:hover) {
  background: rgba(148, 163, 184, 0.12) !important;
  color: #e2e8f0 !important;
}
.side-menu :deep(.el-menu-item:hover .el-icon) {
  transform: scale(1.08);
}
.side-menu :deep(.el-menu-item.is-active) {
  background: linear-gradient(90deg, rgba(14, 165, 233, 0.24) 0%, rgba(14, 165, 233, 0.06) 100%) !important;
  color: #fff !important;
  font-weight: 600;
  box-shadow: inset 0 0 0 1px rgba(14, 165, 233, 0.25);
}
.side-menu :deep(.el-menu-item.is-active)::before {
  content: '';
  position: absolute;
  left: 0;
  top: 10px;
  bottom: 10px;
  width: 3px;
  border-radius: 0 4px 4px 0;
  background: #38bdf8;
  box-shadow: 0 0 12px rgba(56, 189, 248, 0.9);
}
.side-menu :deep(.el-menu-item.is-active .el-icon) {
  color: #38bdf8;
}

.sidebar-foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 12px 2px;
  border-top: 1px solid rgba(148, 163, 184, 0.1);
  font-size: 11.5px;
  color: #64748b;
  position: relative;
  z-index: 1;
}
.agent-status {
  display: flex;
  align-items: center;
  gap: 7px;
}
.pulse-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: #34d399;
  box-shadow: 0 0 0 0 rgba(52, 211, 153, 0.6);
  animation: pulse 2s infinite;
}
@keyframes pulse {
  0% {
    box-shadow: 0 0 0 0 rgba(52, 211, 153, 0.55);
  }
  70% {
    box-shadow: 0 0 0 7px rgba(52, 211, 153, 0);
  }
  100% {
    box-shadow: 0 0 0 0 rgba(52, 211, 153, 0);
  }
}

/* ================= 主区域 ================= */
.main-area {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
}

.topbar {
  height: 70px;
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 28px;
  background: rgba(255, 255, 255, 0.78);
  backdrop-filter: blur(14px);
  border-bottom: 1px solid var(--line-soft);
}
.topbar-left {
  display: flex;
  align-items: baseline;
  gap: 12px;
}
.topbar-title {
  font-size: 17px;
  font-weight: 700;
  color: var(--ink-900);
  letter-spacing: -0.01em;
}
.topbar-crumb {
  font-size: 12.5px;
  color: var(--slate-400);
}

.topbar-right {
  display: flex;
  align-items: center;
  gap: 14px;
}
.user-chip {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 5px 12px 5px 6px;
  border-radius: 99px;
  background: #f8fafc;
  border: 1px solid var(--line-soft);
}
.avatar {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 13px;
  font-weight: 700;
  color: #fff;
  background: linear-gradient(135deg, #0ea5e9, #2563eb);
  flex-shrink: 0;
}
.user-meta {
  display: flex;
  flex-direction: column;
  line-height: 1.25;
}
.user-name {
  font-size: 13px;
  font-weight: 600;
  color: var(--ink-900);
}
.user-role {
  font-size: 11px;
  color: var(--slate-500);
}
.logout-btn {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  height: 34px;
  padding: 0 12px;
  border-radius: 9px;
  font-size: 13px;
  color: var(--slate-500);
  border: 1px solid transparent;
  transition: all 0.2s ease;
}
.logout-btn:hover {
  color: var(--rose);
  background: #fef2f2;
  border-color: #fee2e2;
}

.content {
  flex: 1;
  min-height: 0;
  overflow-y: auto;
  padding: 24px 28px 32px;
}

/* ================= 响应式 ================= */
@media (max-width: 900px) {
  .sidebar {
    width: 76px;
    padding: 20px 10px 16px;
  }
  .brand {
    justify-content: center;
    padding: 4px 0 22px;
  }
  .brand-text,
  .nav-label,
  .sidebar-foot,
  .side-menu :deep(.el-menu-item span) {
    display: none;
  }
  .side-menu :deep(.el-menu-item) {
    justify-content: center;
    padding-left: 0 !important;
  }
  .side-menu :deep(.el-menu-item .el-icon) {
    margin-right: 0;
  }
  .topbar {
    padding: 0 18px;
  }
  .topbar-crumb,
  .user-meta {
    display: none;
  }
  .content {
    padding: 18px 16px 24px;
  }
}
</style>
