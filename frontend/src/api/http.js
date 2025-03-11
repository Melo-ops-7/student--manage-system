import axios from 'axios'
import { toast } from '@/utils/toast'

const TOKEN_KEY = 'sms-jwt-token'
const USER_KEY = 'sms-jwt-user'

export function readStoredToken() {
  return localStorage.getItem(TOKEN_KEY) || sessionStorage.getItem(TOKEN_KEY) || ''
}

export function readStoredUser() {
  const raw = localStorage.getItem(USER_KEY) || sessionStorage.getItem(USER_KEY)
  if (!raw) return null
  try {
    return JSON.parse(raw)
  } catch {
    return null
  }
}

export function saveAuthStorage(token, user, remember = true) {
  clearAuthStorage()
  const store = remember ? localStorage : sessionStorage
  store.setItem(TOKEN_KEY, token)
  store.setItem(USER_KEY, JSON.stringify(user))
}

export function clearAuthStorage() {
  localStorage.removeItem(TOKEN_KEY)
  localStorage.removeItem(USER_KEY)
  sessionStorage.removeItem(TOKEN_KEY)
  sessionStorage.removeItem(USER_KEY)
}

let unauthorizedHandler = null
export function setUnauthorizedHandler(fn) {
  unauthorizedHandler = fn
}

const http = axios.create({
  baseURL: '/api',
  timeout: 20000,
  headers: { 'Content-Type': 'application/json' },
})

http.interceptors.request.use((config) => {
  const token = readStoredToken()
  if (token) {
    config.headers = config.headers || {}
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

export function readableError(payload, fallback = '请求失败') {
  if (!payload) return fallback
  if (typeof payload === 'string') return payload
  if (typeof payload.message === 'string' && payload.message) return payload.message
  const detail = payload.detail
  if (typeof detail === 'string' && detail) return detail
  if (Array.isArray(detail)) {
    return detail
      .map((it) => {
        const field = Array.isArray(it.loc) ? it.loc.slice(1).join('.') : ''
        const msg = it.msg || '参数不合法'
        return field ? `${field}: ${msg}` : msg
      })
      .join('；')
  }
  return fallback
}

http.interceptors.response.use(
  (res) => res.data,
  (error) => {
    const silent = error.config?.silent === true
    const skipAuthRedirect = error.config?.skipAuthRedirect === true
    let message = '请求失败'

    if (!error.response) {
      message =
        error.code === 'ECONNABORTED'
          ? '请求超时，请稍后重试'
          : '无法连接到后端服务，请确认 API 已在 8000 端口启动'
    } else {
      const { status, data } = error.response
      const detail = readableError(data, '')
      if (status === 401) {
        message = detail || '登录已失效，请重新登录'
        if (!skipAuthRedirect && typeof unauthorizedHandler === 'function') {
          unauthorizedHandler()
        }
      } else if (status === 404) {
        message = detail || '数据不存在'
      } else if (status === 409) {
        message = detail || '数据冲突，操作被拒绝'
      } else if (status === 422) {
        message = detail || '参数校验失败'
      } else if (status === 500) {
        message = detail || '服务内部错误，请查看后端日志'
      } else {
        message = detail || `请求失败（${status}）`
      }
    }

    if (!silent) toast.err(message)
    error.readableMessage = message
    return Promise.reject(error)
  }
)

export default http
