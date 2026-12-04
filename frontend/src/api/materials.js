import { apiClient } from './client'

// Получить список материалов
export async function getMaterials(params = {}) {
  const query = new URLSearchParams()
  Object.entries(params).forEach(([key, value]) => {
    if (value !== null && value !== undefined && value !== '') {
      query.append(key, value)
    }
  })
  return await apiClient(`/materials?${query.toString()}`)
}

// Получить материал по ID
export async function getMaterialById(id) {
  return await apiClient(`/materials/${id}`)
}

// Создать новый материал (только head)
export async function createMaterial(payload) {
  return await apiClient('/materials', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}

// Зарегистрировать движение (поступление/расход)
export async function registerMaterialTransaction(id, payload) {
  // payload должен содержать: { type: 'income' | 'outcome', quantity: number, date: 'YYYY-MM-DD', note: string }
  return await apiClient(`/materials/${id}/transactions`, {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}
