import http from './http'

/** 过滤空字符串 / null / undefined 查询参数 */
function cleanParams(params = {}) {
  const out = {}
  for (const [k, v] of Object.entries(params)) {
    if (v !== '' && v !== null && v !== undefined) out[k] = v
  }
  return out
}

export const healthApi = {
  check: (opts = {}) => http.get('/health', { silent: true, skipAuthRedirect: true, ...opts }),
}

export const authApi = {
  login: (payload) => http.post('/auth/login', payload, { silent: true, skipAuthRedirect: true }),
  me: (opts = {}) => http.get('/auth/me', opts),
  logout: () => http.post('/auth/logout', null, { silent: true }),
}

export const teacherApi = {
  list: (params = {}, opts = {}) => http.get('/teachers', { params: cleanParams(params), ...opts }),
  get: (id, opts = {}) => http.get(`/teachers/${id}`, opts),
  create: (data) => http.post('/teachers', data),
  update: (id, data) => http.put(`/teachers/${id}`, data),
  remove: (id) => http.delete(`/teachers/${id}`),
}

export const classApi = {
  list: (params = {}, opts = {}) => http.get('/classes', { params: cleanParams(params), ...opts }),
  get: (id, opts = {}) => http.get(`/classes/${id}`, opts),
  create: (data) => http.post('/classes', data),
  update: (id, data) => http.put(`/classes/${id}`, data),
  remove: (id) => http.delete(`/classes/${id}`),
}

export const studentApi = {
  list: (params = {}, opts = {}) => http.get('/students', { params: cleanParams(params), ...opts }),
  get: (id, opts = {}) => http.get(`/students/${id}`, opts),
  create: (data) => http.post('/students', data),
  update: (id, data) => http.put(`/students/${id}`, data),
  remove: (id) => http.delete(`/students/${id}`),
}

export const scoreApi = {
  list: (params = {}, opts = {}) => http.get('/scores', { params: cleanParams(params), ...opts }),
  create: (data) => http.post('/scores', data),
  update: (id, score) => http.put(`/scores/${id}`, { score }),
  remove: (id) => http.delete(`/scores/${id}`),
}

export const employmentApi = {
  list: (params = {}, opts = {}) => http.get('/employments', { params: cleanParams(params), ...opts }),
  byClass: (params = {}, opts = {}) => http.get('/employments/by-class', { params: cleanParams(params), ...opts }),
  create: (data) => http.post('/employments', data),
  update: (stuId, data) => http.put(`/employments/${stuId}`, data),
  remove: (stuId) => http.delete(`/employments/${stuId}`),
}

export const statsApi = {
  overview: (opts = {}) => http.get('/statistics/overview', opts),
  over30: (params = {}, opts = {}) => http.get('/statistics/students/over-30', { params: cleanParams(params), ...opts }),
  classHeadcount: (params = {}, opts = {}) => http.get('/statistics/classes/headcount', { params: cleanParams(params), ...opts }),
  above80: (params = {}, opts = {}) => http.get('/statistics/scores/above-80', { params: cleanParams(params), ...opts }),
  repeatedFails: (params = {}, opts = {}) => http.get('/statistics/scores/repeated-fails', { params: cleanParams(params), ...opts }),
  classAvg: (params = {}, opts = {}) => http.get('/statistics/scores/class-avg', { params: cleanParams(params), ...opts }),
  topSalary: (params = {}, opts = {}) => http.get('/statistics/employments/top-salary', { params: cleanParams(params), ...opts }),
  duration: (params = {}, opts = {}) => http.get('/statistics/employments/duration', { params: cleanParams(params), ...opts }),
  classDurationAvg: (params = {}, opts = {}) => http.get('/statistics/employments/class-duration-avg', { params: cleanParams(params), ...opts }),
}
