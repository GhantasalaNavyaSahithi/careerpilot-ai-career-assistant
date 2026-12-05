import api from './api'

export const authService = {
  register: (data) => api.post('/auth/register', data).then((r) => r.data),
  login: (data) => api.post('/auth/login', data).then((r) => r.data),
  me: () => api.get('/auth/me').then((r) => r.data),
}

export const profileService = {
  get: () => api.get('/users/me').then((r) => r.data),
  update: (data) => api.put('/users/me', data).then((r) => r.data),
}

export const resumeService = {
  upload: (file) => {
    const form = new FormData()
    form.append('file', file)
    return api.post('/resumes', form).then((r) => r.data)
  },
  latest: () => api.get('/resumes/latest').then((r) => r.data),
  confirm: (id, data) => api.put(`/resumes/${id}/confirm`, data).then((r) => r.data),
}

export const jobService = {
  search: (params) =>
    api.get('/jobs', { params, paramsSerializer: { indexes: null } }).then((r) => r.data),
  create: (data) => api.post('/jobs', data).then((r) => r.data),
  toggleSave: (id) => api.post(`/jobs/${id}/save`).then((r) => r.data),
}

export const recommendationService = {
  list: (params) => api.get('/recommendations', { params }).then((r) => r.data),
}

export const assistantService = {
  chat: (message, sessionId) =>
    api.post('/assistant/chat', { message, session_id: sessionId ?? null }).then((r) => r.data),
}
