<template>
  <div class="page">
    <div class="page-head">
      <div>
        <div class="eyebrow">MODULE · SCORES</div>
        <h1>成绩管理</h1>
        <p>按考核序次记录成绩。支持姓名模糊搜索、班级筛选、分数区间与服务端分页排序；同一学员同一序次仅保留一条记录。</p>
      </div>
      <div class="head-actions">
        <button class="btn" @click="load"><Icon name="refresh" :size="15" :class="{ spin: loading }" /> 刷新</button>
        <button class="btn btn-primary" @click="openCreate"><Icon name="plus" :size="16" /> 录入成绩</button>
      </div>
    </div>

    <div class="kpi-strip">
      <div class="ks panel">
        <span class="ks-l">全站成绩记录</span>
        <b class="num">{{ overview.score_count }}</b>
        <i>条</i>
      </div>
      <div class="ks panel">
        <span class="ks-l">平均分</span>
        <b class="num" style="color: var(--cyan)">{{ one(overview.avg_score) }}</b>
        <i>分</i>
      </div>
      <div class="ks panel">
        <span class="ks-l">及格率</span>
        <b class="num" style="color: var(--mint)">{{ overview.pass_rate }}%</b>
        <i>≥ 60</i>
      </div>
      <div class="ks panel">
        <span class="ks-l">优秀率</span>
        <b class="num" style="color: var(--violet)">{{ overview.good_rate }}%</b>
        <i>≥ 80</i>
      </div>
    </div>

    <div class="filter-bar">
      <div class="field wide">
        <label>学生姓名 <span style="color: var(--dim)">（模糊匹配）</span></label>
        <input v-model="filters.stu_name" class="input" placeholder="输入「陈」可搜到「陈明」" @keyup.enter="search" />
      </div>
      <div class="field">
        <label>所属班级</label>
        <select v-model="filters.class_id" class="select" @change="search">
          <option value="">全部班级</option>
          <option v-for="c in refStore.classes" :key="c.id" :value="c.id">{{ c.class_name }}</option>
        </select>
      </div>
      <div class="field" style="max-width: 110px">
        <label>考核序次</label>
        <input v-model="filters.exam_seq" class="input" type="number" min="1" max="99" placeholder="全部" @keyup.enter="search" />
      </div>
      <div class="field" style="max-width: 100px">
        <label>分数下限</label>
        <input v-model="filters.min_score" class="input" type="number" min="0" max="100" step="0.5" placeholder="0" @keyup.enter="search" />
      </div>
      <div class="field" style="max-width: 100px">
        <label>分数上限</label>
        <input v-model="filters.max_score" class="input" type="number" min="0" max="100" step="0.5" placeholder="100" @keyup.enter="search" />
      </div>
      <div class="filter-actions">
        <button class="btn btn-ghost" @click="reset">重置</button>
        <button class="btn btn-primary" @click="search"><Icon name="search" :size="15" /> 查询</button>
      </div>
    </div>

    <section class="panel">
      <div class="panel-h">
        <div class="panel-title">成绩明细</div>
        <span class="chip chip-plain">共 {{ total }} 条</span>
      </div>
      <div class="panel-body">
        <DataTable
          :columns="cols"
          :rows="rows"
          :loading="loading"
          row-key="id"
          :sort-by="sortBy"
          :sort-order="sortOrder"
          @sort="onSort"
        >
          <template #cell-stu_name="{ row }">
            <div class="who">
              <span class="av">{{ initials(row.stu_name) }}</span>
              <div>
                <b>{{ row.stu_name }}</b>
                <i>#{{ row.stu_id }} · {{ row.class_name }}</i>
              </div>
            </div>
          </template>
          <template #cell-exam_seq="{ row }"><span class="chip chip-blue">第 {{ row.exam_seq }} 次</span></template>
          <template #cell-score="{ row }">
            <div class="score-cell">
              <b class="num" :style="{ color: scoreColor(row.score) }">{{ one(row.score) }}</b>
              <div class="s-bar"><span :style="{ width: row.score + '%', background: scoreColor(row.score) }"></span></div>
            </div>
          </template>
          <template #cell-stage="{ row }">
            <span class="chip" :class="stageOf(row.score).cls">{{ stageOf(row.score).label }}</span>
          </template>
          <template #cell-action="{ row }">
            <div class="row-actions">
              <button class="btn btn-sm btn-icon" title="改分" @click="openEdit(row)"><Icon name="edit" :size="14" /></button>
              <button class="btn btn-sm btn-icon btn-danger" title="删除" @click="remove(row)"><Icon name="trash" :size="14" /></button>
            </div>
          </template>
        </DataTable>
        <Pager v-model:page="page" v-model:page-size="pageSize" :total="total" @change="load" />
      </div>
    </section>

    <Modal
      :open="modal"
      :title="editing ? '修改成绩' : '录入成绩'"
      :subtitle="editing ? `${editing.stu_name} · 第 ${editing.exam_seq} 次考核` : '学员必须已建档，同一序次不可重复录入'"
      @close="modal = false"
    >
      <div class="form-grid">
        <div class="field full" v-if="!editing">
          <label>学员 <span class="req">*</span></label>
          <select v-model="form.stu_id" class="select">
            <option :value="null" disabled>选择学员</option>
            <option v-for="s in refStore.students" :key="s.stu_id" :value="s.stu_id">
              #{{ s.stu_id }} · {{ s.stu_name }}（{{ s.class_name || refStore.className(s.class_id) }}）
            </option>
          </select>
        </div>
        <div class="field" v-if="!editing">
          <label>考核序次 <span class="req">*</span></label>
          <input v-model.number="form.exam_seq" class="input" type="number" min="1" max="99" placeholder="1 - 99" />
        </div>
        <div class="field" :class="{ full: Boolean(editing) }">
          <label>考核成绩 <span class="req">*</span></label>
          <input v-model.number="form.score" class="input" type="number" min="0" max="100" step="0.1" placeholder="0 - 100" />
        </div>
      </div>
      <div v-if="formError" class="form-err"><Icon name="alert" :size="14" /> {{ formError }}</div>
      <template #footer>
        <button class="btn" @click="modal = false">取消</button>
        <button class="btn btn-primary" :disabled="saving" @click="save">{{ saving ? '保存中…' : '保存' }}</button>
      </template>
    </Modal>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import DataTable from '@/components/DataTable.vue'
import Pager from '@/components/Pager.vue'
import Modal from '@/components/Modal.vue'
import Icon from '@/components/Icon.vue'
import { scoreApi, statsApi } from '@/api'
import { useReferenceStore } from '@/stores/reference'
import { initials, one, stageOf } from '@/utils/format'
import { toast } from '@/utils/toast'
import { confirmDialog } from '@/utils/confirm'

const refStore = useReferenceStore()

const rows = ref([])
const total = ref(0)
const loading = ref(true)
const page = ref(1)
const pageSize = ref(10)
const sortBy = ref('id')
const sortOrder = ref('desc')
const overview = ref({ score_count: 0, avg_score: 0, pass_rate: 0, good_rate: 0 })

const filters = reactive({ stu_name: '', class_id: '', exam_seq: '', min_score: '', max_score: '' })

const cols = [
  { key: 'stu_name', label: '学员 / 班级', width: '210px', sortable: true },
  { key: 'exam_seq', label: '考核序次', width: '115px', sortable: true },
  { key: 'score', label: '分数', width: '210px', sortable: true },
  { key: 'stage', label: '等级', width: '96px' },
  { key: 'action', label: '操作', width: '100px' },
]

function scoreColor(s) {
  const n = Number(s)
  if (n >= 90) return '#0f9d6e'
  if (n >= 80) return '#0d8fd4'
  if (n >= 60) return '#2e74e6'
  return '#d93a55'
}

async function load() {
  loading.value = true
  try {
    const [listRes, ovRes] = await Promise.all([
      scoreApi.list({
        ...filters,
        page: page.value,
        size: pageSize.value,
        order_by: sortBy.value,
        order: sortOrder.value,
      }),
      statsApi.overview({ silent: true }),
    ])
    rows.value = listRes.data?.items || []
    total.value = listRes.data?.total || 0
    if (ovRes.data) overview.value = ovRes.data
  } finally {
    loading.value = false
  }
}

function search() {
  page.value = 1
  load()
}

function reset() {
  Object.assign(filters, { stu_name: '', class_id: '', exam_seq: '', min_score: '', max_score: '' })
  search()
}

function onSort({ orderBy, order }) {
  sortBy.value = orderBy
  sortOrder.value = order
  page.value = 1
  load()
}

/* ---------------- 表单 ---------------- */
const modal = ref(false)
const saving = ref(false)
const editing = ref(null)
const formError = ref('')
const form = reactive({ stu_id: null, exam_seq: 1, score: null })

async function openCreate() {
  await refStore.loadStudents()
  editing.value = null
  Object.assign(form, { stu_id: null, exam_seq: 1, score: null })
  formError.value = ''
  modal.value = true
}

function openEdit(row) {
  editing.value = row
  Object.assign(form, { stu_id: row.stu_id, exam_seq: row.exam_seq, score: row.score })
  formError.value = ''
  modal.value = true
}

async function save() {
  if (!editing.value && !form.stu_id) {
    formError.value = '请选择学员'
    return
  }
  if (!editing.value && (!form.exam_seq || form.exam_seq < 1 || form.exam_seq > 99)) {
    formError.value = '考核序次需在 1 - 99 之间'
    return
  }
  if (form.score === null || form.score === '' || form.score < 0 || form.score > 100) {
    formError.value = '成绩需在 0 - 100 之间'
    return
  }

  saving.value = true
  formError.value = ''
  try {
    if (editing.value) {
      await scoreApi.update(editing.value.id, Number(form.score))
      toast.ok('成绩已更新')
    } else {
      await scoreApi.create({
        stu_id: Number(form.stu_id),
        exam_seq: Number(form.exam_seq),
        score: Number(form.score),
      })
      toast.ok('成绩录入成功')
    }
    modal.value = false
    await load()
  } catch (e) {
    formError.value = e.readableMessage || '保存失败'
  } finally {
    saving.value = false
  }
}

async function remove(row) {
  const ok = await confirmDialog({
    title: '删除成绩记录',
    message: `确定删除「${row.stu_name}」第 ${row.exam_seq} 次考核成绩（${one(row.score)} 分）吗？此操作为物理删除，不可撤销。`,
    okText: '删除',
  })
  if (!ok) return
  try {
    await scoreApi.remove(row.id)
    toast.ok('成绩已删除')
    await load()
  } catch {
    /* 已由拦截器提示 */
  }
}

onMounted(async () => {
  await Promise.allSettled([refStore.loadClasses(), load()])
})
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
  max-width: 720px;
}
.head-actions {
  display: flex;
  gap: 10px;
}
.kpi-strip {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
  margin-bottom: 18px;
}
.ks {
  padding: 15px 18px;
  display: flex;
  align-items: baseline;
  gap: 8px;
  flex-wrap: wrap;
}
.ks-l {
  width: 100%;
  font-size: 12px;
  color: var(--muted);
}
.ks b {
  font-size: 24px;
  font-weight: 600;
}
.ks i {
  font-style: normal;
  font-size: 11.5px;
  color: var(--dim);
}
.who {
  display: flex;
  align-items: center;
  gap: 10px;
}
.who .av {
  width: 32px;
  height: 32px;
  border-radius: 9px;
  display: grid;
  place-items: center;
  background: linear-gradient(150deg, #2e74e6, #6aa9f2);
  color: #fff;
  font-size: 12.5px;
  flex-shrink: 0;
}
.who b {
  display: block;
  font-size: 13px;
  font-weight: 500;
}
.who i {
  font-style: normal;
  font-size: 10.5px;
  color: var(--dim);
}
.score-cell {
  display: flex;
  align-items: center;
  gap: 10px;
}
.score-cell b {
  width: 44px;
  font-size: 14px;
}
.s-bar {
  flex: 1;
  height: 6px;
  border-radius: 99px;
  background: var(--bg-soft);
  overflow: hidden;
}
.s-bar span {
  display: block;
  height: 100%;
  border-radius: 99px;
  transition: width 0.35s var(--ease);
}
.form-err {
  display: flex;
  align-items: center;
  gap: 7px;
  margin-top: 14px;
  padding: 9px 12px;
  border-radius: 10px;
  background: rgba(255, 107, 138, 0.1);
  border: 1px solid rgba(255, 107, 138, 0.3);
  color: #b02139;
  font-size: 12.5px;
}
@media (max-width: 820px) {
  .kpi-strip {
    grid-template-columns: repeat(2, 1fr);
  }
}
</style>
