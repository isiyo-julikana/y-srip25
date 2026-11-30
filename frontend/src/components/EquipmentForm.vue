<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { isInventoryNumberUnique, getLaboratories } from '@/api/equipment'
import { STATUS_LABELS } from '@/api/mockData'

const props = defineProps({
  mode: {
    type: String,
    default: 'create',
    validator: (v) => ['create', 'edit'].includes(v),
  },
  initial: { type: Object, default: null },
  submitting: { type: Boolean, default: false },
})

const emit = defineEmits(['submit', 'cancel'])

const form = reactive({
  inventory_number: '',
  name: '',
  model: '',
  laboratory_id: '',
  commissioning_date: '',
  status: 'in_use',
  note: '',
})

const errors = reactive({})
const laboratories = ref([])
const loadingLabs = ref(false)
const checkingInventory = ref(false)

const isEdit = computed(() => props.mode === 'edit')
const title = computed(() =>
  isEdit.value ? 'Редактирование оборудования' : 'Новое оборудование',
)

onMounted(async () => {
  loadingLabs.value = true
  try {
    laboratories.value = await getLaboratories()
  } finally {
    loadingLabs.value = false
  }

  if (isEdit.value && props.initial) {
    Object.assign(form, {
      inventory_number: props.initial.inventory_number || '',
      name: props.initial.name || '',
      model: props.initial.model || '',
      laboratory_id: props.initial.laboratory_id ?? '',
      commissioning_date: props.initial.commissioning_date || '',
      status: props.initial.status || 'in_use',
      note: props.initial.note || '',
    })
  }
})

function clearError(field) {
  if (errors[field]) delete errors[field]
}

function validateField(field) {
  switch (field) {
    case 'inventory_number':
      if (!form.inventory_number.trim()) {
        errors.inventory_number = 'Укажите инвентарный номер'
      } else if (form.inventory_number.trim().length < 3) {
        errors.inventory_number = 'Минимум 3 символа'
      } else {
        clearError('inventory_number')
      }
      break
    case 'name':
      if (!form.name.trim()) errors.name = 'Укажите наименование'
      else clearError('name')
      break
    case 'laboratory_id':
      if (!form.laboratory_id) errors.laboratory_id = 'Выберите лабораторию'
      else clearError('laboratory_id')
      break
    case 'commissioning_date':
      if (!form.commissioning_date) {
        errors.commissioning_date = 'Укажите дату'
      } else if (new Date(form.commissioning_date) > new Date()) {
        errors.commissioning_date = 'Дата не может быть в будущем'
      } else {
        clearError('commissioning_date')
      }
      break
  }
}

async function checkInventoryUnique() {
  if (!form.inventory_number.trim()) return
  checkingInventory.value = true
  try {
    const excludeId = isEdit.value ? props.initial?.id : null
    const unique = await isInventoryNumberUnique(form.inventory_number, excludeId)
    if (!unique) errors.inventory_number = 'Инвентарный номер уже существует'
  } finally {
    checkingInventory.value = false
  }
}

function validateAll() {
  ;['inventory_number', 'name', 'laboratory_id', 'commissioning_date'].forEach(validateField)
  return Object.keys(errors).length === 0
}

async function onSubmit() {
  if (!validateAll()) return
  await checkInventoryUnique()
  if (Object.keys(errors).length > 0) return

  emit('submit', {
    inventory_number: form.inventory_number.trim(),
    name: form.name.trim(),
    model: form.model.trim(),
    laboratory_id: Number(form.laboratory_id),
    commissioning_date: form.commissioning_date,
    status: form.status,
    note: form.note.trim(),
  })
}
</script>

<template>
  <form class="equipment-form" @submit.prevent="onSubmit">
    <h2 class="equipment-form__title">{{ title }}</h2>

    <div class="equipment-form__row">
      <label class="equipment-form__label">Инвентарный номер *</label>
      <input
        v-model="form.inventory_number"
        class="equipment-form__input"
        :class="{ 'equipment-form__input--error': errors.inventory_number }"
        :disabled="isEdit"
        @blur="validateField('inventory_number')"
      />
      <p v-if="isEdit" class="equipment-form__hint">
        Инвентарный номер нельзя изменить (ТЗ, Ф-02)
      </p>
      <p v-if="errors.inventory_number" class="equipment-form__error">
        {{ errors.inventory_number }}
      </p>
    </div>

    <div class="equipment-form__row">
      <label class="equipment-form__label">Наименование *</label>
      <input
        v-model="form.name"
        class="equipment-form__input"
        :class="{ 'equipment-form__input--error': errors.name }"
        @blur="validateField('name')"
      />
      <p v-if="errors.name" class="equipment-form__error">{{ errors.name }}</p>
    </div>

    <div class="equipment-form__row">
      <label class="equipment-form__label">Модель / серийный номер</label>
      <input v-model="form.model" class="equipment-form__input" />
    </div>

    <div class="equipment-form__row">
      <label class="equipment-form__label">Лаборатория *</label>
      <select
        v-model="form.laboratory_id"
        class="equipment-form__input"
        :class="{ 'equipment-form__input--error': errors.laboratory_id }"
        :disabled="loadingLabs"
        @blur="validateField('laboratory_id')"
      >
        <option value="" disabled>Выберите лабораторию</option>
        <option v-for="lab in laboratories" :key="lab.id" :value="lab.id">
          {{ lab.name }} ({{ lab.location }})
        </option>
      </select>
      <p v-if="errors.laboratory_id" class="equipment-form__error">
        {{ errors.laboratory_id }}
      </p>
    </div>

    <div class="equipment-form__row">
      <label class="equipment-form__label">Дата ввода в эксплуатацию *</label>
      <input
        v-model="form.commissioning_date"
        type="date"
        class="equipment-form__input"
        :class="{ 'equipment-form__input--error': errors.commissioning_date }"
        @blur="validateField('commissioning_date')"
      />
      <p v-if="errors.commissioning_date" class="equipment-form__error">
        {{ errors.commissioning_date }}
      </p>
    </div>

    <div class="equipment-form__row">
      <label class="equipment-form__label">Состояние</label>
      <select v-model="form.status" class="equipment-form__input">
        <option v-for="(label, key) in STATUS_LABELS" :key="key" :value="key">
          {{ label }}
        </option>
      </select>
    </div>

    <div class="equipment-form__row">
      <label class="equipment-form__label">Примечание</label>
      <textarea v-model="form.note" class="equipment-form__input" rows="3" />
    </div>

    <div class="equipment-form__actions">
      <button
        type="submit"
        class="equipment-form__btn equipment-form__btn--primary"
        :disabled="submitting || checkingInventory"
      >
        {{ submitting ? 'Сохранение…' : isEdit ? 'Сохранить' : 'Создать' }}
      </button>
      <button type="button" class="equipment-form__btn" @click="emit('cancel')">
        Отмена
      </button>
    </div>
  </form>
</template>

<style scoped>
.equipment-form {
  display: flex;
  flex-direction: column;
  gap: 16px;
  max-width: 640px;
  background: #ffffff;
  border: 1px solid #d1d5db;
  border-radius: 8px;
  padding: 24px;
}

.equipment-form__title { margin: 0 0 8px; font-size: 20px; }

.equipment-form__row { display: flex; flex-direction: column; gap: 4px; }

.equipment-form__label { font-size: 13px; font-weight: 600; color: #374151; }

.equipment-form__input {
  padding: 8px 12px;
  border: 1px solid #d1d5db;
  border-radius: 6px;
  font-size: 14px;
  background: #ffffff;
}

.equipment-form__input:focus {
  outline: none;
  border-color: #2563eb;
  box-shadow: 0 0 0 2px rgba(37, 99, 235, 0.15);
}

.equipment-form__input--error { border-color: #dc2626; }
.equipment-form__input--error:focus {
  border-color: #dc2626;
  box-shadow: 0 0 0 2px rgba(220, 38, 38, 0.15);
}

.equipment-form__error { margin: 0; font-size: 12px; color: #dc2626; }
.equipment-form__hint { margin: 0; font-size: 12px; color: #6b7280; }

.equipment-form__actions {
  display: flex; gap: 12px;
  padding-top: 16px; border-top: 1px solid #e5e7eb;
}

.equipment-form__btn {
  padding: 8px 16px; border-radius: 6px;
  border: 1px solid #d1d5db; background: #ffffff;
  color: #111827; cursor: pointer; font-size: 14px;
}

.equipment-form__btn:hover:not(:disabled) { background: #f3f4f6; }
.equipment-form__btn:disabled { opacity: 0.6; cursor: not-allowed; }
.equipment-form__btn--primary {
  background: #2563eb; color: #ffffff; border-color: #2563eb;
}
.equipment-form__btn--primary:hover:not(:disabled) { background: #1d4ed8; }
</style>
