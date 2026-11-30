<script setup>
import { ref, onMounted } from 'vue'
import { getMaterials } from '@/api/materials'
import FilterInput from '@/components/FilterInput.vue'
import PaginationBar from '@/components/PaginationBar.vue'
import StatusBadge from '@/components/StatusBadge.vue'

const items = ref([])
const total = ref(0)
const loading = ref(false)
const error = ref(null)

const filters = ref({ q: '', low_stock_only: false, page: 1, per_page: 10 })
let searchTimer = null

async function load() {
  loading.value = true
  error.value = null
  try {
    const result = await getMaterials({
      q: filters.value.q,
      low_stock_only: filters.value.low_stock_only,
      page: filters.value.page,
      per_page: filters.value.per_page,
    })
    items.value = result.items
    total.value = result.total
  } catch (e) {
    error.value = e.message || 'Не удалось загрузить материалы'
  } finally {
    loading.value = false
  }
}

onMounted(load)

function onSearch(value) {
  filters.value.q = value
  filters.value.page = 1
  if (searchTimer) clearTimeout(searchTimer)
  searchTimer = setTimeout(load, 300)
}

function onLowStockToggle() {
  filters.value.page = 1
  load()
}

function onPageChange(p) {
  filters.value.page = p
  load()
}

function isLowStock(item) {
  return Number(item.current_stock) < Number(item.min_stock)
}
</script>

<template>
  <section class="materials-list">
    <header class="materials-list__header">
      <h1 class="materials-list__title">Материалы</h1>
    </header>

    <div class="materials-list__filters">
      <FilterInput
        :model-value="filters.q"
        label="Поиск по наименованию"
        placeholder="Например, Спирт (от 3 символов)"
        :min-length="3"
        @update:model-value="onSearch"
      />
      <label class="checkbox">
        <input
          v-model="filters.low_stock_only"
          type="checkbox"
          @change="onLowStockToggle"
        />
        Только ниже минимума
      </label>
    </div>

    <div v-if="loading" class="state">Загрузка…</div>
    <div v-else-if="error" class="state state--error">{{ error }}</div>
    <div v-else-if="items.length === 0" class="state">
      Ничего не найдено по заданным фильтрам.
    </div>
    <template v-else>
      <div class="materials-list__table-wrap">
        <table class="table">
          <thead>
            <tr>
              <th>Наименование</th>
              <th>Ед. изм.</th>
              <th class="num">Остаток</th>
              <th class="num">Минимальный остаток</th>
              <th>Состояние</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="item in items" :key="item.id" :class="{ 'row-danger': isLowStock(item) }">
              <td>{{ item.name }}</td>
              <td>{{ item.unit }}</td>
              <td class="num">{{ item.current_stock }}</td>
              <td class="num">{{ item.min_stock }}</td>
              <td>
                <StatusBadge :status="isLowStock(item) ? 'low_stock' : 'normal'" />
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div class="materials-list__footer">
        <p class="materials-list__count">Всего записей: {{ total }}</p>
        <PaginationBar
          :page="filters.page"
          :per-page="filters.per_page"
          :total="total"
          @update:page="onPageChange"
        />
      </div>
    </template>
  </section>
</template>

<style scoped>
.materials-list { display: flex; flex-direction: column; gap: 20px; }
.materials-list__header { display: flex; align-items: center; justify-content: space-between; }
.materials-list__title { margin: 0; font-size: 22px; }
.materials-list__filters { display: flex; gap: 16px; flex-wrap: wrap; align-items: flex-end; }

.checkbox {
  display: flex; align-items: center; gap: 6px;
  font-size: 14px; padding: 8px 0; cursor: pointer;
}

.state {
  padding: 40px; text-align: center; color: #6b7280;
  background: #ffffff; border: 1px dashed #d1d5db; border-radius: 8px;
}
.state--error { color: #b91c1c; border-color: #fecaca; background: #fef2f2; }

.materials-list__table-wrap {
  overflow-x: auto; background: #ffffff;
  border: 1px solid #d1d5db; border-radius: 8px;
}
.table { width: 100%; border-collapse: collapse; font-size: 14px; }
.table th, .table td { padding: 10px 12px; border-bottom: 1px solid #e5e7eb; text-align: left; }
.table th { background: #f3f4f6; font-weight: 600; color: #374151; }
.table .num { text-align: right; }
.table tbody tr:hover { background: #f9fafb; }
.row-danger { background: #fef2f2; }
.row-danger td { color: #991b1b; }
.row-danger:hover { background: #fee2e2 !important; }

.materials-list__footer {
  display: flex; align-items: center; justify-content: space-between;
  gap: 12px; flex-wrap: wrap;
}
.materials-list__count { margin: 0; font-size: 13px; color: #6b7280; }

@media (max-width: 480px) {
  .materials-list__filters { flex-direction: column; align-items: stretch; }
}
</style>
