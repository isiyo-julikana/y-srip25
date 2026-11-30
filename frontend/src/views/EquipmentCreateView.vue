<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { createEquipment } from '@/api/equipment'
import EquipmentForm from '@/components/EquipmentForm.vue'

const router = useRouter()
const submitting = ref(false)

async function onCreate(payload) {
  submitting.value = true
  try {
    const created = await createEquipment(payload)
    router.push({ name: 'equipment-detail', params: { id: created.id } })
  } catch (e) {
    if (e.code === 'DUPLICATE_INVENTORY_NUMBER') {
      window.alert('Инвентарный номер уже существует')
    } else {
      window.alert(e.message || 'Не удалось создать оборудование')
    }
  } finally {
    submitting.value = false
  }
}

function onCancel() {
  router.push({ name: 'equipment-list' })
}
</script>

<template>
  <section>
    <EquipmentForm
      mode="create"
      :submitting="submitting"
      @submit="onCreate"
      @cancel="onCancel"
    />
  </section>
</template><script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { createEquipment } from '@/api/equipment'
import EquipmentForm from '@/components/EquipmentForm.vue'

const router = useRouter()
const submitting = ref(false)

async function onCreate(payload) {
  submitting.value = true
  try {
    const created = await createEquipment(payload)
    router.push({ name: 'equipment-detail', params: { id: created.id } })
  } catch (e) {
    if (e.code === 'DUPLICATE_INVENTORY_NUMBER') {
      window.alert('Инвентарный номер уже существует')
    } else {
      window.alert(e.message || 'Не удалось создать оборудование')
    }
  } finally {
    submitting.value = false
  }
}

function onCancel() {
  router.push({ name: 'equipment-list' })
}
</script>

<template>
  <section>
    <EquipmentForm
      mode="create"
      :submitting="submitting"
      @submit="onCreate"
      @cancel="onCancel"
    />
  </section>
</template>
