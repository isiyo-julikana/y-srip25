<script setup>
import { computed } from 'vue'
import { STATUS_LABELS } from '@/api/mockData'

const props = defineProps({
  status: { type: String, required: true },
})

const COLOR_MAP = {
  in_use: 'green',
  under_repair: 'yellow',
  written_off: 'gray',
  pending: 'yellow',
  approved: 'green',
  rejected: 'red',
  completed: 'gray',
  low_stock: 'red',
  normal: 'green',
}

const EXTRA_LABELS = {
  pending: 'Ожидает',
  approved: 'Одобрена',
  rejected: 'Отклонена',
  completed: 'Завершена',
  low_stock: 'Ниже минимума',
  normal: 'В норме',
}

const color = computed(() => COLOR_MAP[props.status] || 'gray')
const label = computed(
  () => STATUS_LABELS[props.status] || EXTRA_LABELS[props.status] || props.status,
)
</script>

<template>
  <span :class="['status-badge', `status-badge--${color}`]">{{ label }}</span>
</template>

<style scoped>
.status-badge {
  display: inline-block;
  padding: 2px 10px;
  border-radius: 10px;
  font-size: 12px;
  font-weight: 600;
  white-space: nowrap;
}

.status-badge--green { background: #dcfce7; color: #166534; }
.status-badge--yellow { background: #fef3c7; color: #854d0e; }
.status-badge--red { background: #fee2e2; color: #991b1b; }
.status-badge--gray { background: #e5e7eb; color: #374151; }
</style>
