<script setup>
import { computed } from 'vue'

const props = defineProps({
  page: { type: Number, required: true },
  perPage: { type: Number, required: true },
  total: { type: Number, required: true },
  maxButtons: { type: Number, default: 5 },
})

const emit = defineEmits(['update:page'])

const totalPages = computed(() => Math.max(1, Math.ceil(props.total / props.perPage)))

const visiblePages = computed(() => {
  const total = totalPages.value
  const current = props.page
  const max = props.maxButtons
  let start = Math.max(1, current - Math.floor(max / 2))
  let end = start + max - 1
  if (end > total) {
    end = total
    start = Math.max(1, end - max + 1)
  }
  const list = []
  for (let i = start; i <= end; i += 1) list.push(i)
  return list
})

const canPrev = computed(() => props.page > 1)
const canNext = computed(() => props.page < totalPages.value)

function go(p) {
  if (p < 1 || p > totalPages.value || p === props.page) return
  emit('update:page', p)
}
</script>

<template>
  <nav v-if="total > perPage" class="pagination" aria-label="Постраничный вывод">
    <button
      type="button"
      class="pagination__btn"
      :disabled="!canPrev"
      @click="go(page - 1)"
    >
      ← Назад
    </button>

    <button
      v-for="p in visiblePages"
      :key="p"
      type="button"
      :class="['pagination__btn', { 'pagination__btn--active': p === page }]"
      @click="go(p)"
    >
      {{ p }}
    </button>

    <button
      type="button"
      class="pagination__btn"
      :disabled="!canNext"
      @click="go(page + 1)"
    >
      Вперёд →
    </button>

    <span class="pagination__info">
      Страница {{ page }} из {{ totalPages }} · всего {{ total }}
    </span>
  </nav>
</template>

<style scoped>
.pagination {
  display: flex;
  align-items: center;
  gap: 4px;
  flex-wrap: wrap;
  padding: 12px 0;
}

.pagination__btn {
  min-width: 34px;
  padding: 6px 10px;
  border: 1px solid #d1d5db;
  border-radius: 6px;
  background: #ffffff;
  color: #111827;
  font-size: 13px;
  cursor: pointer;
}

.pagination__btn:hover:not(:disabled) { background: #f3f4f6; }
.pagination__btn:disabled { opacity: 0.5; cursor: not-allowed; }
.pagination__btn--active {
  background: #2563eb;
  color: #ffffff;
  border-color: #2563eb;
}

.pagination__info {
  margin-left: auto;
  font-size: 12px;
  color: #6b7280;
}
</style>
