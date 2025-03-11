<template>
  <div class="site">
    <!-- ============ 导航 ============ -->
    <header class="nav" :class="{ solid: scrolled }">
      <div class="wrap nav-in">
        <RouterLink to="/" class="logo">
          <img src="/brand/logo-mark.svg" alt="系统标志" class="logo-mark" />
          <span class="logo-word">
            <b>学生管理信息系统</b>
            <i>STUDENT MGMT SYSTEM</i>
          </span>
        </RouterLink>

        <nav class="links">
          <a v-for="l in links" :key="l.href" :href="l.href">{{ l.label }}</a>
        </nav>

        <div class="nav-right">
          <span class="live">
            <span class="pulse-dot" :class="{ off: !apiOnline }"></span>
            {{ apiOnline ? '数据服务已连接' : '数据服务未连接' }}
          </span>
          <button class="btn btn-sm btn-ghost" @click="doLogout">退出</button>
          <RouterLink to="/overview" class="btn btn-primary btn-sm">
            进入系统 <Icon name="arrow" :size="14" />
          </RouterLink>
        </div>
      </div>
    </header>

    <!-- ============ HERO ============ -->
    <section class="hero">
      <div class="hero-grid">
        <div class="hero-copy rise">
          <div class="eyebrow">STUDENT MANAGEMENT INFORMATION SYSTEM</div>
          <h1>
            学生管理<br />
            <span class="grad-text">信息系统</span>
          </h1>
          <p class="lede">
            学员档案、开班排课、周考核成绩、就业去向与师资配置，全部收进同一个系统。
            每个数字都可下钻到人，每次改动都有据可查。
          </p>

          <div class="cta-row">
            <RouterLink to="/overview" class="btn btn-primary">
              <Icon name="gauge" :size="16" /> 打开总览
            </RouterLink>
            <a href="#modules" class="btn">
              浏览业务模块 <Icon name="arrow" :size="15" />
            </a>
          </div>

          <div class="hero-stats">
            <div v-for="s in heroStats" :key="s.label" class="hs">
              <b class="num">{{ s.value }}</b>
              <span>{{ s.label }}</span>
            </div>
          </div>
        </div>

        <!-- 右侧实时看板 -->
        <div class="hero-hud rise" style="animation-delay: 0.1s">
          <div class="hud panel">
            <div class="hud-head">
              <div class="row" style="gap: 8px">
                <span class="pulse-dot"></span>
                <b>就业实时看板</b>
              </div>
              <span class="mono-label">LIVE</span>
            </div>

            <div class="hud-body">
              <div class="donut-wrap">
                <svg viewBox="0 0 120 120" class="donut">
                  <circle cx="60" cy="60" r="50" class="track" />
                  <circle
                    cx="60"
                    cy="60"
                    r="50"
                    class="bar"
                    :style="{ strokeDashoffset: 314 - (314 * rate) / 100 }"
                  />
                </svg>
                <div class="donut-c">
                  <b class="num">{{ rate }}<i>%</i></b>
                  <span>就业达成率</span>
                </div>
              </div>

              <div class="hud-list">
                <div v-for="k in hudKpis" :key="k.label" class="hud-row">
                  <span class="dot" :style="{ color: k.color }"></span>
                  <span class="hl">{{ k.label }}</span>
                  <b class="num">{{ k.value }}</b>
                </div>
              </div>
            </div>

            <div class="bars-head">
              <span class="mono-label">班级规模分布</span>
            </div>
            <div class="hud-bars">
              <div v-for="b in classBars" :key="b.name" class="hud-bar" :title="b.name">
                <span class="bb" :style="{ height: b.h + '%' }"></span>
                <i>{{ b.short }}</i>
              </div>
            </div>

            <div class="float-chip">
              <Icon name="bolt" :size="14" />
              <div>
                <b class="num">{{ avgSalary }}K</b>
                <span>平均就业薪资</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- ============ 指标条 ============ -->
    <section class="metrics wrap">
      <div v-for="(m, i) in metrics" :key="m.label" class="metric rise" :style="{ animationDelay: i * 0.06 + 's' }">
        <div class="m-top">
          <span class="m-ic"><Icon :name="m.icon" :size="16" /></span>
          <span>{{ m.en }}</span>
        </div>
        <b class="num">{{ m.value }}<i v-if="m.suffix">{{ m.suffix }}</i></b>
        <span class="m-label">{{ m.label }}</span>
      </div>
    </section>

    <!-- ============ 模块 ============ -->
    <section id="modules" class="section wrap">
      <div class="sec-head">
        <div>
          <div class="eyebrow">MODULES · 07</div>
          <h2>七个模块，覆盖学员全周期</h2>
        </div>
        <p>从入学建档到 offer 落袋，每个环节都能查、能改、能追溯。左侧导航常驻，任何一页都能直接进入。</p>
      </div>

      <div class="mod-grid">
        <RouterLink
          v-for="(m, i) in modules"
          :key="m.to"
          :to="m.to"
          class="mod panel panel-hover rise"
          :style="{ animationDelay: i * 0.04 + 's' }"
        >
          <div class="mod-top">
            <div class="mod-ic"><Icon :name="m.icon" :size="20" /></div>
            <span class="mod-idx num">0{{ i + 1 }}</span>
          </div>
          <h3>{{ m.title }}</h3>
          <i class="mod-en">{{ m.en }}</i>
          <p>{{ m.desc }}</p>
          <div class="mod-foot">
            <span class="chip chip-blue">{{ m.count }}</span>
            <span class="mod-go"><Icon name="arrow" :size="15" /></span>
          </div>
        </RouterLink>

        <RouterLink to="/overview" class="mod mod-cta">
          <div class="cta-in">
            <div class="cta-ic"><Icon name="arrow" :size="19" /></div>
            <h3>进入总览</h3>
            <p>七个模块已全部打通</p>
            <span class="mono-label">OPEN OVERVIEW</span>
          </div>
        </RouterLink>
      </div>
    </section>

    <!-- ============ 数据预览 ============ -->
    <section id="preview" class="section wrap">
      <div class="sec-head">
        <div>
          <div class="eyebrow">INSIGHT PREVIEW</div>
          <h2>系统里的数据，长这样</h2>
        </div>
        <p>下面两张图取自总览页与统计模块，全部由实时接口渲染，不含任何静态示意数据。</p>
      </div>

      <div class="preview">
        <div class="panel pv-chart">
          <div class="panel-h">
            <div class="panel-title">各班级男女构成</div>
            <span class="panel-sub">/statistics/requestclass</span>
          </div>
          <div class="panel-body">
            <EChart v-if="classStatChart" :option="classStatChart" :height="264" />
            <div v-else class="empty" style="padding: 40px">暂无可展示的班级数据</div>
          </div>
        </div>

        <div class="panel pv-side">
          <div class="panel-h">
            <div class="panel-title">薪资 TOP 5</div>
            <span class="panel-sub">/statistics/employments/maxsalary</span>
          </div>
          <div class="panel-body">
            <div v-if="topSalary.length" class="top-list">
              <div v-for="(t, i) in topSalary" :key="i" class="top-item">
                <span class="rank num" :class="{ gold: i === 0 }">{{ String(i + 1).padStart(2, '0') }}</span>
                <div class="ti-main">
                  <b>{{ t.stu_name }}</b>
                  <i>{{ t.class_name }} · {{ t.company_name || '待定' }}</i>
                  <div class="bar"><span :style="{ width: salaryPct(t.salary) }"></span></div>
                </div>
                <b class="num tk-salary">{{ fmtMoney(t.salary) }}</b>
              </div>
            </div>
            <div v-else class="empty" style="padding: 40px">暂无就业薪资数据</div>
          </div>
        </div>
      </div>
    </section>

    <!-- ============ 数据链路 ============ -->
    <section id="flow" class="section wrap">
      <div class="sec-head">
        <div>
          <div class="eyebrow">DATA FLOW</div>
          <h2>一条数据，走完四个环节</h2>
        </div>
        <p>建档、开课、考核、就业四个环节共用同一份学员 ID，前端各模块之间可以互相跳转核对。</p>
      </div>

      <div class="flow">
        <div v-for="(f, i) in flow" :key="f.t" class="flow-item">
          <div class="flow-node">
            <span class="num">0{{ i + 1 }}</span>
          </div>
          <h4>{{ f.t }}</h4>
          <p>{{ f.d }}</p>
        </div>
        <div class="flow-line"></div>
      </div>
    </section>

    <!-- ============ CTA ============ -->
    <section class="cta wrap">
      <div class="cta-box panel">
        <div class="cta-txt">
          <div class="eyebrow">READY</div>
          <h2>选择一个模块，<span class="grad-text">直接开始操作</span></h2>
          <p>总览 · 学生 · 班级 · 成绩 · 就业 · 教师 · 统计，一个入口全部打通。</p>
        </div>
        <RouterLink to="/overview" class="btn btn-primary cta-btn">
          立即进入 <Icon name="arrow" :size="16" />
        </RouterLink>
      </div>
    </section>

    <!-- ============ 页脚 ============ -->
    <footer class="foot">
      <div class="wrap foot-in">
        <div class="foot-brand">
          <div class="foot-logo">
            <img src="/brand/logo-mark.svg" alt="系统标志" />
            <b>学生管理信息系统</b>
          </div>
          <p>学生档案 · 班级排课 · 成绩考核 · 就业跟踪 · 师资管理</p>
        </div>
        <div class="foot-links">
          <div>
            <b>数据总览</b>
            <RouterLink to="/overview">总览</RouterLink>
            <RouterLink to="/statistics">统计分析</RouterLink>
          </div>
          <div>
            <b>业务模块</b>
            <RouterLink to="/students">学生管理</RouterLink>
            <RouterLink to="/classes">班级管理</RouterLink>
            <RouterLink to="/scores">成绩管理</RouterLink>
          </div>
          <div>
            <b>其他</b>
            <RouterLink to="/employments">就业管理</RouterLink>
            <RouterLink to="/teachers">教师团队</RouterLink>
          </div>
        </div>
      </div>
      <div class="wrap foot-bot">
        <span>© 2026 学生管理信息系统</span>
        <span class="mono-label">STUDENT MGMT SYSTEM · V2.0</span>
      </div>
    </footer>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import Icon from '@/components/Icon.vue'
import EChart from '@/components/EChart.vue'
import { healthApi, statsApi } from '@/api'
import { useAuthStore } from '@/stores/auth'
import { fmtMoney } from '@/utils/format'
import { tooltip, catAxis, valAxis, splitLabel } from '@/utils/chart'
import { confirmDialog } from '@/utils/confirm'
import { toast } from '@/utils/toast'

const router = useRouter()
const auth = useAuthStore()

async function doLogout() {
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

const scrolled = ref(false)
const apiOnline = ref(true)
const onScroll = () => (scrolled.value = window.scrollY > 16)
onMounted(() => window.addEventListener('scroll', onScroll, { passive: true }))
onUnmounted(() => window.removeEventListener('scroll', onScroll))

const links = [
  { href: '#modules', label: '业务模块' },
  { href: '#preview', label: '数据预览' },
  { href: '#flow', label: '数据链路' },
]

/* ---------------- 后端聚合统计数据 ---------------- */
const overview = ref({
  student_count: 0,
  class_count: 0,
  teacher_count: 0,
  employed_count: 0,
  unemployed_count: 0,
  employment_rate: 0,
  avg_salary: 0,
})
const classStats = ref([])
const topSalary = ref([])

const employedCount = computed(() => overview.value.employed_count || 0)
const studentCount = computed(() => overview.value.student_count || 0)
const classCount = computed(() => overview.value.class_count || 0)
const teacherCount = computed(() => overview.value.teacher_count || 0)
const rate = computed(() => overview.value.employment_rate || 0)

const avgSalary = computed(() => {
  const val = Number(overview.value.avg_salary || 0)
  return val > 0 ? (val / 1000).toFixed(1) : '—'
})

const heroStats = computed(() => [
  { value: studentCount.value || '—', label: '在读学员' },
  { value: classCount.value || '—', label: '开班班级' },
  { value: teacherCount.value || '—', label: '在岗教师' },
])

const hudKpis = computed(() => [
  { label: '已就业', value: employedCount.value, color: '#16B884' },
  { label: '待就业', value: overview.value.unemployed_count || 0, color: '#F0A13C' },
  { label: '班级数', value: classCount.value, color: '#2E74E6' },
])

const classBars = computed(() => {
  const list = classStats.value.slice(0, 7)
  const max = Math.max(1, ...list.map((c) => c.total))
  return list.map((c, i) => {
    const code = String(c.class_name || '').match(/\d{3,4}/)
    return {
      name: c.class_name,
      short: code ? code[0] : String(i + 1).padStart(2, '0'),
      h: Math.max(12, Math.round((c.total / max) * 100)),
    }
  })
})

const metrics = computed(() => [
  { label: '累计学员档案', en: 'TRAINEES', icon: 'users', value: studentCount.value, suffix: '' },
  { label: '开班班级', en: 'CLASSES', icon: 'layers', value: classCount.value, suffix: '' },
  { label: '已拿 offer', en: 'OFFERS', icon: 'briefcase', value: employedCount.value, suffix: '' },
  { label: '平均就业薪资', en: 'AVG SALARY', icon: 'bolt', value: avgSalary.value, suffix: avgSalary.value === '—' ? '' : 'K' },
])

const modules = computed(() => [
  { to: '/overview', title: '总览', en: 'OVERVIEW', icon: 'gauge', desc: '关键指标、结构分布、就业漏斗，一屏看清全局。', count: '实时 KPI' },
  { to: '/students', title: '学生管理', en: 'STUDENTS', icon: 'users', desc: '学员档案建档、编辑与检索，支持模糊姓名与多维筛选。', count: `${studentCount.value} 份档案` },
  { to: '/classes', title: '班级管理', en: 'CLASSES', icon: 'layers', desc: '开班计划与三位老师配置，班内学员一览。', count: `${classCount.value} 个班级` },
  { to: '/scores', title: '成绩管理', en: 'SCORES', icon: 'chart', desc: '按考核序次录入与改分，达标情况即时可读。', count: '周考核' },
  { to: '/employments', title: '就业管理', en: 'EMPLOYMENT', icon: 'briefcase', desc: '就业开放 / offer 下发双阶段，薪资与公司全记录。', count: `${employedCount.value} 人已就业` },
  { to: '/teachers', title: '教师团队', en: 'TEACHERS', icon: 'badge', desc: '班主任、授课老师、助教三类职称统一维护。', count: `${teacherCount.value} 位教师` },
  { to: '/statistics', title: '统计分析', en: 'ANALYTICS', icon: 'activity', desc: '8 张决策报表：班级结构、平均分、就业时长与薪资榜。', count: '8 张报表' },
])

const flow = [
  { t: '学员建档', d: '录入生源地、院校、专业、学历与顾问，形成唯一学员档案' },
  { t: '开班排课', d: '分配班主任、授课老师与助教，学员归入班级统一管理' },
  { t: '周期考核', d: '按考核序次录入成绩，统计平均分、及格率与全科达标情况' },
  { t: '就业跟踪', d: '记录就业开放时间、offer 时间、公司与薪资，自动计算周期' },
]

const salaryPct = (v) => {
  const max = Math.max(...topSalary.value.map((t) => Number(t.salary) || 0), 1)
  return `${Math.max(8, ((Number(v) || 0) / max) * 100)}%`
}

const classStatChart = computed(() => {
  if (!classStats.value.length) return null
  const names = classStats.value.map((c) => c.class_name)
  return {
    tooltip: { ...tooltip, trigger: 'axis', axisPointer: { type: 'shadow' } },
    legend: {
      right: 0,
      top: 0,
      itemWidth: 8,
      itemHeight: 8,
      icon: 'circle',
      textStyle: { color: '#6b7d95', fontSize: 11.5 },
    },
    grid: { left: 6, right: 8, top: 34, bottom: 4, containLabel: true },
    xAxis: {
      ...catAxis,
      data: names,
      axisLabel: { ...catAxis.axisLabel, interval: 0, lineHeight: 15, formatter: (v) => splitLabel(v) },
    },
    yAxis: { ...valAxis },
    series: [
      {
        name: '男生',
        type: 'bar',
        stack: 'g',
        barWidth: 16,
        itemStyle: { color: '#2E74E6', borderRadius: [0, 0, 0, 0] },
        data: classStats.value.map((c) => c.man_num),
      },
      {
        name: '女生',
        type: 'bar',
        stack: 'g',
        itemStyle: { color: '#31B8E6', borderRadius: [4, 4, 0, 0] },
        data: classStats.value.map((c) => c.women_num),
      },
    ],
  }
})

onMounted(async () => {
  const [hp, ov, cs, ms] = await Promise.allSettled([
    healthApi.check(),
    statsApi.overview({ silent: true }),
    statsApi.classHeadcount({ page: 1, size: 50 }, { silent: true }),
    statsApi.topSalary({ limit: 5 }, { silent: true }),
  ])
  if (ov.status === 'fulfilled' && ov.value?.data) overview.value = ov.value.data
  if (cs.status === 'fulfilled') classStats.value = cs.value?.data?.items || []
  if (ms.status === 'fulfilled') topSalary.value = ms.value?.data?.items || []
  apiOnline.value = hp.status === 'fulfilled' && hp.value?.data?.status === 'ok'
})
</script>

<style scoped>
.site {
  position: relative;
  z-index: 2;
}

/* ---------------- 导航 ---------------- */
.nav {
  position: fixed;
  inset: 0 0 auto;
  z-index: 50;
  transition: all 0.3s var(--ease);
  border-bottom: 1px solid transparent;
}
.nav.solid {
  background: rgba(255, 255, 255, 0.88);
  backdrop-filter: blur(16px);
  border-bottom-color: var(--line);
  box-shadow: 0 6px 20px -16px rgba(16, 42, 80, 0.4);
}
.nav-in {
  height: 72px;
  display: flex;
  align-items: center;
  gap: 24px;
}
.logo {
  display: flex;
  align-items: center;
  gap: 11px;
}
.logo-mark {
  height: 30px;
  width: auto;
}
.logo-word {
  display: flex;
  flex-direction: column;
  line-height: 1.25;
}
.logo-word b {
  font-size: 15.5px;
  letter-spacing: 0.02em;
  font-weight: 600;
}
.logo-word i {
  font-family: var(--mono);
  font-style: normal;
  font-size: 8px;
  letter-spacing: 0.12em;
  color: var(--brand);
  opacity: 0.6;
}
.links {
  display: flex;
  gap: 2px;
  margin-left: 14px;
}
.links a {
  padding: 7px 13px;
  border-radius: 9px;
  font-size: 13.5px;
  color: var(--text-2);
  transition: all 0.2s;
}
.links a:hover {
  color: var(--brand-ink);
  background: #f2f7ff;
}
.nav-right {
  margin-left: auto;
  display: flex;
  align-items: center;
  gap: 16px;
}
.live {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12px;
  color: var(--muted);
}
.live .pulse-dot.off {
  background: #ef6a80;
  box-shadow: 0 0 0 3px rgba(239, 106, 128, 0.14);
}
.live .pulse-dot.off::after {
  border-color: rgba(239, 106, 128, 0.45);
}

/* ---------------- HERO ---------------- */
.hero {
  position: relative;
  padding: 146px 0 42px;
  overflow: hidden;
}
.hero::before {
  content: '';
  position: absolute;
  top: -220px;
  left: 50%;
  width: 1100px;
  height: 900px;
  transform: translateX(-58%);
  background: radial-gradient(circle at 50% 50%, rgba(46, 116, 230, 0.09), transparent 62%);
  pointer-events: none;
}
.hero-grid {
  width: min(1240px, calc(100% - 56px));
  margin: 0 auto;
  display: grid;
  grid-template-columns: 1.02fr 0.98fr;
  gap: 52px;
  align-items: center;
  position: relative;
}
.hero-copy h1 {
  font-size: clamp(32px, 3.8vw, 50px);
  line-height: 1.18;
  letter-spacing: -0.015em;
  font-weight: 700;
  margin: 16px 0 18px;
}
.lede {
  font-size: 14.5px;
  color: var(--muted);
  line-height: 1.9;
  max-width: 500px;
}
.cta-row {
  display: flex;
  gap: 12px;
  margin: 28px 0 34px;
  flex-wrap: wrap;
}
.hero-stats {
  display: flex;
  gap: 40px;
  padding-top: 22px;
  border-top: 1px solid var(--line);
  max-width: 440px;
}
.hs {
  display: flex;
  flex-direction: column;
  gap: 1px;
}
.hs b {
  font-size: 25px;
  font-weight: 700;
  letter-spacing: -0.02em;
  color: var(--text);
}
.hs span {
  font-size: 11.5px;
  color: var(--dim);
  letter-spacing: 0.04em;
}

/* 右侧看板 */
.hero-hud {
  position: relative;
}
.hud {
  padding: 18px 20px 20px;
  border-radius: var(--r-lg);
}
.hud-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding-bottom: 14px;
  border-bottom: 1px solid var(--line);
}
.hud-head b {
  font-size: 13.5px;
  font-weight: 600;
}
.hud-body {
  display: grid;
  grid-template-columns: 128px 1fr;
  gap: 14px;
  align-items: center;
  padding: 16px 0 4px;
}
.donut-wrap {
  position: relative;
  display: grid;
  place-items: center;
}
.donut {
  width: 128px;
  height: 128px;
  transform: rotate(-90deg);
}
.donut .track {
  fill: none;
  stroke: #eef3fa;
  stroke-width: 10;
}
.donut .bar {
  fill: none;
  stroke: #2e74e6;
  stroke-width: 10;
  stroke-linecap: round;
  stroke-dasharray: 314;
  transition: stroke-dashoffset 1.2s var(--ease);
}
.donut-c {
  position: absolute;
  display: flex;
  flex-direction: column;
  align-items: center;
  line-height: 1.1;
}
.donut-c b {
  font-size: 26px;
  font-weight: 700;
  color: var(--text);
}
.donut-c b i {
  font-style: normal;
  font-size: 13px;
  color: var(--muted);
  margin-left: 1px;
}
.donut-c span {
  font-size: 10.5px;
  color: var(--muted);
  margin-top: 3px;
}
.hud-list {
  display: flex;
  flex-direction: column;
  gap: 9px;
}
.hud-row {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12.5px;
  padding: 7px 10px;
  border-radius: 9px;
  background: #f8fbff;
  border: 1px solid #eef3fa;
}
.hud-row .hl {
  color: var(--muted);
}
.hud-row b {
  margin-left: auto;
  font-size: 14px;
  font-weight: 600;
  color: var(--text);
}
.bars-head {
  display: flex;
  justify-content: flex-start;
  padding: 12px 2px 8px;
  margin-top: 2px;
  border-top: 1px solid var(--line);
}
.hud-bars {
  display: flex;
  align-items: flex-end;
  gap: 8px;
  height: 78px;
  padding: 0 2px;
}
.hud-bar {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: flex-end;
  height: 100%;
  gap: 5px;
}
.hud-bar .bb {
  width: 100%;
  max-width: 26px;
  border-radius: 5px 5px 2px 2px;
  background: linear-gradient(180deg, #7fb2f5, #2e74e6);
  transition: height 0.9s var(--ease);
}
.hud-bar i {
  font-style: normal;
  font-size: 9.5px;
  color: var(--dim);
  font-family: var(--mono);
  white-space: nowrap;
}
.float-chip {
  position: absolute;
  right: -14px;
  top: -16px;
  display: flex;
  align-items: center;
  gap: 9px;
  padding: 9px 13px;
  border-radius: 12px;
  background: #fff;
  border: 1px solid var(--line);
  box-shadow: 0 14px 30px -14px rgba(16, 42, 80, 0.35);
  color: var(--brand);
}
.float-chip div {
  display: flex;
  flex-direction: column;
  line-height: 1.2;
}
.float-chip b {
  font-size: 15px;
  color: var(--text);
}
.float-chip span {
  font-size: 10px;
  color: var(--muted);
}

/* ---------------- 指标条 ---------------- */
.metrics {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 14px;
  margin-top: 46px;
}
.metric {
  padding: 18px 20px 16px;
  border-radius: var(--r);
  background: #fff;
  border: 1px solid var(--line);
  box-shadow: var(--sh);
  position: relative;
  overflow: hidden;
}
.metric::before {
  content: '';
  position: absolute;
  left: 0;
  top: 0;
  bottom: 0;
  width: 3px;
  background: var(--grad-btn);
  opacity: 0.85;
}
.m-top {
  display: flex;
  align-items: center;
  gap: 8px;
  font-family: var(--mono);
  font-size: 9.5px;
  letter-spacing: 0.15em;
  color: var(--dim);
  text-transform: uppercase;
}
.m-ic {
  width: 24px;
  height: 24px;
  display: grid;
  place-items: center;
  border-radius: 7px;
  background: #eef4fe;
  color: var(--brand);
}
.metric > b {
  display: block;
  font-size: 27px;
  font-weight: 700;
  letter-spacing: -0.02em;
  margin: 8px 0 0;
  color: var(--text);
}
.metric > b i {
  font-style: normal;
  font-size: 13px;
  color: var(--muted);
  margin-left: 2px;
}
.m-label {
  font-size: 11.5px;
  color: var(--muted);
}

/* ---------------- 通用段 ---------------- */
.section {
  padding-top: 84px;
}
.sec-head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 40px;
  margin-bottom: 26px;
}
.sec-head h2 {
  font-size: clamp(22px, 2.4vw, 29px);
  font-weight: 700;
  letter-spacing: -0.015em;
  margin-top: 10px;
}
.sec-head > p {
  max-width: 400px;
  font-size: 13px;
  color: var(--muted);
  line-height: 1.8;
}

/* ---------------- 模块 ---------------- */
.mod-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 14px;
}
.mod {
  display: flex;
  flex-direction: column;
  padding: 18px 18px 16px;
  min-height: 196px;
}
.mod-top {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  margin-bottom: 14px;
}
.mod-ic {
  width: 38px;
  height: 38px;
  border-radius: 11px;
  display: grid;
  place-items: center;
  background: linear-gradient(140deg, #eaf2fe, #f6faff);
  border: 1px solid #dbe8fa;
  color: var(--brand);
  transition: all 0.3s var(--ease);
}
.mod:hover .mod-ic {
  background: var(--grad-btn);
  border-color: transparent;
  color: #fff;
  box-shadow: 0 8px 18px -8px rgba(46, 116, 230, 0.8);
}
.mod-idx {
  font-size: 11px;
  color: #c3d0e1;
  letter-spacing: 0.08em;
}
.mod h3 {
  font-size: 15px;
  font-weight: 600;
  letter-spacing: 0.01em;
}
.mod-en {
  font-family: var(--mono);
  font-style: normal;
  font-size: 9px;
  letter-spacing: 0.16em;
  color: var(--dim);
  margin: 2px 0 8px;
}
.mod p {
  font-size: 12.5px;
  color: var(--muted);
  line-height: 1.65;
  flex: 1;
}
.mod-foot {
  margin-top: 14px;
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.mod-go {
  width: 26px;
  height: 26px;
  border-radius: 8px;
  display: grid;
  place-items: center;
  color: var(--dim);
  border: 1px solid var(--line);
  transition: all 0.25s var(--ease);
}
.mod:hover .mod-go {
  color: #fff;
  background: var(--brand);
  border-color: var(--brand);
  transform: translateX(2px);
}

.mod-cta {
  display: flex;
  justify-content: center;
  align-items: center;
  text-align: center;
  overflow: hidden;
  border-color: #cfe1fb;
  background:
    radial-gradient(120% 100% at 50% 0%, rgba(46, 116, 230, 0.14), transparent 66%),
    linear-gradient(160deg, #f7fbff, #eef5ff);
  box-shadow: none;
}
.mod-cta:hover {
  border-color: #a9c8f0;
  box-shadow: 0 20px 40px -24px rgba(46, 116, 230, 0.5);
}
.cta-in {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 5px;
}
.cta-ic {
  width: 40px;
  height: 40px;
  border-radius: 12px;
  display: grid;
  place-items: center;
  background: var(--grad-btn);
  color: #fff;
  box-shadow: 0 10px 22px -10px rgba(46, 116, 230, 0.9);
  margin-bottom: 6px;
  transition: transform 0.35s var(--ease);
}
.mod-cta:hover .cta-ic {
  transform: translateX(4px) scale(1.05);
}
.mod-cta h3 {
  font-size: 16px;
  color: var(--brand-ink);
}
.mod-cta p {
  flex: 0;
  margin: 0 0 6px;
  font-size: 11.5px;
}
.mod-cta .mono-label {
  color: var(--brand);
  opacity: 0.6;
}

/* ---------------- 数据预览 ---------------- */
.preview {
  display: grid;
  grid-template-columns: 1.35fr 1fr;
  gap: 14px;
  align-items: start;
}
.pv-chart,
.pv-side {
  padding-bottom: 4px;
}
.top-list {
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.top-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 11px 0;
  border-bottom: 1px dashed #eef3fa;
}
.top-item:last-child {
  border-bottom: none;
}
.rank {
  width: 24px;
  height: 24px;
  display: grid;
  place-items: center;
  border-radius: 7px;
  font-size: 10.5px;
  color: var(--muted);
  background: #f4f7fc;
  flex-shrink: 0;
}
.rank.gold {
  color: #96610d;
  background: #fdf3e0;
  border: 1px solid #f5e2bf;
}
.ti-main {
  flex: 1;
  min-width: 0;
}
.ti-main b {
  font-size: 13px;
  font-weight: 600;
}
.ti-main i {
  display: block;
  font-style: normal;
  font-size: 11px;
  color: var(--dim);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  margin: 1px 0 5px;
}
.bar {
  height: 4px;
  border-radius: 99px;
  background: #eff4fb;
  overflow: hidden;
}
.bar span {
  display: block;
  height: 100%;
  border-radius: 99px;
  background: linear-gradient(90deg, #2e74e6, #31b8e6);
}
.tk-salary {
  font-size: 13.5px;
  font-weight: 600;
  color: var(--brand);
  flex-shrink: 0;
}

/* ---------------- 数据链路 ---------------- */
.flow {
  position: relative;
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 18px;
  padding-top: 8px;
}
.flow-line {
  position: absolute;
  top: 31px;
  left: 6%;
  right: 6%;
  height: 1px;
  background: repeating-linear-gradient(90deg, #cfe0f5 0 8px, transparent 8px 16px);
  z-index: 0;
}
.flow-item {
  position: relative;
  z-index: 1;
  text-align: center;
  padding: 0 8px;
}
.flow-node {
  width: 46px;
  height: 46px;
  margin: 0 auto 14px;
  border-radius: 14px;
  display: grid;
  place-items: center;
  background: #fff;
  border: 1px solid #cfe1fb;
  color: var(--brand);
  font-size: 13px;
  font-weight: 600;
  box-shadow: 0 8px 20px -12px rgba(46, 116, 230, 0.5);
}
.flow-item h4 {
  font-size: 14.5px;
  font-weight: 600;
  margin-bottom: 5px;
}
.flow-item p {
  font-size: 12px;
  color: var(--muted);
  line-height: 1.7;
}

/* ---------------- CTA ---------------- */
.cta {
  padding-top: 84px;
}
.cta-box {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 32px;
  padding: 34px 36px;
  border-radius: var(--r-xl);
  background:
    radial-gradient(90% 140% at 0% 0%, rgba(46, 116, 230, 0.12), transparent 60%),
    linear-gradient(120deg, #ffffff, #f3f8ff);
  border-color: #d7e6fa;
  overflow: hidden;
}
.cta-txt h2 {
  font-size: clamp(21px, 2.3vw, 27px);
  font-weight: 700;
  margin: 10px 0 8px;
  letter-spacing: -0.01em;
}
.cta-txt p {
  font-size: 13px;
  color: var(--muted);
}
.cta-btn {
  flex-shrink: 0;
  height: 44px;
  padding: 0 24px;
  font-size: 14px;
}

/* ---------------- 页脚 ---------------- */
.foot {
  margin-top: 84px;
  padding-top: 44px;
  border-top: 1px solid var(--line);
  background: rgba(255, 255, 255, 0.6);
}
.foot-in {
  display: flex;
  justify-content: space-between;
  gap: 60px;
  padding-bottom: 34px;
}
.foot-logo {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 12px;
}
.foot-logo img {
  height: 26px;
  width: auto;
}
.foot-logo b {
  font-size: 15px;
  letter-spacing: 0.01em;
}
.foot-brand p {
  font-size: 12px;
  color: var(--dim);
  line-height: 1.9;
}
.foot-links {
  display: flex;
  gap: 72px;
}
.foot-links > div {
  display: flex;
  flex-direction: column;
  gap: 7px;
  font-size: 12.5px;
}
.foot-links b {
  font-size: 11px;
  font-family: var(--mono);
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: var(--dim);
  margin-bottom: 3px;
}
.foot-links a,
.foot-links span {
  color: var(--muted);
  transition: color 0.2s;
}
.foot-links a:hover {
  color: var(--brand);
}
.foot-bot {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
  padding: 16px 0 26px;
  border-top: 1px solid var(--line);
  font-size: 11.5px;
  color: var(--dim);
}

/* ---------------- 响应式 ---------------- */
@media (max-width: 1180px) {
  .links,
  .live {
    display: none;
  }
  .mod-grid {
    grid-template-columns: repeat(3, 1fr);
  }
}

@media (max-width: 980px) {
  .hero-grid {
    grid-template-columns: 1fr;
    gap: 36px;
  }
  .hero {
    padding-top: 120px;
  }
  .metrics {
    grid-template-columns: repeat(2, 1fr);
  }
  .preview {
    grid-template-columns: 1fr;
  }
  .flow {
    grid-template-columns: repeat(2, 1fr);
    gap: 28px;
  }
  .flow-line {
    display: none;
  }
  .sec-head {
    flex-direction: column;
    align-items: flex-start;
    gap: 12px;
  }
}

@media (max-width: 760px) {
  .nav-in {
    height: 64px;
  }
  .logo-word b {
    font-size: 14px;
  }
  .logo-word i {
    display: none;
  }
  .nav-right .btn {
    display: none;
  }
  .hero {
    padding-top: 100px;
  }
  .hero-copy h1 {
    font-size: 30px;
  }
  .hero-copy .eyebrow {
    font-size: 9.5px;
    letter-spacing: 0.12em;
  }
  .hero-stats {
    gap: 26px;
  }
  .hs b {
    font-size: 21px;
  }
  .hud-body {
    grid-template-columns: 106px 1fr;
  }
  .donut {
    width: 106px;
    height: 106px;
  }
  .donut-c b {
    font-size: 21px;
  }
  .float-chip {
    right: -6px;
  }
  .metrics {
    gap: 10px;
    margin-top: 34px;
  }
  .metric {
    padding: 14px 15px 13px;
  }
  .metric > b {
    font-size: 22px;
  }
  .section {
    padding-top: 60px;
  }
  .mod-grid {
    grid-template-columns: 1fr;
  }
  .mod {
    min-height: auto;
  }
  .flow {
    grid-template-columns: 1fr;
    gap: 22px;
  }
  .flow-item {
    text-align: left;
    display: grid;
    grid-template-columns: 46px 1fr;
    gap: 0 14px;
    align-items: center;
  }
  .flow-node {
    margin: 0;
    grid-row: span 2;
  }
  .flow-item h4 {
    margin: 0;
  }
  .cta-box {
    flex-direction: column;
    align-items: flex-start;
    padding: 26px 22px;
    gap: 20px;
  }
  .cta-btn {
    width: 100%;
  }
  .foot-in {
    flex-direction: column;
    gap: 28px;
  }
  .foot-links {
    gap: 32px;
  }
  .foot-bot {
    flex-direction: column;
    align-items: flex-start;
    gap: 4px;
  }
}
</style>
