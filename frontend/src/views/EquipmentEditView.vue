<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getEquipmentById, updateEquipment } from '@/api/equipment'
import EquipmentForm from '@/components/EquipmentForm.vue'

const props = defineProps({ id: { type: [String, Number], required: true } })

const router = useRouter()
const initial = ref(null)
const loading = ref(false)
const submitting = ref(false)
const error = ref(null)
const notFound = ref(false)

onMounted(async () => {
  loading.value = true
  try {
    const item = await getEquipmentById(props.id)
    if (!item) notFound.value = true
    else initial.value = item
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
})

async function onUpdate(payload) {
  submitting.value = true
  try {
    await updateEquipment(props.id, payload)
    router.push({ name: 'equipment-detail', params: { id: props.id } })
  } catch (e) {
    window.alert(e.message || 'Не удалось сохранить изменения')
  } finally {
    submitting.value = false
  }
}

function onCancel() {
  router.push({ name: 'equipment-detail', params: { id: props.id } })
}
</script>

<template>
  <section>
    <div v-if="loading" class="state">Загрузка…</div>
    <div v-else-if="notFound" class="state state--error">Оборудование не найдено</div>
    <div v-else-if="error" class="state state--error">{{ error }}</div>
    <EquipmentForm
      v-else-if="initial"
      mode="edit"
      :initial="initial"
      :submitting="submitting"
      @submit="onUpdate"
      @cancel="onCancel"
    />
  </section>
</template>

<style scoped>
.state { padding: 40px; text-align: center; color: #6b7280; }
.state--error { color: #b91c1c; }
</style>
