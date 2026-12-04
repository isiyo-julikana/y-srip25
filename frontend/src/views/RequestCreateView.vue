<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { getEquipment } from '@/api/equipment'
import { createRequest } from '@/api/requests'

const router = useRouter()

const form = reactive({
  equipment_id: '',
  start_datetime: '',
  end_datetime: '',
  purpose: '',
})

const equipmentList = ref([])
const errors = reactive({})
const submitting = ref(false)
const loadingEquipment = ref(false)

// Загружаем доступное оборудование для выпадающего списка
onMounted(async () => {
  loadingEquipment.value = true
  try {
    // Берем только оборудование в работе
    const data = await getEquipment({ status: 'in_use', per_page: 100 })
    equipmentList.value = data.items
  } catch (e) {
    errors.general = 'Не удалось загрузить список оборудования'
  } finally {
    loadingEquipment.value = false
  }
})

function validate() {
  Object.keys(errors).forEach((k) => delete errors[k])
  
  if (!form.equipment_id) errors.equipment_id = 'Выберите оборудование'
  if (!form.start_datetime) errors.start_datetime = 'Укажите время начала'
  if (!form.end_datetime) errors.end_datetime = 'Укажите время окончания'
  
  if (form.start_datetime && form.end_datetime) {
    if (new Date(form.end_datetime) <= new Date(form.start_datetime)) {
      errors.end_datetime = 'Окончание должно быть позже начала'
    }
  }

  return Object.keys(errors).length === 0
}

async function onSubmit() {
  if (!validate()) return
  
  submitting.value = true
  try {
    await createRequest({
      equipment_id: Number(form.equipment_id),
      start_datetime: form.start_datetime,
      end_datetime: form.end_datetime,
      purpose: form.purpose.trim(),
    })
    // После успешного создания возвращаемся к списку
    router.push({ name: 'requests' })
  } catch (e) {
    errors.general = e.message || 'Не удалось создать заявку'
  } finally {
    submitting.value = false
  }
}

function onCancel() {
  router.push({ name: 'requests' })
}
</script>

<template>
  <section class="form-container">
    <h1 class="title">Новая заявка на оборудование</h1>

    <div v-if="errors.general" class="alert-error">{{ errors.general }}</div>

    <form class="form" @submit.prevent="onSubmit">
      <div class="field">
        <label>Оборудование *</label>
        <select 
          v-model="form.equipment_id" 
          class="input" 
          :disabled="loadingEquipment"
          :class="{ 'input--error': errors.equipment_id }"
        >
          <option value="" disabled>Выберите оборудование</option>
          <option v-for="eq in equipmentList" :key="eq.id" :value="eq.id">
            {{ eq.name }} ({{ eq.inventory_number }})
          </option>
        </select>
        <p v-if="errors.equipment_id" class="error">{{ errors.equipment_id }}</p>
      </div>

      <div class="field">
        <label>Начало использования *</label>
        <input 
          v-model="form.start_datetime" 
          type="datetime-local" 
          class="input"
          :class="{ 'input--error': errors.start_datetime }"
        />
        <p v-if="errors.start_datetime" class="error">{{ errors.start_datetime }}</p>
      </div>

      <div class="field">
        <label>Окончание использования *</label>
        <input 
          v-model="form.end_datetime" 
          type="datetime-local" 
          class="input"
          :class="{ 'input--error': errors.end_datetime }"
        />
        <p v-if="errors.end_datetime" class="error">{{ errors.end_datetime }}</p>
      </div>

      <div class="field">
        <label>Цель использования</label>
        <textarea 
          v-model="form.purpose" 
          class="input" 
          rows="3" 
          placeholder="Например: Проведение лабораторной работы"
        ></textarea>
      </div>

      <div class="actions">
        <button type="submit" class="btn btn--primary" :disabled="submitting">
          {{ submitting ? 'Отправка...' : 'Создать заявку' }}
        </button>
        <button type="button" class="btn" @click="onCancel">Отмена</button>
      </div>
    </form>
  </section>
</template>

<style scoped>
.form-container { max-width: 600px; background: #fff; padding: 24px; border: 1px solid #d1d5db; border-radius: 8px; }
.title { margin: 0 0 20px; font-size: 22px; }
.form { display: flex; flex-direction: column; gap: 16px; }
.field { display: flex; flex-direction: column; gap: 4px; }
.field label { font-size: 13px; font-weight: 600; color: #374151; }
.input { padding: 8px 12px; border: 1px solid #d1d5db; border-radius: 6px; font-size: 14px; width: 100%; box-sizing: border-box; }
.input:focus { outline: none; border-color: #2563eb; }
.input--error { border-color: #dc2626; }
.error { margin: 0; font-size: 12px; color: #dc2626; }
.alert-error { padding: 12px; background: #fef2f2; color: #b91c1c; border: 1px solid #fecaca; border-radius: 6px; margin-bottom: 16px; font-size: 14px; }
.actions { display: flex; gap: 12px; margin-top: 8px; }
.btn { padding: 8px 16px; border-radius: 6px; border: 1px solid #d1d5db; background: #fff; cursor: pointer; font-size: 14px; }
.btn--primary { background: #2563eb; color: #fff; border-color: #2563eb; }
.btn--primary:disabled { opacity: 0.6; cursor: not-allowed; }
</style>
