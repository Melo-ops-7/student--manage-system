<template>
  <div class="shell" :class="{ collapsed, 'mobile-open': mobileOpen }">
    <!-- 侧栏 -->
    <aside class="sb">
      <div class="sb-brand">
        <RouterLink to="/" class="brand-link" title="返回系统首页">
          <img src="/brand/logo-mark.svg" alt="系统标志" class="mark" />
          <span class="brand-txt">
            <b>学生管理信息系统</b>
            <i>STUDENT MGMT SYSTEM</i>
          </span>
        </RouterLink>
        <button class="collapse-btn" @click="toggle" :title="collapsed ? '展开' : '收起'">
          <Icon name="chevron" :size="13" :style="{ transform: collapsed ? 'none' : 'rotate(180deg)' }" />
        </button>
      </div>

      <nav class="sb-nav">
        <div v-for="g in nav" :key="g.group" class="nav-group">
          <div class="nav-group-t">{{ g.group }}</div>
          <RouterLink
            v-for="it in g.items"
            :key="it.to"
            :to="it.to"
            class="nav-item"
            :class="{ on: isActive(it.to) }"
            :title="it.label"
            @click="mobileOpen = false"
          >
            <span class="nav-ic"><Icon :name="it.icon" :size="17" /></span>
            <span class="nav-t">{{ it.label }}</span>
            <span class="nav-dot"></span>
          </RouterLink>
        </div>
      </nav>

      <div class="sb-foot">
        <div class="status">
          <span class="pulse-dot" :class="{ off: !online }"></span>
          <div class="status-txt">
            <b>{{ online ? '数据服务在线' : '数据服务离线' }}</b>
            <i>{{ online ? 'API 8000 · 已连接' : '请启动后端 :8000' }}</i>
          </div>
        </div>
      </div>
    </aside>

    <!-- 主区 -->
    <div class="main">
      <header class="topbar">
        <button class="mob-btn" @click="mobileOpen = !mobileOpen"><Icon name="menu" :size="18" /></button>
        <div class="crumb">
          <span class="crumb-g">{{ route.meta.group || '学生管理信息系统' }}</span>
          <Icon name="chevron" :size="12" class="crumb-sep" />
          <span class="crumb-t">{{ route.meta.title }}</span>
          <span class="crumb-d">{{ route.meta.desc }}</span>
        </div>
        <div class="top-right">
          <span class="clock num">{{ clock }}</span>
          <RouterLink to="/" class="btn btn-sm btn-ghost"><Icon name="home" :size="14" /> 系统首页</RouterLink>
          <div class="user" ref="userWrap">
            <button class="avatar" title="账号：root" @click="menuOpen = !menuOpen">
              {{ initials }}
            </button>
            <Transition name="fade">
              <div v-if="menuOpen" class="user-menu">
                <div class="um-head">
                  <b>{{ username }}</b>
                  <span>系统管理员</span>
                </div>
                <button class="um-item" @click="doLogout">
                  <Icon name="logout" :size="14" /> 退出登录
                </button>
              </div>
            </Transition>
          </div>
        </div>
      </header>

      <main class="content">
        <slot />
      </main>
    </div>

    <div v-if="mobileOpen" class="mob-mask" @click="mobileOpen = false"></div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import Icon from '@/components/Icon.vue'
import { healthApi } from '@/api'
import { useAuthStore } from '@/stores/auth'
import { confirmDialog } from '@/utils/confirm'
import { toast } from '@/utils/toast'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()
const collapsed = ref(localStorage.getItem('sms-sb') === '1')
const mobileOpen = ref(false)
const online = ref(false)
const clock = ref('')
const menuOpen = ref(false)
const userWrap = ref(null)
const username = computed(() => auth.username)
const initials = computed(() => (username.value || 'AD').slice(0, 2).toUpperCase())

const nav = [
  { group: '系统', items: [{ to: '/', label: '系统首页', icon: 'home' }] },
  { group: '数据总览', items: [{ to: '/overview', label: '总览', icon: 'gauge' }] },
  {
    group: '业务模块',
    items: [
      { to: '/students', label: '学生管理', icon: 'users' },
      { to: '/classes', label: '班级管理', icon: 'layers' },
      { to: '/scores', label: '成绩管理', icon: 'chart' },
      { to: '/employments', label: '就业管理', icon: 'briefcase' },
      { to: '/teachers', label: '教师团队', icon: 'badge' },
    ],
  },
  { group: '数据洞察', items: [{ to: '/statistics', label: '统计分析', icon: 'activity' }] },
]

const isActive = (to) => (to === '/' ? route.path === '/' : route.path.startsWith(to))

function toggle() {
  collapsed.value = !collapsed.value
  localStorage.setItem('sms-sb', collapsed.value ? '1' : '0')
}

let timer
function tickClock() {
  const d = new Date()
  const p = (n) => String(n).padStart(2, '0')
  clock.value = `${p(d.getHours())}:${p(d.getMinutes())}:${p(d.getSeconds())}`
}

async function doLogout() {
  menuOpen.value = false
  const ok = await confirmDialog({
    title: '退出登录',
    message: '退出后需要重新输入账号密码才能进入系统。',
    okText: '退出',
    danger: false,
  })
  if (!ok) return
  await auth.logout()
  toast.info('已退出登录')
  router.replace({ name: 'login' })
}

function onDocClick(e) {
  if (menuOpen.value && userWrap.value && !userWrap.value.contains(e.target)) menuOpen.value = false
}

onMounted(async () => {
  document.addEventListener('click', onDocClick)
  tickClock()
  timer = setInterval(tickClock, 1000)
  try {
    const res = await healthApi.check()
    online.value = res?.data?.status === 'ok'
  } catch {
    online.value = false
  }
})

onUnmounted(() => {
  clearInterval(timer)
  document.removeEventListener('click', onDocClick)
})
</script>

<style scoped>
.shell {
  --sb: 244px;
  min-height: 100vh;
  display: flex;
}
.shell.collapsed {
  --sb: 78px;
}

/* ---------------- 侧栏 ---------------- */
.sb {
  position: fixed;
  z-index: 40;
  top: 0;
  left: 0;
  bottom: 0;
  width: var(--sb);
  display: flex;
  flex-direction: column;
  background: #fff;
  border-right: 1px solid var(--line);
  transition: width 0.32s var(--ease), transform 0.32s var(--ease);
}

.sb::after {
  content: '';
  position: absolute;
  top: 0;
  right: -1px;
  width: 1px;
  height: 180px;
  background: linear-gradient(180deg, rgba(46, 116, 230, 0.4), transparent);
}

.sb-brand {
  height: 74px;
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 0 14px 0 18px;
  border-bottom: 1px solid var(--line);
}

.brand-link {
  display: flex;
  align-items: center;
  gap: 10px;
  min-width: 0;
  flex: 1;
}

.mark {
  width: 32px;
  height: auto;
  flex-shrink: 0;
}

.brand-txt {
  display: flex;
  flex-direction: column;
  line-height: 1.3;
  overflow: hidden;
  white-space: nowrap;
}
.brand-txt b {
  font-size: 12.5px;
  letter-spacing: 0;
  font-weight: 600;
  color: var(--text);
}
.brand-txt i {
  font-family: var(--mono);
  font-style: normal;
  font-size: 8px;
  letter-spacing: 0.12em;
  color: var(--brand);
  opacity: 0.62;
}

.collapse-btn {
  width: 24px;
  height: 24px;
  border-radius: 7px;
  border: 1px solid var(--line);
  background: #fff;
  color: var(--muted);
  display: grid;
  place-items: center;
  cursor: pointer;
  flex-shrink: 0;
  transition: all 0.22s;
}
.collapse-btn:hover {
  color: var(--brand);
  border-color: #c9dbf3;
  background: #f5f9ff;
}

.sb-nav {
  flex: 1;
  overflow-y: auto;
  padding: 14px 10px 10px;
}

.nav-group {
  margin-bottom: 12px;
}

.nav-group-t {
  font-family: var(--mono);
  font-size: 9.5px;
  letter-spacing: 0.18em;
  text-transform: uppercase;
  color: #a4b2c5;
  padding: 0 12px 6px;
  white-space: nowrap;
  overflow: hidden;
}

.nav-item {
  position: relative;
  display: flex;
  align-items: center;
  gap: 11px;
  height: 42px;
  padding: 0 12px;
  border-radius: 11px;
  color: var(--text-2);
  font-size: 13.5px;
  margin-bottom: 2px;
  transition: all 0.2s var(--ease);
  white-space: nowrap;
  overflow: hidden;
}

.nav-item:hover {
  color: var(--brand-ink);
  background: #f3f8ff;
}

.nav-item.on {
  color: var(--brand-ink);
  font-weight: 600;
  background: linear-gradient(90deg, rgba(46, 116, 230, 0.12), rgba(46, 116, 230, 0.03));
}
.nav-item.on::before {
  content: '';
  position: absolute;
  left: 0;
  top: 11px;
  bottom: 11px;
  width: 3px;
  border-radius: 0 3px 3px 0;
  background: var(--brand);
}

.nav-item.on .nav-ic {
  color: var(--brand);
}

.nav-item.on .nav-dot {
  opacity: 1;
}

.nav-ic {
  display: grid;
  place-items: center;
  width: 20px;
  flex-shrink: 0;
  color: #7f8fa6;
}
.nav-item:hover .nav-ic {
  color: var(--brand);
}

.nav-dot {
  position: absolute;
  right: 12px;
  width: 5px;
  height: 5px;
  border-radius: 50%;
  background: var(--brand);
  opacity: 0;
  transition: opacity 0.22s;
}

.sb-foot {
  padding: 12px;
  border-top: 1px solid var(--line);
}

.status {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 11px;
  border-radius: 12px;
  background: #f8fbff;
  border: 1px solid var(--line);
  overflow: hidden;
}
.pulse-dot.off {
  background: #ef6a80;
  box-shadow: 0 0 0 3px rgba(239, 106, 128, 0.14);
}
.pulse-dot.off::after {
  border-color: rgba(239, 106, 128, 0.45);
}
.status-txt {
  display: flex;
  flex-direction: column;
  line-height: 1.35;
  white-space: nowrap;
  overflow: hidden;
}
.status-txt b {
  font-size: 11.5px;
  font-weight: 500;
  color: var(--text-2);
}
.status-txt i {
  font-style: normal;
  font-size: 10px;
  font-family: var(--mono);
  color: var(--dim);
}

.collapsed .brand-txt,
.collapsed .nav-t,
.collapsed .nav-group-t,
.collapsed .status-txt,
.collapsed .collapse-btn {
  display: none;
}
.collapsed .sb-brand {
  justify-content: center;
  padding: 0;
}
.collapsed .brand-link {
  flex: 0;
}
.collapsed .nav-item {
  justify-content: center;
  padding: 0;
}
.collapsed .nav-dot {
  right: 8px;
}
.collapsed .status {
  justify-content: center;
  padding: 10px 0;
}

/* ---------------- 主区 ---------------- */
.main {
  flex: 1;
  min-width: 0;
  margin-left: var(--sb);
  transition: margin-left 0.32s var(--ease);
  display: flex;
  flex-direction: column;
}

.topbar {
  position: sticky;
  top: 0;
  z-index: 30;
  height: 64px;
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 0 26px;
  background: rgba(255, 255, 255, 0.86);
  border-bottom: 1px solid var(--line);
  backdrop-filter: blur(14px);
}

.crumb {
  display: flex;
  align-items: center;
  gap: 9px;
  font-size: 13px;
  min-width: 0;
}
.crumb-g {
  color: var(--dim);
  font-size: 12px;
  letter-spacing: 0.04em;
}
.crumb-sep {
  color: #c3d0e1;
  transform: rotate(-90deg);
}
.crumb-t {
  color: var(--text);
  font-weight: 600;
}
.crumb-d {
  color: var(--dim);
  font-size: 12px;
  padding-left: 10px;
  border-left: 1px solid var(--line);
  margin-left: 2px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.top-right {
  margin-left: auto;
  display: flex;
  align-items: center;
  gap: 14px;
}
.clock {
  font-size: 12.5px;
  color: var(--muted);
  letter-spacing: 0.06em;
}
.user {
  position: relative;
}
.avatar {
  width: 32px;
  border: none;
  cursor: pointer;
  font-family: var(--mono);
  height: 32px;
  border-radius: 10px;
  display: grid;
  place-items: center;
  font-family: var(--mono);
  font-size: 11.5px;
  font-weight: 700;
  color: #fff;
  background: var(--grad-btn);
  box-shadow: 0 6px 14px -6px rgba(46, 116, 230, 0.7);
}

.user-menu {
  position: absolute;
  right: 0;
  top: calc(100% + 10px);
  width: 208px;
  background: #fff;
  border: 1px solid var(--line);
  border-radius: 13px;
  box-shadow: 0 18px 40px -18px rgba(16, 42, 80, 0.35);
  padding: 6px;
  z-index: 60;
}
.um-head {
  padding: 9px 11px 10px;
  border-bottom: 1px solid var(--line);
  margin-bottom: 5px;
  display: flex;
  flex-direction: column;
  gap: 1px;
}
.um-head b {
  font-size: 13px;
  font-weight: 600;
}
.um-head span {
  font-size: 10.5px;
  color: var(--muted);
}
.um-item {
  width: 100%;
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 9px 11px;
  border: none;
  background: transparent;
  border-radius: 9px;
  font-size: 12.5px;
  color: var(--text-2);
  cursor: pointer;
  transition: all 0.18s var(--ease);
  font-family: inherit;
}
.um-item:hover {
  background: #fef2f4;
  color: #b02139;
}

.content {
  padding: 24px 26px 48px;
  flex: 1;
}

.mob-btn {
  display: none;
  width: 34px;
  height: 34px;
  border-radius: 9px;
  border: 1px solid var(--line);
  background: #fff;
  color: var(--text);
  place-items: center;
  cursor: pointer;
}

.mob-mask {
  display: none;
}

@media (max-width: 1080px) {
  .crumb-d,
  .clock {
    display: none;
  }
}

@media (max-width: 860px) {
  .shell {
    --sb: 0px;
  }
  .sb {
    width: 250px;
    transform: translateX(-100%);
    box-shadow: 0 0 0 rgba(0, 0, 0, 0);
  }
  .mobile-open .sb {
    transform: none;
    box-shadow: 24px 0 60px -20px rgba(12, 32, 66, 0.3);
  }
  .collapsed .sb {
    width: 250px;
  }
  .shell.collapsed .brand-txt,
  .shell.collapsed .nav-t,
  .shell.collapsed .nav-group-t,
  .shell.collapsed .status-txt {
    display: flex;
  }
  .shell.collapsed .nav-item {
    justify-content: flex-start;
    padding: 0 12px;
  }
  .mob-btn {
    display: grid;
  }
  .mobile-open .mob-mask {
    display: block;
    position: fixed;
    inset: 0;
    z-index: 35;
    background: rgba(18, 36, 63, 0.3);
    backdrop-filter: blur(3px);
  }
  .content {
    padding: 18px 16px 40px;
  }
  .topbar {
    padding: 0 16px;
  }
}
</style>
