import { EQUIPMENT_SEED, LABORATORIES } from './mockData'

// Рабочая копия — чтобы создание/редактирование/удаление не портили исходный массив.
let equipment = EQUIPMENT_SEED.map((item) => ({ ...item }))

// Имитация задержки сети, чтобы компоненты сразу писались «как с сервером».
function delay(ms = 250) {
  return new Promise((resolve) => setTimeout(resolve, ms))
}

/**
 * Получить список оборудования с фильтрацией, сортировкой и пагинацией.
 *
 * @param {Object} params
 * @param {string} [params.q]             поиск по name или inventory_number (мин. 3 символа)
 * @param {string} [params.status]        in_use | under_repair | written_off
 * @param {number} [params.laboratory_id]
 * @param {string} [params.sort]          поле сортировки: inventory_number | name | commissioning_date | status
 * @param {string} [params.order]         asc | desc (по умолчанию asc)
 * @param {number} [params.page=1]
 * @param {number} [params.per_page=10]
 * @returns {Promise<{ items: Array, total: number, page: number, per_page: number }>}
 */

export async function getEquipment(params = {}) {
  const {
    q = '',
    status = '',
    laboratory_id = null,
    sort = 'inventory_number',
    order = 'asc',
    page = 1,
    per_page = 10,
  } = params

  await delay()

  let result = [...equipment]

  // Поиск: только с 3 символов (требование Ф-03, п. 4.3.1 ТЗ)
  const query = q.trim().toLowerCase()
  if (query.length >= 3) {
    result = result.filter(
      (item) =>
        item.name.toLowerCase().includes(query) ||
        item.inventory_number.toLowerCase().includes(query),
    )
  }

  // Фильтры
  if (status) {
    result = result.filter((item) => item.status === status)
  }
  if (laboratory_id != null) {
    result = result.filter((item) => item.laboratory_id === Number(laboratory_id))
  }

  // Сортировка
  const direction = order === 'desc' ? -1 : 1
  result.sort((a, b) => {
    const va = a[sort]
    const vb = b[sort]
    if (va == null) return 1
    if (vb == null) return -1
    if (typeof va === 'number' && typeof vb === 'number') return (va - vb) * direction
    return String(va).localeCompare(String(vb), 'ru') * direction
  })

  const total = result.length
  const start = (page - 1) * per_page
  const items = result.slice(start, start + per_page)

  return { items, total, page, per_page }
}

/**
 * Получить одну единицу оборудования по id.
 * Возвращает null, если не найдено (компонент сам решает показать 404).
 */
export async function getEquipmentById(id) {
  await delay()
  return equipment.find((item) => item.id === Number(id)) ?? null
}

/**
 * Проверить уникальность инвентарного номера.
 * excludeId — id записи, которую редактируем (при создании — null).
 */
export async function isInventoryNumberUnique(inventoryNumber, excludeId = null) {
  await delay(150)
  const normalized = inventoryNumber.trim().toLowerCase()
  return !equipment.some(
    (item) =>
      item.inventory_number.toLowerCase() === normalized &&
      item.id !== Number(excludeId),
  )
}

/**
 * Создать единицу оборудования.
 * Бросает ошибку с кодом DUPLICATE_INVENTORY_NUMBER при дубле инв. номера.
 */
export async function createEquipment(payload) {
  await delay()

  const unique = await isInventoryNumberUnique(payload.inventory_number)
  if (!unique) {
    const error = new Error('Инвентарный номер уже существует')
    error.code = 'DUPLICATE_INVENTORY_NUMBER'
    error.field = 'inventory_number'
    throw error
  }

  const laboratory = LABORATORIES.find((lab) => lab.id === Number(payload.laboratory_id))
  const newItem = {
    id: equipment.length ? Math.max(...equipment.map((i) => i.id)) + 1 : 1,
    inventory_number: payload.inventory_number.trim(),
    name: payload.name.trim(),
    model: payload.model?.trim() || '',
    laboratory_id: Number(payload.laboratory_id),
    laboratory_name: laboratory?.name ?? '',
    commissioning_date: payload.commissioning_date,
    status: payload.status || 'in_use',
    note: payload.note?.trim() || '',
  }
  equipment.push(newItem)
  return newItem
}

/**
 * Обновить единицу оборудования.
 * Инвентарный номер, по ТЗ (Ф-02), не редактируется — игнорируем поле.
 */
export async function updateEquipment(id, payload) {
  await delay()

  const index = equipment.findIndex((item) => item.id === Number(id))
  if (index === -1) {
    const error = new Error('Оборудование не найдено')
    error.code = 'NOT_FOUND'
    throw error
  }

  const laboratory = LABORATORIES.find((lab) => lab.id === Number(payload.laboratory_id))
  equipment[index] = {
    ...equipment[index],
    name: payload.name.trim(),
    model: payload.model?.trim() || '',
    laboratory_id: Number(payload.laboratory_id),
    laboratory_name: laboratory?.name ?? equipment[index].laboratory_name,
    commissioning_date: payload.commissioning_date,
    status: payload.status || equipment[index].status,
    note: payload.note?.trim() || '',
    // inventory_number не меняем — см. ТЗ Ф-02
  }
  return equipment[index]
}

/**
 * Списать оборудование (перевод в статус written_off).
 * Отдельная функция, потому что это отдельная операция по ТЗ (Ф-04).
 */
export async function writeOffEquipment(id, reason = '') {
  await delay()
  const item = equipment.find((e) => e.id === Number(id))
  if (!item) {
    const error = new Error('Оборудование не найдено')
    error.code = 'NOT_FOUND'
    throw error
  }
  item.status = 'written_off'
  item.note = reason || item.note
  return item
}

/**
 * Справочник лабораторий (для выпадающих списков в формах).
 */
export async function getLaboratories() {
  await delay(100)
  return LABORATORIES.map((lab) => ({ ...lab }))
}
