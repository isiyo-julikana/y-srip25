const API_BASE_URL = 'http://localhost:8000/api/v1'

export async function apiClient(endpoint, options = {}) {
  const token = localStorage.getItem('token')
  
  const headers = {
    ...options.headers,
  }

  if (options.body && !(options.body instanceof FormData)) {
    headers['Content-Type'] = 'application/json'
  }

  if (token) {
    headers['Authorization'] = `Bearer ${token}`
  }

  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    ...options,
    headers,
  })

  if (response.status === 401) {
    localStorage.removeItem('token')
  }

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}))
    throw new Error(errorData.detail || 'Произошла ошибка при запросе к серверу')
  }

  if (response.status === 204) return null
  return response.json()
}
