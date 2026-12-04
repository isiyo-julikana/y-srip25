import { apiClient } from './client'

// Получить список заявок (лаборант увидит только свои, head — все)
export async function getRequests(params = {}) {
  const query = new URLSearchParams()
  Object.entries(params).forEach(([key, value]) => {
    if (value !== null && value !== undefined && value !== '') {
      query.append(key, value)
    }
  })
  return await apiClient(`/requests?${query.toString()}`)
}

// Создать заявку на использование оборудования
export async function createRequest(payload) {
  return await apiClient('/requests', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}

// Одобрить заявку (доступно только head, с проверкой пересечений на бэкенде)
export async function approveRequest(id) {
  return await apiClient(`/requests/${id}/approve`, {
    method: 'PATCH',
  })
}

// Отклонить заявку
export async function rejectRequest(id, reason) {
  return await apiClient(`/requests/${id}/reject`, {
    method: 'PATCH',
    body: JSON.stringify({ reason }),
  })
}
