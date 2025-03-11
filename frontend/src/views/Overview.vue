<template>
  <div class="page">
    <div class="page-head">
      <div>
        <div class="eyebrow">OVERVIEW · LIVE</div>
        <h1>总览</h1>
        <p>学生、班级、成绩、就业四张底表后端实时聚合 —— 先看结构，再看趋势。</p>
      </div>
      <div class="head-actions">
        <span class="sync">
          <span class="pulse-dot"></span>
          {{ lastSync || '同步中' }}
        </span>
        <button class="btn" :disabled="loading" @click="load">
          <Icon name="refresh" :size="15" :class="{ spin: loading }" /> 刷新数据
        </button>
      </div>
    </div>

    <div class="kpi-row">
      <KpiCard
        label="在读学员"
        icon="users"
        tone="blue"
        :value="overview.student_count"
        hint="覆盖全部未删除档案"
        :badge="`男 ${overview.man_count} · 女 ${overview.women_count}`"
        badge-class="chip-cyan"
      />
      <KpiCard
        label="开班班级"
        icon="layers"
        tone="violet"
        :value="overview.class_count"
        :hint="`平均 ${avgClassSize} 人 / 班 · ${overview.teacher_count} 位教师`"
      />
      <KpiCard
        label="就业达成率"
        icon="briefcase"
        tone="mint"
        :value="overview.employment_rate"
        suffix="%"
        :digits="1"
        :hint="`${overview.employed_count} 人已拿 Offer`"
        badge="目标 99%"
        badge-class="chip-mint"
      />
      <KpiCard
        label="平均就业薪资"
        icon="bolt"
        tone="warn"
        :value="avgSalaryK"
        suffix="K"
        :digits="1"
        :hint="`最高 ${maxSalaryK}K · 最低 ${minSalaryK}K`"
      />
    </div>

    <div class="grid-a">
      <section class="panel">
        <div class="panel-h">
          <div>
            <div class="panel-title">班级规模与性别结构</div>
            <div class="panel-sub">/statistics/classes/headcount · 男生 / 女生 堆叠</div>
          </div>
          <span class="chip chip-plain">共 {{ classStatList.length }} 个班</span>
        </div>
        <div class="panel-body">
          <EChart v-if="classChart" :option="classChart" :height="286" />
          <div v-else class="empty"><div class="empty-art"><Icon name="layers" :size="24" /></div>暂无班级统计数据</div>
        </div>
      </section>

      <section class="panel">
        <div class="panel-h">
          <div class="panel-title">就业漏斗</div>
          <span class="panel-sub">已就业 / 待就业</span>
        </div>
        <div class="panel-body">
          <EChart v-if="funnelChart" :option="funnelChart" :height="210" />
          <div class="funnel-legend">
            <div><span class="dot" style="color: #16B884"></span> 已就业 <b class="num">{{ overview.employed_count }}</b></div>
            <div><span class="dot" style="color: #D98A1E"></span> 待就业 <b class="num">{{ overview.unemployed_count }}</b></div>
          </div>
          <div class="milestone">
            <Icon name="target" :size="15" />
            <span>目标就业率 99%，当前 <b class="num">{{ overview.employment_rate }}%</b></span>
          </div>
        </div>
      </section>
    </div>

    <div class="grid-b">
      <section class="panel">
        <div class="panel-h">
          <div>
            <div class="panel-title">各场次平均分走势</div>
            <div class="panel-sub">/statistics/scores/class-avg · 按考核序次聚合</div>
          </div>
          <div class="segmented">
            <button :class="{ on: trendMode === 'line' }" @click="trendMode = 'line'">趋势</button>
            <button :class="{ on: trendMode === 'bar' }" @click="trendMode = 'bar'">对比</button>
          </div>
        </div>
        <div class="panel-body">
          <EChart v-if="scoreChart" :option="scoreChart" :height="250" />
          <div v-else class="empty"><div class="empty-art"><Icon name="chart" :size="24" /></div>暂无成绩数据，先到「成绩管理」录入</div>
        </div>
      </section>

      <section class="panel">
        <div class="panel-h">
          <div class="panel-title">薪资 TOP 5</div>
          <RouterLink to="/statistics" class="btn btn-sm btn-ghost">全部报表 →</RouterLink>
        </div>
        <div class="panel-body">
          <div v-if="topSalary.length" class="top-list">
            <div v-for="(item, idx) in topSalary" :key="item.stu_id" class="top-row">
              <span class="rank num" :class="idx < 3 ? 'r' + (idx + 1) : ''">{{ idx + 1 }}</span>
              <div class="top-info">
                <b>{{ item.stu_name }}</b>
                <i>{{ item.class_name }} · {{ item.company_name || '未填公司' }}</i>
              </div>
              <b class="num money">{{ fmtMoney(item.salary) }}</b>
            </div>
          </div>
          <div v-else class="empty"><div class="empty-art"><Icon name="briefcase" :size="24" /></div>暂无已就业薪资数据</div>
        </div>
      </section>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import KpiCard from '@/components/KpiCard.vue'
import EChart from '@/components/EChart.vue'
import Icon from '@/components/Icon.vue'
import { statsApi } from '@/api'
import { fmtMoney } from '@/utils/format'
import { area, catAxis, splitLabel, tooltip, valAxis } from '@/utils/chart'

const loading = ref(true)
const lastSync = ref('')
const trendMode = ref('line')

const overview = ref({
  student_count: 0,
  man_count: 0,
  women_count: 0,
  class_count: 0,
  teacher_count: 0,
  employed_count: 0,
  unemployed_count: 0,
  employment_rate: 0,
  avg_salary: 0,
  max_salary: 0,
  min_salary: 0,
})
const classStatList = ref([])
const scoreAvgList = ref([])
const topSalary = ref([])

const avgClassSize = computed(() =>
  overview.value.class_count ? (overview.value.student_count / overview.value.class_count).toFixed(1) : '0'
)
const avgSalaryK = computed(() => Number(((overview.value.avg_salary || 0) / 1000).toFixed(1)))
const maxSalaryK = computed(() => ((overview.value.max_salary || 0) / 1000).toFixed(1))
const minSalaryK = computed(() => ((overview.value.min_salary || 0) / 1000).toFixed(1))

const classChart = computed(() => {
  if (!classStatList.value.length) return null
  return {
    tooltip: { ...tooltip, trigger: 'axis', axisPointer: { type: 'shadow' } },
    legend: { right: 0, top: 0, icon: 'circle', itemWidth: 8, itemHeight: 8, textStyle: { color: '#6b7d95', fontSize: 11.5 } },
    grid: { left: 6, right: 8, top: 32, bottom: 6, containLabel: true },
    xAxis: { ...catAxis, data: classStatList.value.map((c) => splitLabel(c.class_name)), axisLabel: { ...catAxis.axisLabel, interval: 0 } },
    yAxis: valAxis,
    series: [
      { name: '男生', type: 'bar', stack: 's', barWidth: 18, itemStyle: { color: '#2E74E6' }, data: classStatList.value.map((c) => c.man_num) },
      { name: '女生', type: 'bar', stack: 's', itemStyle: { color: '#31B8E6', borderRadius: [4, 4, 0, 0] }, data: classStatList.value.map((c) => c.women_num) },
    ],
  }
})

const funnelChart = computed(() => {
  const emp = overview.value.employed_count
  const unemp = overview.value.unemployed_count
  return {
    tooltip: { ...tooltip, trigger: 'item' },
    series: [
      {
        type: 'pie',
        radius: ['62%', '84%'],
        avoidLabelOverlap: false,
        label: {
          show: true,
          position: 'center',
          formatter: () => `{v|${overview.value.employment_rate}%}\n{l|就业达成率}`,
          rich: {
            v: { fontSize: 22, fontWeight: 700, color: '#10203a', lineHeight: 28 },
            l: { fontSize: 11, color: '#6b7d95' },
          },
        },
        data: [
          { value: emp, name: '已就业', itemStyle: { color: '#16B884' } },
          { value: unemp || (emp ? 0 : 1), name: '待就业', itemStyle: { color: '#F0A13C' } },
        ],
      },
    ],
  }
})

const scoreChart = computed(() => {
  if (!scoreAvgList.value.length) return null
  const bySeq = new Map()
  for (const row of scoreAvgList.value) {
    const arr = bySeq.get(row.exam_seq) || []
    arr.push(row.avg_score)
    bySeq.set(row.exam_seq, arr)
  }
  const seqs = [...bySeq.keys()].sort((a, b) => a - b)
  const values = seqs.map((s) => {
    const arr = bySeq.get(s)
    return Number((arr.reduce((a, b) => a + b, 0) / arr.length).toFixed(1))
  })
  return {
    tooltip: { ...tooltip, trigger: 'axis' },
    grid: { left: 10, right: 12, top: 20, bottom: 6, containLabel: true },
    xAxis: { ...catAxis, data: seqs.map((s) => `第 ${s} 次`) },
    yAxis: { ...valAxis, min: 0, max: 100 },
    series: [
      {
        name: '综合平均分',
        type: trendMode.value,
        smooth: true,
        barWidth: 22,
        itemStyle: { color: '#2E74E6', borderRadius: [5, 5, 0, 0] },
        areaStyle: trendMode.value === 'line' ? { color: area('#2E74E6', 0.28) } : undefined,
        data: values,
      },
    ],
  }
})

async function load() {
  loading.value = true
  try {
    const [ov, cls, avg, top] = await Promise.allSettled([
      statsApi.overview(),
      statsApi.classHeadcount({ page: 1, size: 50 }),
      statsApi.classAvg({ page: 1, size: 100, order_by: 'exam_seq', order: 'asc' }),
      statsApi.topSalary({ limit: 5 }),
    ])
    if (ov.status === 'fulfilled' && ov.value?.data) overview.value = ov.value.data
    if (cls.status === 'fulfilled') classStatList.value = cls.value?.data?.items || []
    if (avg.status === 'fulfilled') scoreAvgList.value = avg.value?.data?.items || []
    if (top.status === 'fulfilled') topSalary.value = top.value?.data?.items || []
    const now = new Date()
    lastSync.value = `更新于 ${String(now.getHours()).padStart(2, '0')}:${String(now.getMinutes()).padStart(2, '0')}:${String(now.getSeconds()).padStart(2, '0')}`
  } finally {
    loading.value = false
  }
}

onMounted(load)
</script>

<style scoped>
.page-head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 24px;
  margin-bottom: 20px;
}
.page-head h1 {
  font-size: 27px;
  letter-spacing: -0.02em;
  margin: 8px 0 6px;
}
.page-head p {
  font-size: 12.5px;
  color: var(--muted);
}
.head-actions {
  display: flex;
  align-items: center;
  gap: 12px;
}
.sync {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  font-size: 12px;
  color: var(--muted);
}
.kpi-row {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 14px;
  margin-bottom: 18px;
}
.grid-a {
  display: grid;
  grid-template-columns: 1.7fr 1fr;
  gap: 14px;
  margin-bottom: 14px;
}
.grid-b {
  display: grid;
  grid-template-columns: 1.4fr 1fr;
  gap: 14px;
}
.funnel-legend {
  display: flex;
  justify-content: center;
  gap: 24px;
  margin-top: 8px;
  font-size: 12.5px;
  color: var(--text-2);
}
.funnel-legend .dot {
  display: inline-block;
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: currentColor;
  margin-right: 4px;
}
.milestone {
  margin-top: 12px;
  padding: 9px 12px;
  border-radius: 10px;
  background: var(--panel-2);
  border: 1px solid var(--line);
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12px;
  color: var(--text-2);
}
.top-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.top-row {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px 12px;
  border-radius: 12px;
  background: var(--panel-2);
  border: 1px solid var(--line);
}
.rank {
  width: 26px;
  height: 26px;
  border-radius: 8px;
  display: grid;
  place-items: center;
  background: var(--bg-soft);
  font-size: 12px;
  font-weight: 600;
  color: var(--muted);
}
.rank.r1 {
  background: linear-gradient(135deg, #f59e0b, #fbbf24);
  color: #fff;
}
.rank.r2 {
  background: linear-gradient(135deg, #64748b, #94a3b8);
  color: #fff;
}
.rank.r3 {
  background: linear-gradient(135deg, #d97706, #f59e0b);
  color: #fff;
}
.top-info {
  flex: 1;
  min-width: 0;
}
.top-info b {
  display: block;
  font-size: 13.5px;
  font-weight: 500;
}
.top-info i {
  font-style: normal;
  font-size: 11.5px;
  color: var(--dim);
}
.money {
  font-size: 15px;
  color: var(--mint);
}
@media (max-width: 1100px) {
  .kpi-row {
    grid-template-columns: repeat(2, 1fr);
  }
  .grid-a,
  .grid-b {
    grid-template-columns: 1fr;
  }
}
</style>
