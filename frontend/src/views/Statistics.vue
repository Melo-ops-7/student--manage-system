<template>
  <div class="page">
    <div class="page-head">
      <div>
        <div class="eyebrow">MODULE · ANALYTICS</div>
        <h1>统计分析</h1>
        <p>8 张后端决策报表统一入口，支持服务端分页、图表明细双视图与实时刷新。</p>
      </div>
      <div class="head-actions">
        <span class="chip chip-plain">共 8 张报表</span>
        <button class="btn" @click="loadActive"><Icon name="refresh" :size="15" :class="{ spin: loading }" /> 刷新</button>
      </div>
    </div>

    <div class="stats-layout">
      <aside class="report-nav panel">
        <div class="rn-head mono-label">REPORTS</div>
        <button
          v-for="(r, i) in reports"
          :key="r.key"
          class="rn"
          :class="{ on: active === r.key }"
          @click="selectReport(r.key)"
        >
          <span class="rn-ic"><Icon :name="r.icon" :size="15" /></span>
          <span class="rn-t">{{ r.title }}</span>
          <span class="rn-i num">0{{ i + 1 }}</span>
        </button>
      </aside>

      <section class="report-body">
        <div class="panel rb-panel">
          <div class="rb-head">
            <div>
              <h2>{{ current.title }}</h2>
              <p>{{ current.desc }}</p>
            </div>
            <div class="row" style="gap: 8px">
              <span class="chip chip-plain">共 {{ total }} 条</span>
              <div v-if="current.chartable" class="segmented">
                <button :class="{ on: view === 'chart' }" @click="view = 'chart'">图表</button>
                <button :class="{ on: view === 'table' }" @click="view = 'table'">明细</button>
              </div>
            </div>
          </div>

          <div class="rb-content">
            <div v-if="loading" class="empty">
              <div class="sk" style="width: 100%; height: 220px; border-radius: 14px"></div>
            </div>

            <template v-else>
              <!-- 1. 30岁及以上学员 -->
              <template v-if="active === 'over30'">
                <DataTable :columns="over30Cols" :rows="items" row-key="stu_id" empty-title="暂无 30 岁及以上学员">
                  <template #cell-stu_age="{ row }"><b class="num">{{ row.stu_age }}</b> 岁</template>
                  <template #cell-stu_gender="{ row }">
                    <span class="chip" :class="row.stu_gender === '男' ? 'chip-blue' : 'chip-violet'">{{ row.stu_gender }}</span>
                  </template>
                  <template #cell-start_time="{ row }">{{ fmtDate(row.start_time) }} → {{ fmtDate(row.end_time) }}</template>
                </DataTable>
                <Pager v-model:page="page" v-model:page-size="pageSize" :total="total" @change="loadActive" />
              </template>

              <!-- 2. 班级人数与性别 -->
              <template v-if="active === 'classHeadcount'">
                <EChart v-if="view === 'chart' && classChart" :option="classChart" :height="340" />
                <DataTable v-else :columns="classCols" :rows="items" row-key="class_id" empty-title="暂无班级数据">
                  <template #cell-total="{ row }"><b class="num">{{ row.total }}</b></template>
                  <template #cell-gender="{ row }">
                    <span class="chip chip-blue">男 {{ row.man_num }}</span>
                    <span class="chip chip-violet" style="margin-left: 6px">女 {{ row.women_num }}</span>
                  </template>
                </DataTable>
                <Pager v-if="view === 'table'" v-model:page="page" v-model:page-size="pageSize" :total="total" @change="loadActive" />
              </template>

              <!-- 3. 全科 80+ -->
              <template v-if="active === 'above80'">
                <DataTable :columns="above80Cols" :rows="items" row-key="stu_id" empty-title="暂无每场均 ≥ 80 分的学员">
                  <template #cell-scores="{ row }">
                    <div class="score-tags">
                      <span v-for="s in row.scores" :key="s.exam_seq" class="chip chip-mint">第{{ s.exam_seq }}次 · {{ one(s.score) }}</span>
                    </div>
                  </template>
                </DataTable>
                <Pager v-model:page="page" v-model:page-size="pageSize" :total="total" @change="loadActive" />
              </template>

              <!-- 4. 两次及以上不及格 -->
              <template v-if="active === 'repeatedFails'">
                <DataTable :columns="failCols" :rows="items" row-key="score_id" empty-title="暂无两次及以上不及格学员">
                  <template #cell-exam_seq="{ row }"><span class="chip chip-warn">第 {{ row.exam_seq }} 次</span></template>
                  <template #cell-score="{ row }"><b class="num" style="color: var(--danger)">{{ one(row.score) }}</b></template>
                </DataTable>
                <Pager v-model:page="page" v-model:page-size="pageSize" :total="total" @change="loadActive" />
              </template>

              <!-- 5. 各场次各班级平均分 -->
              <template v-if="active === 'classAvg'">
                <EChart v-if="view === 'chart' && avgChart" :option="avgChart" :height="360" />
                <DataTable
                  v-else
                  :columns="avgCols"
                  :rows="items"
                  :row-key="(r) => `${r.exam_seq}-${r.class_id}`"
                  empty-title="暂无考试平均分数据"
                >
                  <template #cell-exam_seq="{ row }"><span class="chip chip-blue">第 {{ row.exam_seq }} 次</span></template>
                  <template #cell-avg_score="{ row }"><b class="num">{{ one(row.avg_score) }}</b></template>
                </DataTable>
                <Pager v-if="view === 'table'" v-model:page="page" v-model:page-size="pageSize" :total="total" @change="loadActive" />
              </template>

              <!-- 6. 薪资 TOP 5 -->
              <template v-if="active === 'topSalary'">
                <EChart v-if="view === 'chart' && salaryChart" :option="salaryChart" :height="320" />
                <DataTable v-else :columns="salaryCols" :rows="items" row-key="stu_id" empty-title="暂无就业薪资数据">
                  <template #cell-salary="{ row }"><b class="num" style="color: var(--mint)">{{ fmtMoney(row.salary) }}</b></template>
                  <template #cell-employment_start_time="{ row }">{{ fmtDate(row.employment_start_time) }}</template>
                  <template #cell-offer_time="{ row }">{{ fmtDate(row.offer_time) }}</template>
                </DataTable>
              </template>

              <!-- 7. 个人就业时长 -->
              <template v-if="active === 'duration'">
                <EChart v-if="view === 'chart' && durationChart" :option="durationChart" :height="340" />
                <DataTable v-else :columns="durationCols" :rows="items" row-key="stu_id" empty-title="暂无就业时长数据">
                  <template #cell-employment_start_time="{ row }">{{ fmtDate(row.employment_start_time) }}</template>
                  <template #cell-offer_time="{ row }">{{ fmtDate(row.offer_time) }}</template>
                  <template #cell-duration_time="{ row }"><b class="num">{{ row.duration_time }} 天</b></template>
                </DataTable>
                <Pager v-if="view === 'table'" v-model:page="page" v-model:page-size="pageSize" :total="total" @change="loadActive" />
              </template>

              <!-- 8. 班级平均就业时长 -->
              <template v-if="active === 'classDurationAvg'">
                <EChart v-if="view === 'chart' && classDurationChart" :option="classDurationChart" :height="340" />
                <DataTable v-else :columns="classDurationCols" :rows="items" row-key="class_id" empty-title="暂无班级平均就业时长数据">
                  <template #cell-duration_time_avg="{ row }"><b class="num">{{ one(row.duration_time_avg) }} 天</b></template>
                </DataTable>
                <Pager v-if="view === 'table'" v-model:page="page" v-model:page-size="pageSize" :total="total" @change="loadActive" />
              </template>
            </template>
          </div>
        </div>
      </section>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import DataTable from '@/components/DataTable.vue'
import Pager from '@/components/Pager.vue'
import EChart from '@/components/EChart.vue'
import Icon from '@/components/Icon.vue'
import { statsApi } from '@/api'
import { fmtDate, fmtMoney, one } from '@/utils/format'
import { catAxis, splitLabel, tooltip, valAxis } from '@/utils/chart'

const reports = [
  { key: 'over30', title: '30 岁及以上学员', desc: '筛选在读年龄 ≥ 30 岁的学员档案', icon: 'users', chartable: false },
  { key: 'classHeadcount', title: '班级人数与性别', desc: '统计各在读班级总人数及男女比例', icon: 'layers', chartable: true },
  { key: 'above80', title: '全科 80 分以上', desc: '历次考核每场成绩均 ≥ 80 分的优秀学员', icon: 'spark', chartable: false },
  { key: 'repeatedFails', title: '多次不及格预警', desc: '累计两次及以上成绩 < 60 分的不及格明细', icon: 'alert', chartable: false },
  { key: 'classAvg', title: '场次班级平均分', desc: '统计每次考核每个班级的平均分排名', icon: 'chart', chartable: true },
  { key: 'topSalary', title: '就业薪资 TOP 5', desc: '就业薪资最高的前 5 名学员与入职企业', icon: 'bolt', chartable: true },
  { key: 'duration', title: '个人就业时长', desc: 'offer 下发时间减去就业开放时间（天）', icon: 'calendar', chartable: true },
  { key: 'classDurationAvg', title: '班级平均就业时长', desc: '按班级统计已就业学员的平均求职天数', icon: 'briefcase', chartable: true },
]

const active = ref('classHeadcount')
const view = ref('chart')
const loading = ref(true)
const items = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(10)

const current = computed(() => reports.find((r) => r.key === active.value) || reports[0])

const over30Cols = [
  { key: 'stu_id', label: '学号', width: '80px' },
  { key: 'stu_name', label: '姓名', width: '110px', strong: true },
  { key: 'class_name', label: '班级', width: '150px' },
  { key: 'stu_gender', label: '性别', width: '74px' },
  { key: 'stu_age', label: '年龄', width: '80px' },
  { key: 'degree', label: '学历', width: '84px' },
  { key: 'start_time', label: '在读周期', width: '200px' },
]
const classCols = [
  { key: 'class_id', label: '班级编号', width: '100px' },
  { key: 'class_name', label: '班级名称', width: '200px', strong: true },
  { key: 'total', label: '总人数', width: '100px' },
  { key: 'gender', label: '性别分布', width: '200px' },
]
const above80Cols = [
  { key: 'stu_id', label: '学号', width: '80px' },
  { key: 'stu_name', label: '姓名', width: '110px', strong: true },
  { key: 'class_name', label: '班级', width: '150px' },
  { key: 'scores', label: '历次成绩' },
]
const failCols = [
  { key: 'stu_name', label: '学员姓名', width: '120px', strong: true },
  { key: 'class_name', label: '班级', width: '160px' },
  { key: 'exam_seq', label: '考核序次', width: '110px' },
  { key: 'score', label: '不及格分数', width: '110px' },
]
const avgCols = [
  { key: 'exam_seq', label: '考核序次', width: '110px' },
  { key: 'class_name', label: '班级', width: '180px', strong: true },
  { key: 'avg_score', label: '班级平均分', width: '120px' },
]
const salaryCols = [
  { key: 'stu_name', label: '学员姓名', width: '120px', strong: true },
  { key: 'class_name', label: '班级', width: '150px' },
  { key: 'company_name', label: '入职公司', width: '170px' },
  { key: 'salary', label: '月薪', width: '100px' },
  { key: 'employment_start_time', label: '就业开放', width: '115px' },
  { key: 'offer_time', label: 'Offer 时间', width: '115px' },
]
const durationCols = [
  { key: 'stu_name', label: '学员姓名', width: '120px', strong: true },
  { key: 'class_name', label: '班级', width: '150px' },
  { key: 'employment_start_time', label: '就业开放', width: '120px' },
  { key: 'offer_time', label: 'Offer 时间', width: '120px' },
  { key: 'duration_time', label: '就业时长', width: '100px' },
]
const classDurationCols = [
  { key: 'class_id', label: '班级编号', width: '100px' },
  { key: 'class_name', label: '班级名称', width: '190px', strong: true },
  { key: 'employed_count', label: '已就业人数', width: '110px' },
  { key: 'duration_time_avg', label: '平均就业时长', width: '130px' },
]

const classChart = computed(() => {
  if (!items.value.length || active.value !== 'classHeadcount') return null
  return {
    tooltip: { ...tooltip, trigger: 'axis', axisPointer: { type: 'shadow' } },
    legend: { right: 0, top: 0, icon: 'circle', textStyle: { color: '#6b7d95' } },
    grid: { left: 10, right: 10, top: 34, bottom: 10, containLabel: true },
    xAxis: { ...catAxis, data: items.value.map((r) => splitLabel(r.class_name)) },
    yAxis: valAxis,
    series: [
      { name: '男生', type: 'bar', stack: 's', barWidth: 22, itemStyle: { color: '#2E74E6' }, data: items.value.map((r) => r.man_num) },
      { name: '女生', type: 'bar', stack: 's', itemStyle: { color: '#31B8E6', borderRadius: [5, 5, 0, 0] }, data: items.value.map((r) => r.women_num) },
    ],
  }
})

const avgChart = computed(() => {
  if (!items.value.length || active.value !== 'classAvg') return null
  return {
    tooltip: { ...tooltip, trigger: 'axis' },
    grid: { left: 10, right: 16, top: 18, bottom: 10, containLabel: true },
    xAxis: { ...catAxis, data: items.value.map((r) => `${r.class_name}\n第${r.exam_seq}次`) },
    yAxis: { ...valAxis, min: 0, max: 100 },
    series: [
      {
        name: '平均分',
        type: 'bar',
        barWidth: 24,
        itemStyle: { color: '#2E74E6', borderRadius: [6, 6, 0, 0] },
        data: items.value.map((r) => r.avg_score),
      },
    ],
  }
})

const salaryChart = computed(() => {
  if (!items.value.length || active.value !== 'topSalary') return null
  return {
    tooltip: { ...tooltip, trigger: 'axis' },
    grid: { left: 10, right: 20, top: 16, bottom: 10, containLabel: true },
    xAxis: valAxis,
    yAxis: { ...catAxis, inverse: true, data: items.value.map((r) => `${r.stu_name}（${r.company_name || '—'}）`) },
    series: [
      {
        name: '月薪（元）',
        type: 'bar',
        barWidth: 22,
        itemStyle: { color: '#16B884', borderRadius: [0, 6, 6, 0] },
        data: items.value.map((r) => r.salary),
      },
    ],
  }
})

const durationChart = computed(() => {
  if (!items.value.length || active.value !== 'duration') return null
  return {
    tooltip: { ...tooltip, trigger: 'axis' },
    grid: { left: 10, right: 14, top: 18, bottom: 10, containLabel: true },
    xAxis: { ...catAxis, data: items.value.map((r) => r.stu_name) },
    yAxis: { ...valAxis, name: '天' },
    series: [
      {
        name: '就业时长（天）',
        type: 'bar',
        barWidth: 22,
        itemStyle: { color: '#7466E8', borderRadius: [6, 6, 0, 0] },
        data: items.value.map((r) => r.duration_time),
      },
    ],
  }
})

const classDurationChart = computed(() => {
  if (!items.value.length || active.value !== 'classDurationAvg') return null
  return {
    tooltip: { ...tooltip, trigger: 'axis' },
    grid: { left: 10, right: 14, top: 18, bottom: 10, containLabel: true },
    xAxis: { ...catAxis, data: items.value.map((r) => splitLabel(r.class_name)) },
    yAxis: { ...valAxis, name: '天' },
    series: [
      {
        name: '平均就业时长（天）',
        type: 'bar',
        barWidth: 26,
        itemStyle: { color: '#0D8FD4', borderRadius: [6, 6, 0, 0] },
        data: items.value.map((r) => r.duration_time_avg),
      },
    ],
  }
})

async function loadActive() {
  loading.value = true
  try {
    const reqSize = current.value.chartable && view.value === 'chart' ? 50 : pageSize.value
    const reqPage = current.value.chartable && view.value === 'chart' ? 1 : page.value
    let res
    if (active.value === 'over30') res = await statsApi.over30({ page: reqPage, size: reqSize })
    else if (active.value === 'classHeadcount') res = await statsApi.classHeadcount({ page: reqPage, size: reqSize })
    else if (active.value === 'above80') res = await statsApi.above80({ page: reqPage, size: reqSize })
    else if (active.value === 'repeatedFails') res = await statsApi.repeatedFails({ page: reqPage, size: reqSize })
    else if (active.value === 'classAvg') res = await statsApi.classAvg({ page: reqPage, size: reqSize })
    else if (active.value === 'topSalary') res = await statsApi.topSalary({ limit: 5 })
    else if (active.value === 'duration') res = await statsApi.duration({ page: reqPage, size: reqSize })
    else res = await statsApi.classDurationAvg({ page: reqPage, size: reqSize })

    items.value = res.data?.items || []
    total.value = res.data?.total || 0
  } finally {
    loading.value = false
  }
}

function selectReport(key) {
  active.value = key
  page.value = 1
  const target = reports.find((r) => r.key === key)
  view.value = target?.chartable ? 'chart' : 'table'
  loadActive()
}

watch(view, () => {
  page.value = 1
  loadActive()
})

onMounted(loadActive)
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
  gap: 10px;
}
.stats-layout {
  display: grid;
  grid-template-columns: 248px minmax(0, 1fr);
  gap: 16px;
  align-items: start;
}
.report-nav {
  padding: 12px;
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.rn-head {
  padding: 6px 10px 8px;
  color: var(--dim);
}
.rn {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 11px;
  border-radius: 10px;
  border: 1px solid transparent;
  background: transparent;
  text-align: left;
  cursor: pointer;
  color: var(--text-2);
  transition: all 0.18s;
}
.rn:hover {
  background: var(--bg-soft);
}
.rn.on {
  background: var(--ice);
  border-color: rgba(46, 116, 230, 0.25);
  color: var(--brand-ink);
  font-weight: 500;
}
.rn-ic {
  color: var(--brand);
  display: grid;
  place-items: center;
}
.rn-t {
  flex: 1;
  font-size: 13px;
}
.rn-i {
  font-size: 11px;
  color: var(--dim);
}
.rb-panel {
  padding: 20px;
}
.rb-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 18px;
}
.rb-head h2 {
  font-size: 19px;
  font-weight: 600;
}
.rb-head p {
  font-size: 12.5px;
  color: var(--muted);
  margin-top: 3px;
}
.score-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}
@media (max-width: 960px) {
  .stats-layout {
    grid-template-columns: 1fr;
  }
}
</style>
