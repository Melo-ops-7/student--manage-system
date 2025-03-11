import { graphic } from 'echarts/core'

export const PALETTE = ['#2E74E6', '#31B8E6', '#8B7BF0', '#16B884', '#F0A13C', '#EF6A80']

export function area(color, top = 0.42) {
  return new graphic.LinearGradient(0, 0, 0, 1, [
    { offset: 0, color: hexA(color, top) },
    { offset: 1, color: hexA(color, 0) },
  ])
}

export function hexA(hex, a) {
  const h = hex.replace('#', '')
  const n = parseInt(h.length === 3 ? h.split('').map((c) => c + c).join('') : h, 16)
  return `rgba(${(n >> 16) & 255},${(n >> 8) & 255},${n & 255},${a})`
}

/** 班级名太长时折成两行："AI 应用开发 2603 班" → "AI 应用开发\n2603 班" */
export function splitLabel(name = '') {
  const parts = String(name).trim().split(/\s+/)
  if (parts.length > 2) return `${parts.slice(0, 2).join(' ')}\n${parts.slice(2).join(' ')}`
  return String(name)
}

export const tooltip = {
  backgroundColor: 'rgba(255,255,255,.98)',
  borderColor: '#e0e9f5',
  borderWidth: 1,
  padding: [10, 13],
  textStyle: { color: '#10203a', fontSize: 12 },
  extraCssText: 'border-radius: 12px; box-shadow: 0 14px 34px -14px rgba(12,32,66,.35);',
}

export const axis = {
  axisLine: { lineStyle: { color: '#dfe8f4' } },
  axisTick: { show: false },
  axisLabel: { color: '#6b7d95', fontSize: 11.5 },
  splitLine: { lineStyle: { color: '#eef3fa', type: 'dashed' } },
}

export const catAxis = {
  type: 'category',
  axisLine: { lineStyle: { color: '#dfe8f4' } },
  axisTick: { show: false },
  axisLabel: { color: '#6b7d95', fontSize: 11.5 },
}

export const valAxis = {
  type: 'value',
  axisLine: { show: false },
  axisTick: { show: false },
  axisLabel: { color: '#8b9bb0', fontSize: 11 },
  splitLine: { lineStyle: { color: '#eef3fa', type: 'dashed' } },
}
