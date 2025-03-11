import { defineStore } from 'pinia'
import { ref } from 'vue'
import { classApi, studentApi, teacherApi } from '@/api'

/**
 * 共享基础字典缓存（班级 / 教师 / 学员下拉项），
 * 避免每个业务页面反复拉取基础列表；任一模块增删改后调用对应 invalidate 刷新。
 */
export const useReferenceStore = defineStore('reference', () => {
  const classes = ref([])
  const teachers = ref([])
  const students = ref([])

  const loaded = ref({ classes: false, teachers: false, students: false })

  async function loadClasses(force = false) {
    if (loaded.value.classes && !force) return classes.value
    const res = await classApi.list({ page: 1, size: 200, order_by: 'id', order: 'asc' }, { silent: true })
    classes.value = res.data?.items || []
    loaded.value.classes = true
    return classes.value
  }

  async function loadTeachers(force = false) {
    if (loaded.value.teachers && !force) return teachers.value
    const res = await teacherApi.list({ page: 1, size: 200, order_by: 'id', order: 'asc' }, { silent: true })
    teachers.value = res.data?.items || []
    loaded.value.teachers = true
    return teachers.value
  }

  async function loadStudents(force = false) {
    if (loaded.value.students && !force) return students.value
    const all = []
    for (let page = 1; page <= 20; page++) {
      const res = await studentApi.list({ page, size: 200, order_by: 'stu_id', order: 'desc' }, { silent: true })
      const pageData = res.data
      const items = pageData?.items || []
      all.push(...items)
      if (all.length >= (pageData?.total || 0) || items.length < 200) break
    }
    students.value = all
    loaded.value.students = true
    return students.value
  }

  function invalidate(key) {
    if (!key) {
      loaded.value = { classes: false, teachers: false, students: false }
      return
    }
    if (key in loaded.value) loaded.value[key] = false
  }

  function className(id) {
    return classes.value.find((c) => c.id === id)?.class_name || (id ? `班级 #${id}` : '—')
  }

  function teachersByTitle(title) {
    return teachers.value.filter((t) => t.title === title)
  }

  return {
    classes,
    teachers,
    students,
    loadClasses,
    loadTeachers,
    loadStudents,
    invalidate,
    className,
    teachersByTitle,
  }
})
