import { reactive } from 'vue'

/** 极简全局提示 */
export const toastState = reactive({ items: [] })
let seed = 0

export function toast(message, type = 'info', duration = 2600) {
  if (!message) return
  const id = ++seed
  toastState.items.push({ id, message: String(message), type })
  setTimeout(() => {
    const i = toastState.items.findIndex((t) => t.id === id)
    if (i > -1) toastState.items.splice(i, 1)
  }, duration)
}

toast.ok = (m) => toast(m, 'ok')
toast.err = (m) => toast(m, 'err', 3600)
toast.info = (m) => toast(m, 'info')
