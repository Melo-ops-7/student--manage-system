import { ref, watch, onUnmounted } from 'vue'

/** 数字滚动 */
export function useCountUp(source, duration = 1100) {
  const display = ref(0)
  let raf = 0

  const run = (to) => {
    cancelAnimationFrame(raf)
    const from = display.value
    const target = Number(to) || 0
    const t0 = performance.now()
    const tick = (now) => {
      const p = Math.min(1, (now - t0) / duration)
      const e = 1 - Math.pow(1 - p, 3)
      display.value = from + (target - from) * e
      if (p < 1) raf = requestAnimationFrame(tick)
      else display.value = target
    }
    raf = requestAnimationFrame(tick)
  }

  watch(source, (v) => run(v), { immediate: true })
  onUnmounted(() => cancelAnimationFrame(raf))
  return display
}
