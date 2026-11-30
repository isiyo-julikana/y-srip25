import { MATERIALS_SEED } from './mockData'

let materials = MATERIALS_SEED.map((item) => ({ ...item }))

function delay(ms = 250) {
  return new Promise((resolve) => setTimeout(resolve, ms))
}

/**
 * Получить список материалов с фильтрацией и пагинацией.
 *
 * @param {Object} params
 * @param {string}  [params.q]              поиск по наименованию
 * @param {boolean} [params.low_stock_only] только позиции ниже минимума (Ф-10)
 * @param {number}  [params.page=1]
 * @param {number}  [params.per_page=10]
 * @returns {Promise<{ items: Array, total: number, page: number, per_page: number }>}
 */
export async function getMaterials(params = {}) {
  const { q = '', low_stock_only = false, page = 1, per_page = 10 } = params

  await delay()

  let result = [...materials]

  const query = q.trim().toLowerCase()
  if (query.length >= 3) {
    result = result.filter((item) => item.name.toLowerCase().includes(query))
  }

  if (low_stock_only) {
    result = result.filter((item) => Number(item.current_stock) < Number(item.min_stock))
  }

  result.sort((a, b) => a.name.localeCompare(b.name, 'ru'))

  const total = result.length
  const start = (page - 1) * per_page
  const items = result.slice(start, start + per_page)

  return { items, total, page, per_page }
}

/**
 * Получить материал по id.
 */
export async function getMaterialById(id) {
  await delay()
  return materials.find((item) => item.id === Number(id)) ?? null
}

/**
 * Создать материал (только роль head — проверка ролей будет в ПР3).
 */
export async function createMaterial(payload) {
  await delay()
  const newItem = {
    id: materials.length ? Math.max(...materials.map((i) => i.id)) + 1 : 1,
    name: payload.name.trim(),
    unit: payload.unit,
    min_stock: Number(payload.min_stock) || 0,
    current_stock: 0,
  }
  materials.push(newItem)
  return newItem
}

/**
 * Обновить справочные сведения материала.
 * Текущий остаток напрямую не редактируется (ТЗ, Ф-07) — меняется только движением.
 */
export async function updateMaterial(id, payload) {
  await delay()
  const index = materials.findIndex((item) => item.id === Number(id))
  if (index === -1) {
    const error = new Error('Материал не найден')
    error.code = 'NOT_FOUND'
    throw error
  }
  materials[index] = {
    ...materials[index],
    name: payload.name.trim(),
    unit: payload.unit,
    min_stock: Number(payload.min_stock) || 0,
    // current_stock не меняем — см. Ф-07
  }
  return materials[index]
}
