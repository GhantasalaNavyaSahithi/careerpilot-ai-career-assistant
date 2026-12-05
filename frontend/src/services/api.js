import axios from 'axios'

export const TOKEN_KEY = 'careerpilot_token'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000/api',
  timeout: 60000,
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem(TOKEN_KEY)
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

api.interceptors.response.use(
  (res) => res,
  (err) => {
    const url = err.config?.url || ''
    if (err.response?.status === 401 && !url.includes('/auth/')) {
      localStorage.removeItem(TOKEN_KEY)
      window.dispatchEvent(new Event('careerpilot:logout'))
    }
    return Promise.reject(err)
  }
)

/** Turn any axios/FastAPI error into a readable message. */
export function errorMessage(err) {
  if (!err.response) return 'Cannot reach the server. Check that the backend is running.'
  const detail = err.response.data?.detail
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail)) return detail.map((d) => d.msg).join('. ')
  return 'Something went wrong. Please try again.'
}

export default api
