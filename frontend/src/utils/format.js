/** 零第三方依赖的通用格式化工具 */

export function fmtDate(v) {
  if (!v) return '—'
  if (typeof v === 'string') {
    const m = v.match(/^(\d{4}-\d{2}-\d{2})/)
    if (m) return m[1]
  }
  const d = new Date(v)
  if (Number.isNaN(d.getTime())) return '—'
  const y = d.getFullYear()
  const m = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  return `${y}-${m}-${day}`
}

export function fmtNum(v, digits = 0) {
  if (v === null || v === undefined || v === '') return '—'
  const n = Number(v)
  if (Number.isNaN(n)) return '—'
  return n.toLocaleString('zh-CN', {
    minimumFractionDigits: digits,
    maximumFractionDigits: digits,
  })
}

export function fmtMoney(v) {
  if (v === null || v === undefined || v === '') return '—'
  const n = Number(v)
  if (Number.isNaN(n)) return '—'
  return `${(n / 1000).toFixed(n % 1000 === 0 ? 0 : 1)}K`
}

export function pct(a, b) {
  return b ? Math.round((a / b) * 1000) / 10 : 0
}

export function one(v) {
  if (v === null || v === undefined || v === '') return '—'
  const n = Number(v)
  return Number.isNaN(n) ? '—' : n.toFixed(1)
}

export function stageOf(s) {
  const n = Number(s)
  if (n >= 90) return { label: '卓越', cls: 'chip-mint' }
  if (n >= 80) return { label: '优秀', cls: 'chip-cyan' }
  if (n >= 60) return { label: '及格', cls: 'chip-blue' }
  return { label: '待提升', cls: 'chip-danger' }
}

export function titleChip(t) {
  return { 班主任: 'chip-blue', 授课老师: 'chip-cyan', 助教: 'chip-violet' }[t] || 'chip-plain'
}

export function initials(name = '') {
  return String(name || '').trim().slice(0, 1) || '?'
}
