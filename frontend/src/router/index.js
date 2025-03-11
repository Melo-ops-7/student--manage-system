import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { setUnauthorizedHandler } from '@/api/http'

const routes = [
  {
    path: '/login',
    name: 'login',
    component: () => import('@/views/Login.vue'),
    meta: { layout: 'blank', title: '登录' },
  },
  {
    path: '/',
    name: 'home',
    component: () => import('@/views/Home.vue'),
    meta: { layout: 'site', title: '首页' },
  },
  {
    path: '/overview',
    name: 'overview',
    component: () => import('@/views/Overview.vue'),
    meta: { layout: 'shell', title: '总览', desc: '全链路运行视图', icon: 'gauge', group: '数据总览' },
  },
  {
    path: '/students',
    name: 'students',
    component: () => import('@/views/Students.vue'),
    meta: { layout: 'shell', title: '学生管理', desc: '学员档案与在读状态', icon: 'users', group: '业务模块' },
  },
  {
    path: '/classes',
    name: 'classes',
    component: () => import('@/views/Classes.vue'),
    meta: { layout: 'shell', title: '班级管理', desc: '开班计划与师资配置', icon: 'layers', group: '业务模块' },
  },
  {
    path: '/scores',
    name: 'scores',
    component: () => import('@/views/Scores.vue'),
    meta: { layout: 'shell', title: '成绩管理', desc: '考核成绩与达标情况', icon: 'chart', group: '业务模块' },
  },
  {
    path: '/employments',
    name: 'employments',
    component: () => import('@/views/Employments.vue'),
    meta: { layout: 'shell', title: '就业管理', desc: '就业进度与薪资去向', icon: 'briefcase', group: '业务模块' },
  },
  {
    path: '/teachers',
    name: 'teachers',
    component: () => import('@/views/Teachers.vue'),
    meta: { layout: 'shell', title: '教师团队', desc: '班主任 · 授课 · 助教', icon: 'badge', group: '业务模块' },
  },
  {
    path: '/statistics',
    name: 'statistics',
    component: () => import('@/views/Statistics.vue'),
    meta: { layout: 'shell', title: '统计分析', desc: '8 张决策报表', icon: 'activity', group: '数据洞察' },
  },
  { path: '/:pathMatch(.*)*', redirect: '/' },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior(to) {
    if (to.hash) return { el: to.hash, behavior: 'smooth' }
    return { top: 0 }
  },
})

setUnauthorizedHandler(() => {
  const auth = useAuthStore()
  auth.clearSession()
  if (router.currentRoute.value.name !== 'login') {
    router.replace({
      name: 'login',
      query:
        router.currentRoute.value.fullPath && router.currentRoute.value.fullPath !== '/'
          ? { redirect: router.currentRoute.value.fullPath }
          : {},
    })
  }
})

router.beforeEach(async (to) => {
  const auth = useAuthStore()

  if (to.name === 'login') {
    if (!auth.isAuthenticated) return true
    const ok = await auth.ensureVerified()
    if (!ok) return true
    const redirect = to.query.redirect
    return typeof redirect === 'string' && redirect.startsWith('/') ? redirect : '/'
  }

  if (!auth.isAuthenticated) {
    return {
      name: 'login',
      query: to.fullPath && to.fullPath !== '/' ? { redirect: to.fullPath } : {},
      replace: true,
    }
  }

  const ok = await auth.ensureVerified()
  if (!ok) {
    return {
      name: 'login',
      query: to.fullPath && to.fullPath !== '/' ? { redirect: to.fullPath } : {},
      replace: true,
    }
  }

  return true
})

router.afterEach((to) => {
  const t = to.meta?.title
  if (to.name === 'login') {
    document.title = '登录 · 学生管理信息系统'
    return
  }
  document.title = t && to.name !== 'home' ? `${t} · 学生管理信息系统` : '学生管理信息系统'
})

export default router
