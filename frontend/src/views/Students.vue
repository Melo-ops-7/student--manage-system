<template>
  <div class="page">
    <div class="page-head">
      <div>
        <div class="eyebrow">MODULE · STUDENTS</div>
        <h1>学生管理</h1>
        <p>学员档案建档、检索与维护。支持姓名<b>模糊搜索</b>、班级 / 性别 / 学历精确筛选、年龄区间与服务端分页排序。</p>
      </div>
      <div class="head-actions">
        <button class="btn" @click="load"><Icon name="refresh" :size="15" :class="{ spin: loading }" /> 刷新</button>
        <button class="btn btn-primary" @click="openCreate"><Icon name="plus" :size="16" /> 新增学员</button>
      </div>
    </div>

    <div class="filter-bar">
      <div class="field" style="max-width: 110px">
        <label>学号</label>
        <input v-model="filters.stu_id" class="input" type="number" min="1" placeholder="精确匹配" @keyup.enter="search" />
      </div>
      <div class="field wide">
        <label>姓名 <span style="color: var(--dim)">（模糊匹配）</span></label>
        <input v-model="filters.stu_name" class="input" placeholder="如：陈" @keyup.enter="search" />
      </div>
      <div class="field">
        <label>班级</label>
        <select v-model="filters.class_id" class="select" @change="search">
          <option value="">全部班级</option>
          <option v-for="c in refStore.classes" :key="c.id" :value="c.id">{{ c.class_name }}</option>
        </select>
      </div>
      <div class="field" style="max-width: 100px">
        <label>性别</label>
        <select v-model="filters.gender" class="select" @change="search">
          <option value="">不限</option>
          <option value="男">男</option>
          <option value="女">女</option>
        </select>
      </div>
      <div class="field" style="max-width: 110px">
        <label>学历</label>
        <select v-model="filters.degree" class="select" @change="search">
          <option value="">不限</option>
          <option v-for="d in degrees" :key="d" :value="d">{{ d }}</option>
        </select>
      </div>
      <div class="field" style="max-width: 90px">
        <label>年龄起</label>
        <input v-model="filters.min_age" class="input" type="number" min="0" max="120" placeholder="0" @keyup.enter="search" />
      </div>
      <div class="field" style="max-width: 90px">
        <label>年龄止</label>
        <input v-model="filters.max_age" class="input" type="number" min="0" max="120" placeholder="120" @keyup.enter="search" />
      </div>
      <div class="filter-actions">
        <button class="btn btn-ghost" @click="reset">重置</button>
        <button class="btn btn-primary" @click="search"><Icon name="search" :size="15" /> 查询</button>
      </div>
    </div>

    <section class="panel">
      <div class="panel-h">
        <div class="panel-title">学员列表</div>
        <div class="row" style="gap: 8px">
          <span class="chip chip-plain">共 {{ total }} 人</span>
          <span class="chip chip-cyan">本页 {{ rows.length }} 人</span>
        </div>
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
                <i>#{{ row.stu_id }} · {{ row.class_name || refStore.className(row.class_id) }}</i>
              </div>
            </div>
          </template>
          <template #cell-stu_gender="{ row }">
            <span class="chip" :class="row.stu_gender === '男' ? 'chip-blue' : 'chip-violet'">{{ row.stu_gender }}</span>
          </template>
          <template #cell-stu_age="{ row }"><span class="num">{{ row.stu_age }}</span><span class="muted"> 岁</span></template>
          <template #cell-degree="{ row }"><span class="chip chip-plain">{{ row.degree }}</span></template>
          <template #cell-school="{ row }">
            <div class="cell-2">
              <b>{{ row.stu_school }}</b>
              <i>{{ row.stu_major }} · {{ row.stu_origin }}</i>
            </div>
          </template>
          <template #cell-start_time="{ row }">
            <span class="num muted" style="font-size: 12px">{{ fmtDate(row.start_time) }} → {{ fmtDate(row.end_time) }}</span>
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
      :title="editingId ? '编辑学员档案' : '新增学员档案'"
      :subtitle="editingId ? `学号 #${editingId} · 变更姓名或班级将同步更新就业记录` : '所有带 * 字段必填，所属班级必须已存在'"
      wide
      @close="modal = false"
    >
      <div class="form-grid">
        <div class="field">
          <label>姓名 <span class="req">*</span></label>
          <input v-model="form.stu_name" class="input" maxlength="30" placeholder="2 - 30 字，仅中文/字母" />
        </div>
        <div class="field">
          <label>所属班级 <span class="req">*</span></label>
          <select v-model="form.class_id" class="select">
            <option :value="null" disabled>请选择班级</option>
            <option v-for="c in refStore.classes" :key="c.id" :value="c.id">{{ c.class_name }}</option>
          </select>
        </div>
        <div class="field">
          <label>性别 <span class="req">*</span></label>
          <div class="segmented" style="width: 100%">
            <button type="button" style="flex: 1" :class="{ on: form.stu_gender === '男' }" @click="form.stu_gender = '男'">男</button>
            <button type="button" style="flex: 1" :class="{ on: form.stu_gender === '女' }" @click="form.stu_gender = '女'">女</button>
          </div>
        </div>
        <div class="field">
          <label>年龄 <span class="req">*</span></label>
          <input v-model.number="form.stu_age" class="input" type="number" min="15" max="80" placeholder="15 - 80" />
        </div>
        <div class="field">
          <label>学历 <span class="req">*</span></label>
          <select v-model="form.degree" class="select">
            <option v-for="d in degrees" :key="d" :value="d">{{ d }}</option>
          </select>
        </div>
        <div class="field">
          <label>顾问编号 <span class="req">*</span></label>
          <input v-model.number="form.consultant_id" class="input" type="number" min="1" placeholder="≥ 1" />
        </div>
        <div class="field">
          <label>籍贯 <span class="req">*</span></label>
          <input v-model="form.stu_origin" class="input" maxlength="50" placeholder="如：广东深圳" />
        </div>
        <div class="field">
          <label>毕业院校 <span class="req">*</span></label>
          <input v-model="form.stu_school" class="input" maxlength="50" placeholder="如：深圳大学" />
        </div>
        <div class="field full">
          <label>专业 <span class="req">*</span></label>
          <input v-model="form.stu_major" class="input" maxlength="50" placeholder="如：计算机科学与技术" />
        </div>
        <div class="field">
          <label>入学时间 <span class="req">*</span></label>
          <input v-model="form.start_time" class="input" type="date" />
        </div>
        <div class="field">
          <label>毕业时间 <span class="req">*</span></label>
          <input v-model="form.end_time" class="input" type="date" />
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
import { useRoute } from 'vue-router'
import DataTable from '@/components/DataTable.vue'
import Pager from '@/components/Pager.vue'
import Modal from '@/components/Modal.vue'
import Icon from '@/components/Icon.vue'
import { studentApi } from '@/api'
import { useReferenceStore } from '@/stores/reference'
import { fmtDate, initials } from '@/utils/format'
import { toast } from '@/utils/toast'
import { confirmDialog } from '@/utils/confirm'

const route = useRoute()
const refStore = useReferenceStore()

const rows = ref([])
const loading = ref(true)
const total = ref(0)
const page = ref(1)
const pageSize = ref(10)
const sortBy = ref('stu_id')
const sortOrder = ref('desc')

const filters = reactive({
  stu_id: '',
  stu_name: '',
  class_id: '',
  gender: '',
  degree: '',
  min_age: '',
  max_age: '',
})

const degrees = ['高中', '中专', '大专', '本科', '硕士', '博士']

const cols = [
  { key: 'stu_name', label: '学员', width: '190px', sortable: true },
  { key: 'stu_gender', label: '性别', width: '74px', sortable: true },
  { key: 'stu_age', label: '年龄', width: '82px', sortable: true },
  { key: 'degree', label: '学历', width: '84px' },
  { key: 'school', label: '院校 / 专业 / 籍贯', width: '230px' },
  { key: 'start_time', label: '在读周期', width: '205px', sortable: true },
  { key: 'action', label: '操作', width: '100px' },
]

async function load() {
  loading.value = true
  try {
    const res = await studentApi.list({
      ...filters,
      page: page.value,
      size: pageSize.value,
      order_by: sortBy.value,
      order: sortOrder.value,
    })
    const data = res.data || {}
    rows.value = data.items || []
    total.value = data.total || 0
    if (page.value > 1 && rows.value.length === 0 && total.value > 0) {
      page.value = Math.max(1, Math.ceil(total.value / pageSize.value))
      await load()
    }
  } finally {
    loading.value = false
  }
}

function search() {
  page.value = 1
  load()
}

function reset() {
  Object.assign(filters, { stu_id: '', stu_name: '', class_id: '', gender: '', degree: '', min_age: '', max_age: '' })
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
const editingId = ref(null)
const formError = ref('')

const blank = () => ({
  class_id: null,
  stu_name: '',
  stu_origin: '',
  stu_school: '',
  stu_major: '',
  start_time: '',
  end_time: '',
  degree: '本科',
  consultant_id: 1,
  stu_age: null,
  stu_gender: '男',
})
const form = reactive(blank())

function openCreate() {
  Object.assign(form, blank())
  if (refStore.classes.length === 1) form.class_id = refStore.classes[0].id
  editingId.value = null
  formError.value = ''
  modal.value = true
}

function openEdit(row) {
  editingId.value = row.stu_id
  Object.assign(form, {
    class_id: row.class_id,
    stu_name: row.stu_name,
    stu_origin: row.stu_origin,
    stu_school: row.stu_school,
    stu_major: row.stu_major,
    start_time: fmtDate(row.start_time),
    end_time: fmtDate(row.end_time),
    degree: row.degree,
    consultant_id: row.consultant_id,
    stu_age: row.stu_age,
    stu_gender: row.stu_gender,
  })
  formError.value = ''
  modal.value = true
}

function validate() {
  if (!form.stu_name || form.stu_name.trim().length < 2) return '姓名至少 2 个字'
  if (!form.class_id) return '请选择所属班级'
  if (!form.stu_origin || form.stu_origin.trim().length < 2) return '请填写籍贯（至少 2 字）'
  if (!form.stu_school || form.stu_school.trim().length < 2) return '请填写毕业院校'
  if (!form.stu_major || form.stu_major.trim().length < 2) return '请填写专业'
  if (!form.start_time || !form.end_time) return '请选择入学与毕业时间'
  if (form.end_time <= form.start_time) return '毕业时间必须晚于入学时间'
  if (!form.stu_age || form.stu_age < 15 || form.stu_age > 80) return '年龄需在 15 - 80 之间'
  if (!form.consultant_id || form.consultant_id < 1) return '顾问编号需 ≥ 1'
  return ''
}

async function save() {
  formError.value = validate()
  if (formError.value) return
  saving.value = true
  try {
    const payload = {
      ...form,
      class_id: Number(form.class_id),
      consultant_id: Number(form.consultant_id),
      stu_age: Number(form.stu_age),
    }
    if (editingId.value) {
      await studentApi.update(editingId.value, payload)
      toast.ok('学员信息已更新')
    } else {
      await studentApi.create(payload)
      toast.ok('学员建档成功')
    }
    modal.value = false
    refStore.invalidate('students')
    refStore.invalidate('classes')
    await load()
  } catch (e) {
    formError.value = e.readableMessage || '保存失败'
  } finally {
    saving.value = false
  }
}

async function remove(row) {
  const ok = await confirmDialog({
    title: '删除学员档案',
    message: `确定删除「${row.stu_name}」（#${row.stu_id}）吗？系统执行软删除，历史成绩将保留用于统计追溯。`,
    okText: '删除',
  })
  if (!ok) return
  try {
    await studentApi.remove(row.stu_id)
    toast.ok('已删除')
    refStore.invalidate('students')
    refStore.invalidate('classes')
    await load()
  } catch {
    /* 已由拦截器提示 */
  }
}

onMounted(async () => {
  await Promise.allSettled([refStore.loadClasses(), load()])
  if (route.query.id) {
    try {
      const res = await studentApi.get(Number(route.query.id), { silent: true })
      if (res.data) openEdit(res.data)
    } catch {
      /* ignore */
    }
  } else if (route.query.new) {
    openCreate()
  }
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
  border: 1px solid #dbe8fa;
  color: #fff;
  font-size: 12.5px;
  flex-shrink: 0;
}
.who b {
  display: block;
  font-size: 13px;
  font-weight: 500;
  color: var(--text);
  line-height: 1.3;
}
.who i {
  font-style: normal;
  font-size: 10.5px;
  color: var(--dim);
}
.cell-2 b {
  display: block;
  font-size: 12.5px;
  color: var(--text-2);
}
.cell-2 i {
  font-style: normal;
  font-size: 10.5px;
  color: var(--dim);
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
  .page-head {
    flex-direction: column;
    align-items: flex-start;
  }
}
</style>
