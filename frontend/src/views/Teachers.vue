<template>
  <div class="page">
    <div class="page-head">
      <div>
        <div class="eyebrow">MODULE · TEACHERS</div>
        <h1>教师团队</h1>
        <p>班主任、授课老师、助教三类职称统一维护。已绑定班级的教师受引用保护，不能直接删除或冲突改职称。</p>
      </div>
      <div class="head-actions">
        <button class="btn" @click="load"><Icon name="refresh" :size="15" :class="{ spin: loading }" /> 刷新</button>
        <button class="btn btn-primary" @click="openCreate"><Icon name="plus" :size="16" /> 新增教师</button>
      </div>
    </div>

    <div class="filter-bar">
      <div class="field wide">
        <label>教师姓名 <span style="color: var(--dim)">（模糊匹配）</span></label>
        <input v-model="filters.teacher_name" class="input" placeholder="输入「张」可搜到「张老师」" @keyup.enter="search" />
      </div>
      <div class="field" style="max-width: 105px">
        <label>性别</label>
        <select v-model="filters.gender" class="select" @change="search">
          <option value="">不限</option>
          <option value="男">男</option>
          <option value="女">女</option>
        </select>
      </div>
      <div class="filter-actions">
        <div class="segmented">
          <button :class="{ on: filters.title === '' }" @click="setTitle('')">全部</button>
          <button v-for="t in titles" :key="t" :class="{ on: filters.title === t }" @click="setTitle(t)">{{ t }}</button>
        </div>
        <button class="btn btn-ghost" @click="reset">重置</button>
        <button class="btn btn-primary" @click="search"><Icon name="search" :size="15" /> 查询</button>
      </div>
    </div>

    <div v-if="loading" class="t-grid">
      <div v-for="n in 6" :key="n" class="panel t-card">
        <div class="sk" style="height: 44px; width: 44px; border-radius: 13px"></div>
        <div class="sk" style="height: 14px; width: 50%; margin-top: 14px"></div>
        <div class="sk" style="height: 10px; width: 80%; margin-top: 10px"></div>
      </div>
    </div>

    <template v-else-if="teachers.length">
      <div class="t-grid">
        <article
          v-for="(t, i) in teachers"
          :key="t.id"
          class="panel panel-hover t-card rise"
          :style="{ animationDelay: i * 0.04 + 's' }"
        >
          <header class="t-head">
            <div class="t-av" :class="titleKey(t.title)">{{ initials(t.teacher_name) }}</div>
            <div class="t-id">
              <h3>{{ t.teacher_name }}</h3>
              <span class="mono-label">NO. {{ String(t.id).padStart(3, '0') }}</span>
            </div>
            <span class="chip" :class="titleChip(t.title)">{{ t.title }}</span>
          </header>

          <div class="t-info">
            <div class="ti-row"><Icon name="phone" :size="13" /><span class="num">{{ t.phone }}</span></div>
            <div class="ti-row"><Icon name="mail" :size="13" /><span>{{ t.email || '未填写邮箱' }}</span></div>
            <div class="ti-row"><Icon name="calendar" :size="13" /><span>入职 {{ fmtDate(t.hire_date) }}</span></div>
          </div>

          <footer class="t-foot">
            <span class="chip chip-plain">{{ t.gender }}</span>
            <div class="t-acts">
              <button class="btn btn-sm btn-ghost" @click="openEdit(t)"><Icon name="edit" :size="13" /> 编辑</button>
              <button class="btn btn-sm btn-ghost btn-del" title="删除" @click="remove(t)"><Icon name="trash" :size="13" /></button>
            </div>
          </footer>
        </article>
      </div>

      <div class="panel" style="padding: 4px 16px 14px; margin-top: 14px">
        <Pager v-model:page="page" v-model:page-size="pageSize" :total="total" :sizes="[9, 18, 36]" @change="load" />
      </div>
    </template>

    <div v-else class="panel">
      <div class="empty">
        <div class="empty-art"><Icon name="badge" :size="26" /></div>
        <div>
          <div style="color: var(--text-2); margin-bottom: 4px">没有匹配的教师</div>
          <div style="font-size: 12.5px">换个筛选条件，或新增一位教师</div>
        </div>
      </div>
    </div>

    <Modal
      :open="modal"
      :title="editingId ? '编辑教师信息' : '新增教师'"
      :subtitle="editingId ? `工号 #${editingId}` : '工号可留空，由数据库自增'"
      @close="modal = false"
    >
      <div class="form-grid">
        <div class="field">
          <label>姓名 <span class="req">*</span></label>
          <input v-model="form.teacher_name" class="input" maxlength="20" placeholder="最多 20 字" />
        </div>
        <div class="field">
          <label>职称 <span class="req">*</span></label>
          <select v-model="form.title" class="select">
            <option v-for="t in titles" :key="t" :value="t">{{ t }}</option>
          </select>
        </div>
        <div class="field">
          <label>性别 <span class="req">*</span></label>
          <div class="segmented" style="width: 100%">
            <button type="button" style="flex: 1" :class="{ on: form.gender === '男' }" @click="form.gender = '男'">男</button>
            <button type="button" style="flex: 1" :class="{ on: form.gender === '女' }" @click="form.gender = '女'">女</button>
          </div>
        </div>
        <div class="field">
          <label>入职日期 <span class="req">*</span></label>
          <input v-model="form.hire_date" class="input" type="date" />
        </div>
        <div class="field">
          <label>手机号 <span class="req">*</span></label>
          <input v-model="form.phone" class="input" maxlength="20" placeholder="如：13800000000" />
        </div>
        <div class="field">
          <label>邮箱</label>
          <input v-model="form.email" class="input" maxlength="30" placeholder="选填，清空表示删除" />
        </div>
        <div class="field" v-if="!editingId">
          <label>工号</label>
          <input v-model="form.id" class="input" type="number" min="1" placeholder="留空自动分配" />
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
import Modal from '@/components/Modal.vue'
import Pager from '@/components/Pager.vue'
import Icon from '@/components/Icon.vue'
import { teacherApi } from '@/api'
import { useReferenceStore } from '@/stores/reference'
import { fmtDate, initials, titleChip } from '@/utils/format'
import { toast } from '@/utils/toast'
import { confirmDialog } from '@/utils/confirm'

const refStore = useReferenceStore()
const titles = ['班主任', '授课老师', '助教']

const teachers = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(9)
const loading = ref(true)
const filters = reactive({ teacher_name: '', title: '', gender: '' })

const titleKey = (t) => ({ 班主任: 'blue', 授课老师: 'cyan', 助教: 'violet' }[t] || 'blue')

async function load() {
  loading.value = true
  try {
    const res = await teacherApi.list({
      ...filters,
      page: page.value,
      size: pageSize.value,
      order_by: 'id',
      order: 'asc',
    })
    teachers.value = res.data?.items || []
    total.value = res.data?.total || 0
  } finally {
    loading.value = false
  }
}

function search() {
  page.value = 1
  load()
}

function setTitle(t) {
  filters.title = t
  search()
}

function reset() {
  Object.assign(filters, { teacher_name: '', title: '', gender: '' })
  search()
}

/* ---------------- 表单 ---------------- */
const modal = ref(false)
const saving = ref(false)
const editingId = ref(null)
const formError = ref('')
const blank = () => ({ id: '', teacher_name: '', title: '授课老师', gender: '男', phone: '', email: '', hire_date: '' })
const form = reactive(blank())

function openCreate() {
  Object.assign(form, blank())
  editingId.value = null
  formError.value = ''
  modal.value = true
}

function openEdit(t) {
  editingId.value = t.id
  Object.assign(form, {
    id: t.id,
    teacher_name: t.teacher_name,
    title: t.title,
    gender: t.gender,
    phone: t.phone,
    email: t.email || '',
    hire_date: fmtDate(t.hire_date),
  })
  formError.value = ''
  modal.value = true
}

function validate() {
  if (!form.teacher_name.trim()) return '请填写教师姓名'
  if (!form.phone.trim()) return '请填写手机号'
  if (!form.hire_date) return '请选择入职日期'
  return ''
}

async function save() {
  formError.value = validate()
  if (formError.value) return
  saving.value = true
  try {
    const payload = {
      teacher_name: form.teacher_name.trim(),
      title: form.title,
      gender: form.gender,
      phone: form.phone.trim(),
      email: form.email.trim(),
      hire_date: form.hire_date,
    }
    if (!editingId.value && form.id !== '' && form.id !== null) {
      payload.id = Number(form.id)
    }
    if (editingId.value) {
      await teacherApi.update(editingId.value, payload)
      toast.ok('教师信息已更新')
    } else {
      await teacherApi.create(payload)
      toast.ok('教师新增成功')
    }
    modal.value = false
    refStore.invalidate('teachers')
    await load()
  } catch (e) {
    formError.value = e.readableMessage || '保存失败'
  } finally {
    saving.value = false
  }
}

async function remove(t) {
  const ok = await confirmDialog({
    title: '删除教师',
    message: `确定删除「${t.teacher_name}」（工号 #${t.id}）吗？若已关联班级，系统会提示先更换师资。`,
    okText: '删除',
  })
  if (!ok) return
  try {
    await teacherApi.remove(t.id)
    toast.ok('教师已删除')
    refStore.invalidate('teachers')
    await load()
  } catch {
    /* 拦截器已提示 */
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
  max-width: 720px;
}
.head-actions {
  display: flex;
  gap: 10px;
}
.t-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 14px;
}
.t-card {
  padding: 18px;
  display: flex;
  flex-direction: column;
  gap: 14px;
}
.t-head {
  display: flex;
  align-items: center;
  gap: 12px;
}
.t-av {
  width: 42px;
  height: 42px;
  border-radius: 12px;
  display: grid;
  place-items: center;
  color: #fff;
  font-size: 15px;
  font-weight: 600;
  flex-shrink: 0;
}
.t-av.blue {
  background: linear-gradient(145deg, #2e74e6, #5a9cf4);
}
.t-av.cyan {
  background: linear-gradient(145deg, #0d8fd4, #4cc3f0);
}
.t-av.violet {
  background: linear-gradient(145deg, #7466e8, #9c92f5);
}
.t-id {
  flex: 1;
  min-width: 0;
}
.t-id h3 {
  font-size: 15.5px;
  font-weight: 600;
}
.t-info {
  display: flex;
  flex-direction: column;
  gap: 7px;
  padding: 10px 12px;
  border-radius: 12px;
  background: var(--panel-2);
  border: 1px solid var(--line);
}
.ti-row {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12.5px;
  color: var(--text-2);
}
.t-foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.t-acts {
  display: flex;
  gap: 4px;
}
.btn-del {
  color: var(--danger);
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
@media (max-width: 1060px) {
  .t-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}
@media (max-width: 680px) {
  .t-grid {
    grid-template-columns: 1fr;
  }
}
</style>
