<template>
  <div class="page">
    <div class="page-head">
      <div>
        <div class="eyebrow">MODULE · EMPLOYMENT</div>
        <h1>就业管理</h1>
        <p>两段式记录：<b>就业开放时间</b> → <b>offer 下发</b>。未拿到 offer 时就业开放时间、公司与薪资保持为空；支持删除后重新录入。</p>
      </div>
      <div class="head-actions">
        <button class="btn" @click="load"><Icon name="refresh" :size="15" :class="{ spin: loading }" /> 刷新</button>
        <button class="btn btn-primary" @click="openCreate"><Icon name="plus" :size="16" /> 新增就业</button>
      </div>
    </div>

    <div class="kpi-strip">
      <div class="kpi-mini panel">
        <span>已拿 Offer</span>
        <b class="num" style="color: var(--mint)">{{ overview.employed_count }}</b>
      </div>
      <div class="kpi-mini panel">
        <span>待就业学员</span>
        <b class="num" style="color: var(--warn)">{{ overview.unemployed_count }}</b>
      </div>
      <div class="kpi-mini panel">
        <span>平均薪资</span>
        <b class="num" style="color: var(--cyan)">{{ avgSalaryK }}<i>K</i></b>
      </div>
      <div class="kpi-mini panel">
        <span>最快拿 Offer</span>
        <b class="num" style="color: var(--violet)">{{ overview.fastest_days ?? '—' }}<i>天</i></b>
      </div>
    </div>

    <div class="filter-bar">
      <div class="field">
        <label>学生姓名 <span style="color: var(--dim)">（模糊）</span></label>
        <input v-model="filters.stu_name" class="input" placeholder="如：陈明" @keyup.enter="search" />
      </div>
      <div class="field">
        <label>公司名称 <span style="color: var(--dim)">（模糊）</span></label>
        <input v-model="filters.company_name" class="input" placeholder="如：腾讯" @keyup.enter="search" />
      </div>
      <div class="field">
        <label>班级</label>
        <select v-model="filters.class_id" class="select" @change="search">
          <option value="">全部班级</option>
          <option v-for="c in refStore.classes" :key="c.id" :value="c.id">{{ c.class_name }}</option>
        </select>
      </div>
      <div class="field" style="max-width: 102px">
        <label>薪资下限</label>
        <input v-model="filters.min_salary" class="input" type="number" min="0" placeholder="0" @keyup.enter="search" />
      </div>
      <div class="field" style="max-width: 102px">
        <label>薪资上限</label>
        <input v-model="filters.max_salary" class="input" type="number" min="0" placeholder="不限" @keyup.enter="search" />
      </div>
      <div class="filter-actions">
        <div class="segmented">
          <button v-for="t in tabs" :key="t.key" :class="{ on: filters.status === t.key }" @click="setStatus(t.key)">
            {{ t.label }}
          </button>
        </div>
        <button class="btn btn-ghost" @click="reset">重置</button>
        <button class="btn btn-primary" @click="search"><Icon name="search" :size="15" /> 查询</button>
      </div>
    </div>

    <section class="panel">
      <div class="panel-h">
        <div class="panel-title">就业台账</div>
        <span class="chip chip-plain">共 {{ total }} 条</span>
      </div>
      <div class="panel-body">
        <DataTable
          :columns="cols"
          :rows="rows"
          :loading="loading"
          row-key="stu_id"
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
          <template #cell-employment_start_time="{ row }">
            <span class="num muted">{{ fmtDate(row.employment_start_time) }}</span>
          </template>
          <template #cell-offer_time="{ row }">
            <span v-if="row.offer_time" class="num">{{ fmtDate(row.offer_time) }}</span>
            <span v-else class="chip chip-warn">待 Offer</span>
          </template>
          <template #cell-company_name="{ row }">
            <div v-if="row.company_name" class="company">
              <Icon name="building" :size="13" />
              <span>{{ row.company_name }}</span>
            </div>
            <span v-else class="muted">—</span>
          </template>
          <template #cell-salary="{ row }">
            <b v-if="row.salary !== null && row.salary !== undefined" class="num salary">{{ fmtMoney(row.salary) }}</b>
            <span v-else class="muted">—</span>
          </template>
          <template #cell-duration_days="{ row }">
            <span v-if="row.duration_days !== null && row.duration_days !== undefined" class="num" :class="row.duration_days <= 14 ? 'fast' : ''">
              {{ row.duration_days }} 天
            </span>
            <span v-else class="muted">—</span>
          </template>
          <template #cell-action="{ row }">
            <div class="row-actions">
              <button class="btn btn-sm btn-icon" title="编辑" @click="openEdit(row)"><Icon name="edit" :size="14" /></button>
              <button class="btn btn-sm btn-icon btn-danger" title="删除" @click="remove(row)"><Icon name="trash" :size="14" /></button>
            </div>
          </template>
        </DataTable>
        <Pager v-model:page="page" v-model:page-size="pageSize" :total="total" @change="load" />
      </div>
    </section>

    <Modal
      :open="modal"
      :title="editing ? '编辑就业信息' : '新增就业信息'"
      :subtitle="editing ? `${editing.stu_name}（#${editing.stu_id}）` : '先选择学员，再切换是否已拿到 Offer'"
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
        <div class="field full">
          <label>当前状态</label>
          <div class="segmented" style="width: 100%">
            <button type="button" style="flex: 1" :class="{ on: hasOffer }" @click="hasOffer = true">已拿到 Offer</button>
            <button type="button" style="flex: 1" :class="{ on: !hasOffer }" @click="hasOffer = false">待就业（无 Offer）</button>
          </div>
        </div>
        <template v-if="hasOffer">
          <div class="field">
            <label>就业开放时间 <span class="req">*</span></label>
            <input v-model="form.employment_start_time" class="input" type="date" />
          </div>
          <div class="field">
            <label>Offer 下发时间 <span class="req">*</span></label>
            <input v-model="form.offer_time" class="input" type="date" />
          </div>
          <div class="field">
            <label>入职公司</label>
            <input v-model="form.company_name" class="input" maxlength="50" placeholder="最多 50 字，如：腾讯科技" />
          </div>
          <div class="field">
            <label>月薪（元）</label>
            <input v-model.number="form.salary" class="input" type="number" min="0" max="100000" step="500" placeholder="0 - 100000" />
          </div>
        </template>
        <div v-else class="field full">
          <div class="hint-box">待就业状态下，就业开放时间、Offer 时间、公司与薪资均自动置空。</div>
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
import { ref, reactive, computed, onMounted } from 'vue'
import DataTable from '@/components/DataTable.vue'
import Pager from '@/components/Pager.vue'
import Modal from '@/components/Modal.vue'
import Icon from '@/components/Icon.vue'
import { employmentApi, statsApi } from '@/api'
import { useReferenceStore } from '@/stores/reference'
import { fmtDate, fmtMoney, initials } from '@/utils/format'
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
const overview = ref({ employed_count: 0, unemployed_count: 0, avg_salary: 0, fastest_days: null })

const filters = reactive({
  stu_name: '',
  company_name: '',
  class_id: '',
  min_salary: '',
  max_salary: '',
  status: 'all',
})

const tabs = [
  { key: 'all', label: '全部' },
  { key: 'employed', label: '已就业' },
  { key: 'unemployed', label: '待就业' },
]

const cols = [
  { key: 'stu_name', label: '学员 / 班级', width: '190px' },
  { key: 'employment_start_time', label: '就业开放', width: '115px', sortable: true },
  { key: 'offer_time', label: 'Offer 时间', width: '115px', sortable: true },
  { key: 'company_name', label: '就业公司', width: '170px' },
  { key: 'salary', label: '月薪', width: '100px', sortable: true },
  { key: 'duration_days', label: '求职周期', width: '96px' },
  { key: 'action', label: '操作', width: '100px' },
]

const avgSalaryK = computed(() => {
  const n = Number(overview.value.avg_salary || 0)
  return n > 0 ? (n / 1000).toFixed(1) : '0.0'
})

async function load() {
  loading.value = true
  try {
    const [listRes, ovRes] = await Promise.all([
      employmentApi.list({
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

function setStatus(key) {
  filters.status = key
  search()
}

function reset() {
  Object.assign(filters, { stu_name: '', company_name: '', class_id: '', min_salary: '', max_salary: '', status: 'all' })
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
const hasOffer = ref(true)
const formError = ref('')
const form = reactive({
  stu_id: null,
  employment_start_time: '',
  offer_time: '',
  company_name: '',
  salary: null,
})

async function openCreate() {
  await refStore.loadStudents()
  editing.value = null
  hasOffer.value = true
  Object.assign(form, { stu_id: null, employment_start_time: '', offer_time: '', company_name: '', salary: null })
  formError.value = ''
  modal.value = true
}

function openEdit(row) {
  editing.value = row
  hasOffer.value = Boolean(row.offer_time)
  Object.assign(form, {
    stu_id: row.stu_id,
    employment_start_time: row.employment_start_time ? fmtDate(row.employment_start_time) : '',
    offer_time: row.offer_time ? fmtDate(row.offer_time) : '',
    company_name: row.company_name || '',
    salary: row.salary ?? null,
  })
  formError.value = ''
  modal.value = true
}

async function save() {
  formError.value = ''
  if (!editing.value && !form.stu_id) {
    formError.value = '请选择学员'
    return
  }

  let body
  if (hasOffer.value) {
    if (!form.employment_start_time || !form.offer_time) {
      formError.value = '已拿到 Offer 时，就业开放时间与 Offer 时间均不能为空'
      return
    }
    if (form.offer_time < form.employment_start_time) {
      formError.value = 'Offer 下发时间不能早于就业开放时间'
      return
    }
    body = {
      employment_start_time: form.employment_start_time,
      offer_time: form.offer_time,
      company_name: form.company_name.trim() || null,
      salary: form.salary !== '' && form.salary !== null ? Number(form.salary) : null,
    }
  } else {
    body = {
      employment_start_time: null,
      offer_time: null,
      company_name: null,
      salary: null,
    }
  }

  saving.value = true
  try {
    if (editing.value) {
      await employmentApi.update(editing.value.stu_id, body)
      toast.ok('就业信息已更新')
    } else {
      await employmentApi.create({ stu_id: Number(form.stu_id), ...body })
      toast.ok('就业信息已录入')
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
    title: '删除就业记录',
    message: `确定删除「${row.stu_name}」（#${row.stu_id}）的就业记录吗？删除后支持重新录入。`,
    okText: '删除',
  })
  if (!ok) return
  try {
    await employmentApi.remove(row.stu_id)
    toast.ok('就业记录已删除')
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
.page-head p b {
  color: var(--cyan);
  font-weight: 500;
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
.kpi-mini {
  padding: 15px 18px;
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.kpi-mini span {
  font-size: 12px;
  color: var(--muted);
}
.kpi-mini b {
  font-size: 24px;
  font-weight: 600;
}
.kpi-mini i {
  font-style: normal;
  font-size: 12px;
  margin-left: 3px;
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
  background: linear-gradient(150deg, #0f9d6e, #31b8e6);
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
.company {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  color: var(--text-2);
}
.salary {
  color: var(--mint);
}
.fast {
  color: var(--brand);
  font-weight: 600;
}
.hint-box {
  padding: 11px 14px;
  border-radius: 10px;
  background: var(--panel-2);
  border: 1px dashed var(--line-2);
  color: var(--muted);
  font-size: 12.5px;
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
