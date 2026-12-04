import { apiClient } from './client'

// Получить список с фильтрами, сортировкой и пагинацией
export async function getEquipment(params = {}) {
  const query = new URLSearchParams()
  Object.entries(params).forEach(([key, value]) => {
    if (value !== null && value !== undefined && value !== '') {
      query.append(key, value)
    }
  })
  return await apiClient(`/equipment?${query.toString()}`)
}

// Получить одну единицу оборудования по ID
export async function getEquipmentById(id) {
  return await apiClient(`/equipment/${id}`)
}

// Создать новое оборудование (доступно только head)
export async function createEquipment(payload) {
  return await apiClient('/equipment', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}

// Обновить оборудование (доступно только head)
export async function updateEquipment(id, payload) {
  return await apiClient(`/equipment/${id}`, {
    method: 'PUT',
    body: JSON.stringify(payload),
  })
}

// Списать оборудование (изменить статус)
export async function writeOffEquipment(id, reason = '') {
  // Мы используем PATCH и передаем query-параметр status (как реализовано в бэкенде)
  return await apiClient(`/equipment/${id}/status?status=written_off`, {
    method: 'PATCH',
  })
}

// Получить справочник лабораторий для выпадающих списков
export async function getLaboratories() {
  return await apiClient('/laboratories')
}
