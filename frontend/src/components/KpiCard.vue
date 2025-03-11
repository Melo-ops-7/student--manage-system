<template>
  <div class="kpi panel panel-hover" :class="'tone-' + tone">
    <div class="kpi-top">
      <div class="kpi-ic"><Icon :name="icon" :size="17" /></div>
      <span class="kpi-label">{{ label }}</span>
      <span v-if="badge" class="chip" :class="badgeClass">{{ badge }}</span>
    </div>

    <div class="kpi-val">
      <span class="num">{{ shown }}</span>
      <span v-if="suffix" class="suffix">{{ suffix }}</span>
    </div>

    <div class="kpi-foot">
      <span v-if="hint" class="hint">{{ hint }}</span>
      <svg v-if="spark && spark.length > 1" class="spark" viewBox="0 0 100 28" preserveAspectRatio="none">
        <defs>
          <linearGradient :id="gid" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" :stop-color="color" stop-opacity="0.35" />
            <stop offset="100%" :stop-color="color" stop-opacity="0" />
          </linearGradient>
        </defs>
        <path :d="areaPath" :fill="`url(#${gid})`" />
        <path :d="linePath" fill="none" :stroke="color" stroke-width="1.6" stroke-linecap="round" />
      </svg>
    </div>
  </div>
</template>

<script setup>
import { computed, toRef } from 'vue'
import Icon from './Icon.vue'
import { useCountUp } from '@/composables/useCountUp'

const props = defineProps({
  label: String,
  value: { type: [Number, String], default: 0 },
  suffix: String,
  digits: { type: Number, default: 0 },
  icon: { type: String, default: 'spark' },
  tone: { type: String, default: 'blue' },
  hint: String,
  badge: String,
  badgeClass: { type: String, default: 'chip-plain' },
  spark: { type: Array, default: () => [] },
})

const gid = `sk-${Math.random().toString(36).slice(2, 8)}`
const raw = useCountUp(toRef(props, 'value'))
const shown = computed(() =>
  Number(raw.value).toLocaleString('zh-CN', {
    minimumFractionDigits: props.digits,
    maximumFractionDigits: props.digits,
  })
)

const colors = { blue: '#31B8E6', cyan: '#31B8E6', violet: '#8B7BF0', mint: '#16B884', warn: '#F0A13C' }
const color = computed(() => colors[props.tone] || '#31B8E6')

const pts = computed(() => {
  const d = props.spark || []
  if (d.length < 2) return []
  const max = Math.max(...d)
  const min = Math.min(...d)
  const span = max - min
  // 数值全相同时画一条居中的直线，避免出现假的"斜线趋势"
  if (span === 0) return d.map((v, i) => [(i / (d.length - 1)) * 100, 15])
  return d.map((v, i) => [(i / (d.length - 1)) * 100, 26 - ((v - min) / span) * 22])
})

const linePath = computed(() => (pts.value.length ? 'M' + pts.value.map((p) => p.map((n) => n.toFixed(2)).join(' ')).join(' L') : ''))
const areaPath = computed(() => (pts.value.length ? `${linePath.value} L100 28 L0 28 Z` : ''))
</script>

<style scoped>
.kpi {
  padding: 18px 18px 14px;
  overflow: hidden;
  min-height: 132px;
}
.kpi::before {
  content: '';
  position: absolute;
  left: 0;
  top: 0;
  bottom: 0;
  width: 3px;
  border-radius: 2px;
  background: var(--grad-btn);
  opacity: 0.85;
}
.tone-violet::before {
  background: linear-gradient(90deg, var(--violet), transparent);
}
.tone-mint::before {
  background: linear-gradient(90deg, var(--mint), transparent);
}
.tone-warn::before {
  background: linear-gradient(90deg, var(--warn), transparent);
}
.kpi-top {
  display: flex;
  align-items: center;
  gap: 9px;
  position: relative;
  z-index: 1;
}
.kpi-ic {
  width: 30px;
  height: 30px;
  display: grid;
  place-items: center;
  border-radius: 9px;
  background: #eef4fe;
  border: 1px solid #dbe8fa;
  color: var(--brand);
}
.tone-violet .kpi-ic {
  background: #f1effe;
  border-color: #e0dbfb;
  color: var(--violet);
}
.tone-mint .kpi-ic {
  background: #e8f9f2;
  border-color: #c9efe1;
  color: var(--mint);
}
.tone-warn .kpi-ic {
  background: #fdf4e6;
  border-color: #f5e2c1;
  color: var(--warn);
}
.kpi-label {
  font-size: 12.5px;
  color: var(--muted);
  letter-spacing: 0.04em;
}
.kpi-top .chip {
  margin-left: auto;
  height: 20px;
  font-size: 10.5px;
}
.kpi-val {
  display: flex;
  align-items: baseline;
  gap: 6px;
  margin-top: 12px;
  position: relative;
  z-index: 1;
}
.kpi-val .num {
  font-size: 32px;
  font-weight: 700;
  line-height: 1.05;
  letter-spacing: -0.02em;
  background: linear-gradient(160deg, #10203a 10%, #2e74e6 100%);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
}
.suffix {
  font-size: 13px;
  color: var(--muted);
}
.kpi-foot {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 12px;
  margin-top: 8px;
}
.hint {
  font-size: 11.5px;
  color: var(--dim);
  position: relative;
  z-index: 1;
}
.spark {
  width: 88px;
  height: 26px;
  flex-shrink: 0;
  opacity: 0.9;
}
</style>
