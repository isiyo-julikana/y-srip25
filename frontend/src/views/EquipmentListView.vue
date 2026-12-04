<script setup>
import { onMounted, ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { storeToRefs } from 'pinia'
import { useEquipmentStore } from '@/stores/equipment'
import { getLaboratories, writeOffEquipment } from '@/api/equipment'
import FilterInput from '@/components/FilterInput.vue'
import PaginationBar from '@/components/PaginationBar.vue'
import StatusBadge from '@/components/StatusBadge.vue'
import { useAuthStore } from '@/stores/auth'

const authStore = useAuthStore()
const isHead = computed(() => authStore.userRole === 'head')
const router = useRouter()
const store = useEquipmentStore()
const { items, total, loading, error, filters, sort, order, page, per_page } =
  storeToRefs(store)

const laboratories = ref([])
let searchTimer = null

const statusOptions = [
  { value: '', label: 'Все состояния' },
  { value: 'in_use', label: 'В работе' },
  { value: 'under_repair', label: 'В ремонте' },
  { value: 'written_off', label: 'Списано' },
]

const laboratoryOptions = computed(() => [
  { value: '', label: 'Все лаборатории' },
  ...laboratories.value.map((lab) => ({ value: lab.id, label: lab.name })),
])

onMounted(async () => {
  store.fetchEquipment()
  try {
    laboratories.value = await getLaboratories()
  } catch {
    // фильтр просто останется с «Все лаборатории»
  }
})

async function onSearchChange(value) {
  store.filters.q = value
  store.page = 1
  if (searchTimer) clearTimeout(searchTimer)
  searchTimer = setTimeout(() => store.fetchEquipment(), 300)
}

async function onStatusChange(value) {
  store.filters.status = value
  store.page = 1
  await store.fetchEquipment()
}

async function onLabChange(value) {
  store.filters.laboratory_id = value
  store.page = 1
  await store.fetchEquipment()
}

async function onPageChange(p) {
  store.page = p
  await store.fetchEquipment()
}

async function sortBy(field) {
  if (sort.value === field) {
    store.order = order.value === 'asc' ? 'desc' : 'asc'
  } else {
    store.sort = field
    store.order = 'asc'
  }
  store.page = 1
  await store.fetchEquipment()
}

function sortIcon(field) {
  if (sort.value !== field) return ''
  return order.value === 'asc' ? '↑' : '↓'
}

function goToDetail(item) {
  router.push({ name: 'equipment-detail', params: { id: item.id } })
}
function goToEdit(item) {
  router.push({ name: 'equipment-edit', params: { id: item.id } })
}
function goToCreate() {
  router.push({ name: 'equipment-create' })
}

async function onWriteOff(item) {
  if (!window.confirm(`Списать «${item.name}» (${item.inventory_number})?`)) return
  try {
    await writeOffEquipment(item.id, 'Списано через список')
    await store.fetchEquipment()
  } catch (e) {
    window.alert(e.message || 'Не удалось списать')
  }
}

function formatDate(iso) {
  if (!iso) return '—'
  const [y, m, d] = iso.split('-')
  return `${d}.${m}.${y}`
}
</script>

<template>
  <section class="equipment-list">
    <header class="equipment-list__header">
      <h1 class="equipment-list__title">Оборудование</h1>
      <button v-if="isHead" type="button" class="btn btn--primary" @click="goToCreate">
        + Добавить
      </button>
    </header>

    <div class="equipment-list__filters">
      <FilterInput
        :model-value="filters.q"
        label="Поиск"
        placeholder="Название или инв. № (от 3 символов)"
        :min-length="3"
        @update:model-value="onSearchChange"
      />
      <FilterInput
        :model-value="filters.status"
        type="select"
        label="Состояние"
        :options="statusOptions"
        @update:model-value="onStatusChange"
      />
      <FilterInput
        :model-value="filters.laboratory_id"
        type="select"
        label="Лаборатория"
        :options="laboratoryOptions"
        @update:model-value="onLabChange"
      />
    </div>

    <div v-if="loading" class="equipment-list__state">Загрузка…</div>
    <div v-else-if="error" class="equipment-list__state equipment-list__state--error">
      {{ error }}
    </div>
    <div v-else-if="items.length === 0" class="equipment-list__state">
      Ничего не найдено по заданным фильтрам.
    </div>
    <template v-else>
      <div class="equipment-list__table-wrap">
        <table class="table">
          <thead>
            <tr>
              <th
                :class="{ sortable: true, active: sort === 'inventory_number' }"
                @click="sortBy('inventory_number')"
              >
                Инв. № {{ sortIcon('inventory_number') }}
              </th>
              <th
                :class="{ sortable: true, active: sort === 'name' }"
                @click="sortBy('name')"
              >
                Наименование {{ sortIcon('name') }}
              </th>
              <th>Модель</th>
              <th>Лаборатория</th>
              <th
                :class="{ sortable: true, active: sort === 'commissioning_date' }"
                @click="sortBy('commissioning_date')"
              >
                Дата ввода {{ sortIcon('commissioning_date') }}
              </th>
              <th
                :class="{ sortable: true, active: sort === 'status' }"
                @click="sortBy('status')"
              >
                Состояние {{ sortIcon('status') }}
              </th>
              <th>Действия</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="item in items" :key="item.id">
              <td class="mono">{{ item.inventory_number }}</td>
              <td>{{ item.name }}</td>
              <td>{{ item.model || '—' }}</td>
              <td>{{ item.laboratory_name || '—' }}</td>
              <td>{{ formatDate(item.commissioning_date) }}</td>
              <td><StatusBadge :status="item.status" /></td>
              <td class="actions">
                <button type="button" class="link" @click="goToDetail(item)">Открыть</button>
                <template v-if="isHead">
                  <button type="button" class="link" @click="goToEdit(item)">Изменить</button>
                  <button
                    v-if="item.status !== 'written_off'"
                    type="button"
                    class="link link--danger"
                    @click="onWriteOff(item)"
                  >
                    Списать
                  </button>
                </template>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div class="equipment-list__footer">
        <p class="equipment-list__count">Всего записей: {{ total }}</p>
        <PaginationBar
          :page="page"
          :per-page="per_page"
          :total="total"
          @update:page="onPageChange"
        />
      </div>
    </template>
  </section>
</template>

<style scoped>
.equipment-list { display: flex; flex-direction: column; gap: 20px; min-width: 0;  }

.equipment-list__header {
  display: flex; align-items: center; justify-content: space-between;
  gap: 12px; flex-wrap: wrap;
}
.equipment-list__title { margin: 0; font-size: 22px; }
.equipment-list__filters { 
  display: flex; 
  gap: 12px; 
  flex-wrap: wrap; 
}
.equipment-list__filters > * { 
  flex: 1 1 200px; 
  min-width: 0; 
  max-width: 320px;
}
.equipment-list__filters > *:first-child { 
  flex: 2 1 56px; 
}

.equipment-list__state {
  padding: 40px; text-align: center; color: #6b7280;
  background: #ffffff; border: 1px dashed #d1d5db; border-radius: 8px;
}
.equipment-list__state--error { color: #b91c1c; border-color: #fecaca; background: #fef2f2; }

.equipment-list__table-wrap {
  overflow-x: auto; background: #ffffff;
  border: 1px solid #d1d5db; border-radius: 8px; min-width: 0;
}
.table { width: 100%; border-collapse: collapse; font-size: 14px; }
.table th, .table td { padding: 10px 12px; border-bottom: 1px solid #e5e7eb; text-align: left; }
.table th { background: #f3f4f6; font-weight: 600; color: #374151; user-select: none; }
.table tr:last-child td { border-bottom: none; }
.table tbody tr:hover { background: #f9fafb; }
.table th.sortable { cursor: pointer; }
.table th.sortable:hover { background: #e5e7eb; }
.table th.active { color: #2563eb; }

.mono { font-family: ui-monospace, monospace; }
.actions { display: flex; gap: 8px; flex-wrap: wrap; }

.link {
  border: none; background: none; color: #2563eb; cursor: pointer;
  padding: 0; font-size: 13px; text-decoration: underline;
}
.link:hover { color: #1d4ed8; }
.link--danger { color: #dc2626; }
.link--danger:hover { color: #b91c1c; }

.equipment-list__footer {
  display: flex; align-items: center; justify-content: space-between;
  gap: 12px; flex-wrap: wrap;
}
.equipment-list__count { margin: 0; font-size: 13px; color: #6b7280; }

.btn {
  padding: 8px 16px; border-radius: 6px; border: 1px solid #d1d5db;
  background: #ffffff; color: #111827; cursor: pointer; font-size: 14px;
}
.btn--primary { background: #2563eb; color: #ffffff; border-color: #2563eb; }
.btn--primary:hover { background: #1d4ed8; }

@media (max-width: 480px) {
  .equipment-list__header { 
    flex-direction: column; 
    align-items: flex-start; 
  }
  
  .equipment-list__filters { 
    flex-direction: column; 
    gap: 10px;
  }
  
  .equipment-list__filters > * { 
    flex: none; 
    width: 100%; 
    max-width: none;   
}
}</style>
