<template>
  <svg
    :width="size"
    :height="size"
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    :stroke-width="stroke"
    stroke-linecap="round"
    stroke-linejoin="round"
    aria-hidden="true"
  >
    <path v-for="(d, i) in paths" :key="i" :d="d" />
    <circle v-for="(c, i) in circles" :key="'c' + i" :cx="c[0]" :cy="c[1]" :r="c[2]" />
  </svg>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  name: { type: String, required: true },
  size: { type: [Number, String], default: 18 },
  stroke: { type: [Number, String], default: 1.6 },
})

// 18 个线性图标，统一 24 网格
const SET = {
  home: ['M3 10.5 12 3l9 7.5', 'M5.5 9.5V20a1 1 0 0 0 1 1H10v-6h4v6h3.5a1 1 0 0 0 1-1V9.5'],
  gauge: ['M12 14.5 16 9', 'M3.5 18a10 10 0 1 1 17 0', 'M12 18h.01'],
  users: [
    'M16 20v-1.6a4 4 0 0 0-4-4H6.5a4 4 0 0 0-4 4V20',
    'M9.25 10.4a3.4 3.4 0 1 0 0-6.8 3.4 3.4 0 0 0 0 6.8',
    'M21.5 20v-1.6a4 4 0 0 0-3-3.85',
    'M15.5 3.7a3.4 3.4 0 0 1 0 6.6',
  ],
  layers: ['M12 3 3 7.5l9 4.5 9-4.5L12 3Z', 'm3 12.2 9 4.5 9-4.5', 'm3 16.9 9 4.5 9-4.5'],
  chart: ['M4 20V10', 'M10 20V4', 'M16 20v-7', 'M22 20H2'],
  briefcase: ['M4 8h16a1 1 0 0 1 1 1v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V9a1 1 0 0 1 1-1Z', 'M9 8V6a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2v2', 'M3 13h18'],
  badge: ['M12 3 4.5 6v6c0 4.2 3 7.4 7.5 9 4.5-1.6 7.5-4.8 7.5-9V6L12 3Z', 'm8.8 11.8 2.2 2.2 4.2-4.4'],
  activity: ['M3 12h4l2.5-7 5 14 2.5-7h4'],
  search: ['M11 19a8 8 0 1 0 0-16 8 8 0 0 0 0 16Z', 'm21 21-4.3-4.3'],
  plus: ['M12 5v14', 'M5 12h14'],
  edit: ['M12 20h9', 'M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5Z'],
  trash: ['M3 6h18', 'M8 6V4h8v2', 'M19 6l-1 14H6L5 6', 'M10 11v5', 'M14 11v5'],
  close: ['M18 6 6 18', 'm6 6 12 12'],
  arrow: ['M5 12h14', 'm13 6 6 6-6 6'],
  check: ['m20 6-11 11-5-5'],
  alert: ['M12 3 2.5 20h19L12 3Z', 'M12 9v5', 'M12 17h.01'],
  refresh: ['M21 12a9 9 0 1 1-3-6.7', 'M21 4v5h-5'],
  download: ['M12 3v12', 'm7 10 5 5 5-5', 'M4 21h16'],
  calendar: ['M4 6h16a1 1 0 0 1 1 1v13a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1Z', 'M8 3v4', 'M16 3v4', 'M3 11h18'],
  bolt: ['m13 2-9 12h6l-1 8 9-12h-6l1-8Z'],
  target: ['M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18Z', 'M12 16.5a4.5 4.5 0 1 0 0-9 4.5 4.5 0 0 0 0 9Z', 'M12 13a1 1 0 1 0 0-2 1 1 0 0 0 0 2Z'],
  building: ['M5 21V4a1 1 0 0 1 1-1h7a1 1 0 0 1 1 1v17', 'M14 9h4a1 1 0 0 1 1 1v11', 'M3 21h18', 'M8 7h3', 'M8 11h3', 'M8 15h3'],
  mail: ['M3 6h18a1 1 0 0 1 1 1v10a1 1 0 0 1-1 1H3a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1Z', 'm3 7 9 6 9-6'],
  phone: ['M6.5 3h3l1.5 4.5-2 1.5a12 12 0 0 0 6 6l1.5-2L21 14.5v3A2.5 2.5 0 0 1 18.5 20C10 20 4 14 4 5.5A2.5 2.5 0 0 1 6.5 3Z'],
  filter: ['M4 5h16', 'M7 12h10', 'M10 19h4'],
  spark: ['M12 3v3', 'M12 18v3', 'M3 12h3', 'M18 12h3', 'm5.6 5.6 2.1 2.1', 'm16.3 16.3 2.1 2.1', 'm18.4 5.6-2.1 2.1', 'm7.7 16.3-2.1 2.1'],
  clock: ['M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18Z', 'M12 7v5l3 2'],
  menu: ['M4 7h16', 'M4 12h16', 'M4 17h16'],
  chevron: ['m9 6 6 6-6 6'],
  grid: ['M4 4h6v6H4z', 'M14 4h6v6h-6z', 'M4 14h6v6H4z', 'M14 14h6v6h-6z'],
  user: ['M20 21v-1.8a5 5 0 0 0-5-5H9a5 5 0 0 0-5 5V21', 'M12 11.5a4.2 4.2 0 1 0 0-8.4 4.2 4.2 0 0 0 0 8.4'],
  lock: ['M5 11h14a1 1 0 0 1 1 1v8a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1v-8a1 1 0 0 1 1-1Z', 'M8 11V7.6a4 4 0 0 1 8 0V11', 'M12 15.6v2.4'],
  eye: ['M2 12s3.7-6.4 10-6.4S22 12 22 12s-3.7 6.4-10 6.4S2 12 2 12Z', 'M12 15a3 3 0 1 0 0-6 3 3 0 0 0 0 6'],
  eyeOff: ['M3 3.2 21 21', 'M10.7 6.2A9.6 9.6 0 0 1 12 6.1c6.3 0 10 5.9 10 5.9a17.8 17.8 0 0 1-3.4 4', 'M6.4 7.7A17.5 17.5 0 0 0 2 12s3.7 6.4 10 6.4a9.6 9.6 0 0 0 4.1-.9', 'M9.9 9.9a3 3 0 0 0 4.2 4.2'],
  logout: ['M15.5 17.2 20.5 12l-5-5.2', 'M20.5 12H9.5', 'M12 4H6.5A2.5 2.5 0 0 0 4 6.5v11A2.5 2.5 0 0 0 6.5 20H12'],
}

const paths = computed(() => SET[props.name] || SET.spark)
const circles = computed(() => [])
</script>
