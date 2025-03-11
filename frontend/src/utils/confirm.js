import { reactive } from 'vue'

export const confirmState = reactive({
  open: false,
  title: '确认操作',
  message: '',
  okText: '确认',
  danger: true,
  _resolve: null,
})

/** 返回 Promise<boolean> */
export function confirmDialog({ title = '确认操作', message = '', okText = '确认', danger = true } = {}) {
  Object.assign(confirmState, { open: true, title, message, okText, danger })
  return new Promise((resolve) => {
    confirmState._resolve = resolve
  })
}

export function settleConfirm(value) {
  confirmState.open = false
  const r = confirmState._resolve
  confirmState._resolve = null
  if (r) r(value)
}
