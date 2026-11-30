<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getEquipmentById, writeOffEquipment } from '@/api/equipment'
import EquipmentCard from '@/components/EquipmentCard.vue'

const props = defineProps({ id: { type: [String, Number], required: true } })

const router = useRouter()
const equipment = ref(null)
const loading = ref(false)
const error = ref(null)
const notFound = ref(false)

onMounted(async () => {
  loading.value = true
  try {
    const item = await getEquipmentById(props.id)
    if (!item) notFound.value = true
    else equipment.value = item
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
})

function goBack() {
  router.push({ name: 'equipment-list' })
}
function goToEdit() {
  router.push({ name: 'equipment-edit', params: { id: props.id } })
}

async function onWriteOff(item) {
  if (!window.confirm(`Списать «${item.name}» (${item.inventory_number})?`)) return
  try {
    await writeOffEquipment(item.id, 'Списано из карточки')
    equipment.value = await getEquipmentById(item.id)
  } catch (e) {
    window.alert(e.message || 'Не удалось списать')
  }
}
</script>

<template>
  <section class="detail">
    <button type="button" class="back" @click="goBack">← К списку</button>

    <div v-if="loading" class="state">Загрузка…</div>
    <div v-else-if="notFound" class="state state--error">
      <h2>Оборудование не найдено</h2>
      <p>Запись с идентификатором {{ id }} отсутствует.</p>
      <button type="button" class="btn" @click="goBack">Вернуться к списку</button>
    </div>
    <div v-else-if="error" class="state state--error">{{ error }}</div>
    <template v-else-if="equipment">
      <EquipmentCard
        :equipment="equipment"
        @edit="goToEdit"
        @write-off="onWriteOff"
      />

      <div v-if="equipment.note" class="note">
        <h3>Примечание</h3>
        <p>{{ equipment.note }}</p>
      </div>

      <div class="history">
        <h3>История заявок</h3>
        <p class="placeholder">
          История заявок по этой единице будет доступна после подключения
          серверной части (ПР3–ПР4). Сейчас данные хранятся в мок-слое.
        </p>
      </div>
    </template>
  </section>
</template>

<style scoped>
.detail { display: flex; flex-direction: column; gap: 20px; }

.back {
  align-self: flex-start; border: none; background: none;
  color: #2563eb; cursor: pointer; font-size: 14px; padding: 0;
}
.back:hover { color: #1d4ed8; }

.state { padding: 40px; text-align: center; color: #6b7280; }
.state--error { color: #b91c1c; }
.state--error h2 { margin: 0 0 8px; }
.state--error .btn { margin-top: 16px; }

.btn {
  padding: 8px 16px; border: 1px solid #d1d5db; border-radius: 6px;
  background: #ffffff; cursor: pointer; font-size: 14px;
}
.btn:hover { background: #f3f4f6; }

.note, .history {
  background: #ffffff; border: 1px solid #d1d5db;
  border-radius: 8px; padding: 16px;
}
.note h3, .history h3 { margin: 0 0 8px; font-size: 15px; }
.note p { margin: 0; font-size: 14px; color: #374151; }
.placeholder { margin: 0; font-size: 13px; color: #6b7280; font-style: italic; }
</style><script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getEquipmentById, writeOffEquipment } from '@/api/equipment'
import EquipmentCard from '@/components/EquipmentCard.vue'

const props = defineProps({ id: { type: [String, Number], required: true } })

const router = useRouter()
const equipment = ref(null)
const loading = ref(false)
const error = ref(null)
const notFound = ref(false)

onMounted(async () => {
  loading.value = true
  try {
    const item = await getEquipmentById(props.id)
    if (!item) notFound.value = true
    else equipment.value = item
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
})

function goBack() {
  router.push({ name: 'equipment-list' })
}
function goToEdit() {
  router.push({ name: 'equipment-edit', params: { id: props.id } })
}

async function onWriteOff(item) {
  if (!window.confirm(`Списать «${item.name}» (${item.inventory_number})?`)) return
  try {
    await writeOffEquipment(item.id, 'Списано из карточки')
    equipment.value = await getEquipmentById(item.id)
  } catch (e) {
    window.alert(e.message || 'Не удалось списать')
  }
}
</script>

<template>
  <section class="detail">
    <button type="button" class="back" @click="goBack">← К списку</button>

    <div v-if="loading" class="state">Загрузка…</div>
    <div v-else-if="notFound" class="state state--error">
      <h2>Оборудование не найдено</h2>
      <p>Запись с идентификатором {{ id }} отсутствует.</p>
      <button type="button" class="btn" @click="goBack">Вернуться к списку</button>
    </div>
    <div v-else-if="error" class="state state--error">{{ error }}</div>
    <template v-else-if="equipment">
      <EquipmentCard
        :equipment="equipment"
        @edit="goToEdit"
        @write-off="onWriteOff"
      />

      <div v-if="equipment.note" class="note">
        <h3>Примечание</h3>
        <p>{{ equipment.note }}</p>
      </div>

      <div class="history">
        <h3>История заявок</h3>
        <p class="placeholder">
          История заявок по этой единице будет доступна после подключения
          серверной части (ПР3–ПР4). Сейчас данные хранятся в мок-слое.
        </p>
      </div>
    </template>
  </section>
</template>

<style scoped>
.detail { display: flex; flex-direction: column; gap: 20px; }

.back {
  align-self: flex-start; border: none; background: none;
  color: #2563eb; cursor: pointer; font-size: 14px; padding: 0;
}
.back:hover { color: #1d4ed8; }

.state { padding: 40px; text-align: center; color: #6b7280; }
.state--error { color: #b91c1c; }
.state--error h2 { margin: 0 0 8px; }
.state--error .btn { margin-top: 16px; }

.btn {
  padding: 8px 16px; border: 1px solid #d1d5db; border-radius: 6px;
  background: #ffffff; cursor: pointer; font-size: 14px;
}
.btn:hover { background: #f3f4f6; }

.note, .history {
  background: #ffffff; border: 1px solid #d1d5db;
  border-radius: 8px; padding: 16px;
}
.note h3, .history h3 { margin: 0 0 8px; font-size: 15px; }
.note p { margin: 0; font-size: 14px; color: #374151; }
.placeholder { margin: 0; font-size: 13px; color: #6b7280; font-style: italic; }
</style>
