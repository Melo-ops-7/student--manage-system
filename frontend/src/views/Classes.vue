<template>
  <div class="page">
    <div class="page-head">
      <div>
        <div class="eyebrow">MODULE · CLASSES</div>
        <h1>班级管理</h1>
        <p>开班计划与「班主任 / 授课老师 / 助教」三角配置。下拉框按职称自动过滤，班容与性别分布由后端实时聚合。</p>
      </div>
      <div class="head-actions">
        <button class="btn" @click="load"><Icon name="refresh" :size="15" :class="{ spin: loading }" /> 刷新</button>
        <button class="btn btn-primary" @click="openCreate"><Icon name="plus" :size="16" /> 新增班级</button>
      </div>
    </div>

    <div class="stat-strip">
      <div class="ss"><span>班级总数</span><b class="num">{{ total }}</b></div>
      <div class="ss"><span>在读学员</span><b class="num">{{ overview.student_count }}</b></div>
      <div class="ss"><span>平均班容</span><b class="num">{{ avgSize }}</b></div>
      <div class="ss"><span>最近开班</span><b>{{ latestDate }}</b></div>
    </div>

    <div class="filter-bar">
      <div class="field wide">
        <label>班级名称 <span style="color: var(--dim)">（模糊匹配）</span></label>
        <input v-model="filters.class_name" class="input" placeholder="如：AI 开发" @keyup.enter="search" />
      </div>
      <div class="filter-actions">
        <button class="btn btn-ghost" @click="reset">重置</button>
        <button class="btn btn-primary" @click="search"><Icon name="search" :size="15" /> 查询</button>
      </div>
    </div>

    <div v-if="loading" class="cards">
      <div v-for="n in 6" :key="n" class="panel cls-card">
        <div class="sk" style="height: 16px; width: 45%"></div>
        <div class="sk" style="height: 12px; width: 70%; margin-top: 12px"></div>
        <div class="sk" style="height: 54px; width: 100%; margin-top: 18px"></div>
      </div>
    </div>

    <template v-else-if="classes.length">
      <div class="cards">
        <article
          v-for="(c, i) in classes"
          :key="c.id"
          class="panel panel-hover cls-card rise"
          :style="{ animationDelay: i * 0.04 + 's' }"
        >
          <header class="cc-head">
            <div class="cc-badge"><Icon name="layers" :size="17" /></div>
            <div class="cc-t">
              <h3>{{ c.class_name }}</h3>
              <span class="mono-label">CLASS #{{ String(c.id).padStart(3, '0') }}</span>
            </div>
            <div class="cc-actions">
              <button class="btn btn-sm btn-icon" title="班级详情" @click="openDetail(c)"><Icon name="search" :size="14" /></button>
              <button class="btn btn-sm btn-icon" title="编辑" @click="openEdit(c)"><Icon name="edit" :size="14" /></button>
              <button class="btn btn-sm btn-icon btn-danger" title="删除" @click="remove(c)"><Icon name="trash" :size="14" /></button>
            </div>
          </header>

          <div class="cc-meta">
            <span><Icon name="calendar" :size="13" /> 开班 {{ fmtDate(c.start_date) }}</span>
            <span><Icon name="users" :size="13" /> {{ c.student_count }} 名学员</span>
          </div>

          <div class="cc-teachers">
            <div v-for="t in teacherSlots(c)" :key="t.label" class="t">
              <span class="t-dot" :style="{ color: t.color }"></span>
              <div>
                <i>{{ t.label }}</i>
                <b>{{ t.name }}</b>
              </div>
            </div>
          </div>

          <div class="cc-bar">
            <span :style="{ width: fillPct(c.student_count) }"></span>
          </div>
          <div class="cc-foot">
            <span class="muted">班容 {{ c.student_count }} / {{ capacity }}</span>
            <span class="chip chip-cyan">男 {{ c.man_num }} · 女 {{ c.women_num }}</span>
          </div>
        </article>
      </div>

      <div class="panel" style="padding: 4px 16px 14px; margin-top: 14px">
        <Pager v-model:page="page" v-model:page-size="pageSize" :total="total" :sizes="[9, 18, 36]" @change="load" />
      </div>
    </template>

    <div v-else class="panel">
      <div class="empty">
        <div class="empty-art"><Icon name="layers" :size="26" /></div>
        <div>
          <div style="color: var(--text-2); margin-bottom: 4px">没有匹配的班级</div>
          <div style="font-size: 12.5px">请先在「教师团队」维护班主任 / 授课老师 / 助教，再创建班级</div>
        </div>
        <button class="btn btn-primary" @click="openCreate"><Icon name="plus" :size="15" /> 新增班级</button>
      </div>
    </div>

    <!-- 新增/编辑表单 -->
    <Modal
      :open="modal"
      :title="editingId ? '编辑班级' : '新增班级'"
      subtitle="三位老师必须具备对应职称，班级改名将自动同步就业记录"
      @close="modal = false"
    >
      <div class="form-grid">
        <div class="field full">
          <label>班级名称 <span class="req">*</span></label>
          <input v-model="form.class_name" class="input" maxlength="20" placeholder="最多 20 个字，如：AI 应用开发 01 班" />
        </div>
        <div class="field full">
          <label>开班时间 <span class="req">*</span></label>
          <input v-model="form.start_date" class="input" type="date" />
        </div>
        <div class="field">
          <label>班主任 <span class="req">*</span></label>
          <select v-model="form.head_teacher_id" class="select">
            <option :value="null" disabled>选择班主任</option>
            <option v-for="t in refStore.teachersByTitle('班主任')" :key="t.id" :value="t.id">{{ t.teacher_name }}</option>
          </select>
        </div>
        <div class="field">
          <label>授课老师 <span class="req">*</span></label>
          <select v-model="form.teacher_id" class="select">
            <option :value="null" disabled>选择授课老师</option>
            <option v-for="t in refStore.teachersByTitle('授课老师')" :key="t.id" :value="t.id">{{ t.teacher_name }}</option>
          </select>
        </div>
        <div class="field full">
          <label>助教 <span class="req">*</span></label>
          <select v-model="form.ass_teacher" class="select">
            <option :value="null" disabled>选择助教</option>
            <option v-for="t in refStore.teachersByTitle('助教')" :key="t.id" :value="t.id">{{ t.teacher_name }}</option>
          </select>
        </div>
      </div>
      <div v-if="formError" class="form-err"><Icon name="alert" :size="14" /> {{ formError }}</div>
      <template #footer>
        <button class="btn" @click="modal = false">取消</button>
        <button class="btn btn-primary" :disabled="saving" @click="save">{{ saving ? '保存中…' : '保存' }}</button>
      </template>
    </Modal>

    <!-- 班级详情 -->
    <Modal
      :open="detailOpen"
      :title="detail?.class_info?.class_name || '班级详情'"
      :subtitle="detail ? `开班 ${fmtDate(detail.class_info.start_date)} · 共 ${detail.student_count} 名在读学员` : ''"
      wide
      @close="detailOpen = false"
    >
      <div v-if="detailLoading" class="empty">加载中…</div>
      <div v-else-if="detail">
        <div class="cc-teachers" style="margin-bottom: 16px">
          <div v-for="t in teacherSlots(detail.class_info)" :key="t.label" class="t">
            <span class="t-dot" :style="{ color: t.color }"></span>
            <div><i>{{ t.label }}</i><b>{{ t.name }}</b></div>
          </div>
        </div>
        <div v-if="detail.students.length" class="stu-chips">
          <RouterLink
            v-for="s in detail.students"
            :key="s.id"
            :to="{ path: '/students', query: { id: s.id } }"
            class="stu-chip"
            @click="detailOpen = false"
          >
            <span class="av">{{ initials(s.name) }}</span>
            <span>{{ s.name }}</span>
            <i>#{{ s.id }} · {{ s.gender || '' }}</i>
          </RouterLink>
        </div>
        <div v-else class="empty" style="padding: 26px">该班级暂无在读学员</div>
      </div>
    </Modal>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import Modal from '@/components/Modal.vue'
import Pager from '@/components/Pager.vue'
import Icon from '@/components/Icon.vue'
import { classApi, statsApi } from '@/api'
import { useReferenceStore } from '@/stores/reference'
import { fmtDate, initials } from '@/utils/format'
import { toast } from '@/utils/toast'
import { confirmDialog } from '@/utils/confirm'

const refStore = useReferenceStore()
const capacity = 30

const classes = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(9)
const loading = ref(true)
const overview = ref({ student_count: 0, class_count: 0 })
const filters = reactive({ class_name: '' })

const avgSize = computed(() =>
  overview.value.class_count ? Math.round((overview.value.student_count / overview.value.class_count) * 10) / 10 : 0
)
const latestDate = computed(() => {
  const dates = classes.value.map((c) => c.start_date).filter(Boolean).sort()
  return dates.length ? fmtDate(dates[dates.length - 1]) : '—'
})

const fillPct = (count) => `${Math.min(100, Math.round(((count || 0) / capacity) * 100))}%`

const teacherSlots = (c) => [
  { label: '班主任', name: c.head_teacher_name || '未分配', color: '#2E74E6' },
  { label: '授课老师', name: c.teacher_name || '未分配', color: '#0D8FD4' },
  { label: '助教', name: c.ass_teacher_name || '未分配', color: '#7466E8' },
]

async function load() {
  loading.value = true
  try {
    const [clsRes, ovRes] = await Promise.all([
      classApi.list({ ...filters, page: page.value, size: pageSize.value, order_by: 'id', order: 'desc' }),
      statsApi.overview({ silent: true }),
    ])
    classes.value = clsRes.data?.items || []
    total.value = clsRes.data?.total || 0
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
  filters.class_name = ''
  search()
}

/* ---------------- 详情 ---------------- */
const detailOpen = ref(false)
const detailLoading = ref(false)
const detail = ref(null)

async function openDetail(c) {
  detailOpen.value = true
  detailLoading.value = true
  detail.value = null
  try {
    const res = await classApi.get(c.id)
    detail.value = res.data
  } finally {
    detailLoading.value = false
  }
}

/* ---------------- 表单 ---------------- */
const modal = ref(false)
const saving = ref(false)
const editingId = ref(null)
const formError = ref('')
const blank = () => ({ class_name: '', start_date: '', head_teacher_id: null, teacher_id: null, ass_teacher: null })
const form = reactive(blank())

function openCreate() {
  Object.assign(form, blank())
  editingId.value = null
  formError.value = ''
  modal.value = true
}

function openEdit(c) {
  editingId.value = c.id
  Object.assign(form, {
    class_name: c.class_name,
    start_date: fmtDate(c.start_date),
    head_teacher_id: c.head_teacher_id,
    teacher_id: c.teacher_id,
    ass_teacher: c.ass_teacher,
  })
  formError.value = ''
  modal.value = true
}

function validate() {
  if (!form.class_name.trim()) return '请填写班级名称'
  if (form.class_name.trim().length > 20) return '班级名称最多 20 个字'
  if (!form.start_date) return '请选择开班时间'
  if (!form.head_teacher_id || !form.teacher_id || !form.ass_teacher) return '请选择完整的三位老师'
  return ''
}

async function save() {
  formError.value = validate()
  if (formError.value) return
  saving.value = true
  try {
    const payload = {
      class_name: form.class_name.trim(),
      start_date: form.start_date,
      head_teacher_id: Number(form.head_teacher_id),
      teacher_id: Number(form.teacher_id),
      ass_teacher: Number(form.ass_teacher),
    }
    if (editingId.value) {
      await classApi.update(editingId.value, payload)
      toast.ok('班级已更新')
    } else {
      await classApi.create(payload)
      toast.ok('班级创建成功')
    }
    modal.value = false
    refStore.invalidate('classes')
    await load()
  } catch (e) {
    formError.value = e.readableMessage || '保存失败'
  } finally {
    saving.value = false
  }
}

async function remove(c) {
  const ok = await confirmDialog({
    title: '删除班级',
    message: `确定删除「${c.class_name}」吗？若该班级下仍有在读学员，后端会拒绝删除（409）。`,
    okText: '删除',
  })
  if (!ok) return
  try {
    await classApi.remove(c.id)
    toast.ok('班级已删除')
    refStore.invalidate('classes')
    await load()
  } catch {
    /* 拦截器已提示 */
  }
}

onMounted(async () => {
  await Promise.allSettled([refStore.loadTeachers(), load()])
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
.stat-strip {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
  margin-bottom: 18px;
}
.ss {
  padding: 15px 18px;
  border-radius: var(--r);
  background: var(--panel);
  border: 1px solid var(--line);
  box-shadow: var(--sh);
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.ss span {
  font-size: 12px;
  color: var(--muted);
}
.ss b {
  font-size: 22px;
  font-weight: 600;
  color: var(--text);
}
.cards {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 14px;
}
.cls-card {
  padding: 18px;
  display: flex;
  flex-direction: column;
  gap: 14px;
}
.cc-head {
  display: flex;
  align-items: center;
  gap: 11px;
}
.cc-badge {
  width: 38px;
  height: 38px;
  border-radius: 11px;
  display: grid;
  place-items: center;
  background: var(--ice);
  color: var(--brand);
  flex-shrink: 0;
}
.cc-t {
  min-width: 0;
  flex: 1;
}
.cc-t h3 {
  font-size: 15.5px;
  font-weight: 600;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.cc-actions {
  display: flex;
  gap: 5px;
}
.cc-meta {
  display: flex;
  gap: 14px;
  font-size: 12px;
  color: var(--muted);
}
.cc-meta span {
  display: inline-flex;
  align-items: center;
  gap: 5px;
}
.cc-teachers {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 8px;
  padding: 10px;
  border-radius: 12px;
  background: var(--panel-2);
  border: 1px solid var(--line);
}
.t {
  display: flex;
  align-items: center;
  gap: 7px;
  min-width: 0;
}
.t-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: currentColor;
  flex-shrink: 0;
}
.t i {
  display: block;
  font-style: normal;
  font-size: 10.5px;
  color: var(--dim);
}
.t b {
  display: block;
  font-size: 12.5px;
  font-weight: 500;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.cc-bar {
  height: 6px;
  border-radius: 99px;
  background: var(--bg-soft);
  overflow: hidden;
}
.cc-bar span {
  display: block;
  height: 100%;
  border-radius: 99px;
  background: var(--grad);
  transition: width 0.5s var(--ease);
}
.cc-foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-size: 12px;
}
.stu-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}
.stu-chip {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  padding: 6px 11px 6px 7px;
  border-radius: 10px;
  background: var(--panel-2);
  border: 1px solid var(--line);
  font-size: 12.5px;
  transition: border-color 0.2s, transform 0.2s;
}
.stu-chip:hover {
  border-color: var(--brand);
  transform: translateY(-1px);
}
.stu-chip .av {
  width: 24px;
  height: 24px;
  border-radius: 7px;
  display: grid;
  place-items: center;
  background: var(--brand);
  color: #fff;
  font-size: 11px;
}
.stu-chip i {
  font-style: normal;
  font-size: 11px;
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
@media (max-width: 1100px) {
  .cards {
    grid-template-columns: repeat(2, 1fr);
  }
}
@media (max-width: 720px) {
  .stat-strip {
    grid-template-columns: repeat(2, 1fr);
  }
  .cards {
    grid-template-columns: 1fr;
  }
}
</style>
