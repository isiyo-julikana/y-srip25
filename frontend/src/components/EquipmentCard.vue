	<script setup>
import StatusBadge from './StatusBadge.vue'

defineProps({
  equipment: { type: Object, required: true },
  showActions: { type: Boolean, default: true },
})

defineEmits(['open', 'edit', 'writeOff'])

function formatDate(iso) {
  if (!iso) return '—'
  const [y, m, d] = iso.split('-')
  return `${d}.${m}.${y}`
}
</script>

<template>
  <article class="equipment-card">
    <header class="equipment-card__header">
      <div>
        <h3 class="equipment-card__name">{{ equipment.name }}</h3>
        <p class="equipment-card__inv">{{ equipment.inventory_number }}</p>
      </div>
      <StatusBadge :status="equipment.status" />
    </header>

    <dl class="equipment-card__meta">
      <div><dt>Модель</dt><dd>{{ equipment.model || '—' }}</dd></div>
      <div><dt>Лаборатория</dt><dd>{{ equipment.laboratory_name || '—' }}</dd></div>
      <div><dt>Дата ввода</dt><dd>{{ formatDate(equipment.commissioning_date) }}</dd></div>
    </dl>

    <footer v-if="showActions" class="equipment-card__actions">
      <button type="button" class="btn" @click="$emit('open', equipment)">Открыть</button>
      <button type="button" class="btn btn--primary" @click="$emit('edit', equipment)">
        Редактировать
      </button>
      <button
        v-if="equipment.status !== 'written_off'"
        type="button"
        class="btn btn--danger"
        @click="$emit('writeOff', equipment)"
      >
        Списать
      </button>
    </footer>
  </article>
</template>

<style scoped>
.equipment-card {
  background: #ffffff;
  border: 1px solid #d1d5db;
  border-radius: 8px;
  padding: 16px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.equipment-card__header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 12px;
}

.equipment-card__name {
  margin: 0;
  font-size: 16px;
  font-weight: 700;
}

.equipment-card__inv {
  margin: 2px 0 0;
  font-size: 13px;
  color: #6b7280;
  font-family: ui-monospace, monospace;
}

.equipment-card__meta {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 8px 16px;
  margin: 0;
  padding: 12px 0;
  border-top: 1px solid #e5e7eb;
  border-bottom: 1px solid #e5e7eb;
  font-size: 13px;
}

.equipment-card__meta dt {
  color: #6b7280;
  margin: 0 0 2px;
}

.equipment-card__meta dd {
  margin: 0;
  color: #111827;
}

.equipment-card__actions {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.btn {
  padding: 6px 12px;
  border-radius: 6px;
  border: 1px solid #d1d5db;
  background: #ffffff;
  color: #111827;
  cursor: pointer;
  font-size: 13px;
}

.btn:hover { background: #f9fafb; }
.btn--primary { background: #2563eb; color: #ffffff; border-color: #2563eb; }
.btn--primary:hover { background: #1d4ed8; }
.btn--danger { background: #dc2626; color: #ffffff; border-color: #dc2626; }
.btn--danger:hover { background: #b91c1c; }

@media (max-width: 480px) {
  .equipment-card__meta { grid-template-columns: 1fr; }
}
</style><script setup>
import StatusBadge from './StatusBadge.vue'

defineProps({
  equipment: { type: Object, required: true },
  showActions: { type: Boolean, default: true },
})

defineEmits(['open', 'edit', 'writeOff'])

function formatDate(iso) {
  if (!iso) return '—'
  const [y, m, d] = iso.split('-')
  return `${d}.${m}.${y}`
}
</script>

<template>
  <article class="equipment-card">
    <header class="equipment-card__header">
      <div>
        <h3 class="equipment-card__name">{{ equipment.name }}</h3>
        <p class="equipment-card__inv">{{ equipment.inventory_number }}</p>
      </div>
      <StatusBadge :status="equipment.status" />
    </header>

    <dl class="equipment-card__meta">
      <div><dt>Модель</dt><dd>{{ equipment.model || '—' }}</dd></div>
      <div><dt>Лаборатория</dt><dd>{{ equipment.laboratory_name || '—' }}</dd></div>
      <div><dt>Дата ввода</dt><dd>{{ formatDate(equipment.commissioning_date) }}</dd></div>
    </dl>

    <footer v-if="showActions" class="equipment-card__actions">
      <button type="button" class="btn" @click="$emit('open', equipment)">Открыть</button>
      <button type="button" class="btn btn--primary" @click="$emit('edit', equipment)">
        Редактировать
      </button>
      <button
        v-if="equipment.status !== 'written_off'"
        type="button"
        class="btn btn--danger"
        @click="$emit('writeOff', equipment)"
      >
        Списать
      </button>
    </footer>
  </article>
</template>

<style scoped>
.equipment-card {
  background: #ffffff;
  border: 1px solid #d1d5db;
  border-radius: 8px;
  padding: 16px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.equipment-card__header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 12px;
}

.equipment-card__name {
  margin: 0;
  font-size: 16px;
  font-weight: 700;
}

.equipment-card__inv {
  margin: 2px 0 0;
  font-size: 13px;
  color: #6b7280;
  font-family: ui-monospace, monospace;
}

.equipment-card__meta {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 8px 16px;
  margin: 0;
  padding: 12px 0;
  border-top: 1px solid #e5e7eb;
  border-bottom: 1px solid #e5e7eb;
  font-size: 13px;
}

.equipment-card__meta dt {
  color: #6b7280;
  margin: 0 0 2px;
}

.equipment-card__meta dd {
  margin: 0;
  color: #111827;
}

.equipment-card__actions {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.btn {
  padding: 6px 12px;
  border-radius: 6px;
  border: 1px solid #d1d5db;
  background: #ffffff;
  color: #111827;
  cursor: pointer;
  font-size: 13px;
}

.btn:hover { background: #f9fafb; }
.btn--primary { background: #2563eb; color: #ffffff; border-color: #2563eb; }
.btn--primary:hover { background: #1d4ed8; }
.btn--danger { background: #dc2626; color: #ffffff; border-color: #dc2626; }
.btn--danger:hover { background: #b91c1c; }

@media (max-width: 480px) {
  .equipment-card__meta { grid-template-columns: 1fr; }
}
</style>
