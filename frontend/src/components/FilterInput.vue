<script setup>
import { computed } from 'vue'

const props = defineProps({
  modelValue: { type: [String, Number], default: '' },
  type: { type: String, default: 'text', validator: (v) => ['text', 'select'].includes(v) },
  label: { type: String, default: '' },
  placeholder: { type: String, default: '' },
  minLength: { type: Number, default: 0 },
  disabled: { type: Boolean, default: false },
  options: { type: Array, default: () => [] }, // [{ value, label }]
})

const emit = defineEmits(['update:modelValue'])

const value = computed({
  get: () => props.modelValue,
  set: (v) => emit('update:modelValue', v),
})

const showMinLengthHint = computed(
  () =>
    props.type === 'text' &&
    props.minLength > 0 &&
    String(value.value).length > 0 &&
    String(value.value).length < props.minLength,
)

function clear() {
  emit('update:modelValue', '')
}
</script>

<template>
  <div class="filter-input">
    <label v-if="label" class="filter-input__label">{{ label }}</label>

    <select
      v-if="type === 'select'"
      v-model="value"
      class="filter-input__control"
      :disabled="disabled"
    >
      <option v-for="opt in options" :key="opt.value" :value="opt.value">
        {{ opt.label }}
      </option>
    </select>

    <div v-else class="filter-input__wrapper">
      <input
        v-model="value"
        type="text"
        class="filter-input__control"
        :placeholder="placeholder"
        :disabled="disabled"
      />
      <button
        v-if="value"
        type="button"
        class="filter-input__clear"
        aria-label="Очистить"
        @click="clear"
      >
        ×
      </button>
    </div>

    <p v-if="showMinLengthHint" class="filter-input__hint">
      Введите ещё {{ minLength - String(value).length }} символ(а)…
    </p>
  </div>
</template>

<style scoped>
.filter-input {
  display: flex;
  flex-direction: column;
  gap: 4px;
  width: 100%; /* Занимаем всю ширину, которую даст родитель */
}

.filter-input__label {
  font-size: 13px;
  font-weight: 600;
  color: #374151;
}

.filter-input__wrapper {
  position: relative;
  width: 100%; /* Важно для позиционирования кнопки "×" */
}

.filter-input__control {
  width: 100%;
  box-sizing: border-box; /* ← Это решит проблему с вылезанием за экран */
  padding: 8px 32px 8px 12px;
  border: 1px solid #d1d5db;
  border-radius: 6px;
  font-size: 14px;
  background: #ffffff;
}

.filter-input__control:focus {
  outline: none;
  border-color: #2563eb;
  box-shadow: 0 0 0 2px rgba(37, 99, 235, 0.15);
}

.filter-input__clear {
  position: absolute;
  top: 50%;
  right: 6px;
  transform: translateY(-50%);
  width: 22px;
  height: 22px;
  border: none;
  border-radius: 50%;
  background: #e5e7eb;
  color: #374151;
  font-size: 16px;
  line-height: 1;
  cursor: pointer;
}

.filter-input__clear:hover {
  background: #d1d5db;
}

.filter-input__hint {
  margin: 0;
  font-size: 12px;
  color: #6b7280;
}
</style>
