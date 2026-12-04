<script setup>
import { useAuthStore } from '@/stores/auth'
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const authStore = useAuthStore()

const form = reactive({ username: '', password: '' })
const errors = reactive({})
const submitting = ref(false)

function validate() {
  Object.keys(errors).forEach((k) => delete errors[k])
  if (!form.username.trim()) errors.username = 'Введите логин'
  if (!form.password) errors.password = 'Введите пароль'
  else if (form.password.length < 8) errors.password = 'Минимум 8 символов'
  return Object.keys(errors).length === 0
}

async function onSubmit() {
  if (!validate()) return
  submitting.value = true
  errors.general = null // Очищаем общие ошибки

  try {
    await authStore.login(form.username, form.password)
    // Если логин успешен, переходим на главную
    router.push({ name: 'equipment-list' })
  } catch (e) {
    // Если сервер вернул 401 (неверный пароль)
    errors.general = 'Неверный логин или пароль'
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <section class="login">
    <div class="login__box">
      <h1 class="login__title">АС «ЛабУчёт»</h1>
      <p class="login__subtitle">Учёт лабораторного оборудования и материалов</p>

      <form class="login__form" @submit.prevent="onSubmit">
        <div class="field">
          <label class="field__label">Логин</label>
          <input
            v-model="form.username"
            class="field__input"
            :class="{ 'field__input--error': errors.username }"
            placeholder="head1 или lab1"
          />
          <p v-if="errors.username" class="field__error">{{ errors.username }}</p>
        </div>

        <div class="field">
          <label class="field__label">Пароль</label>
          <input
            v-model="form.password"
            type="password"
            class="field__input"
            :class="{ 'field__input--error': errors.password }"
            placeholder="••••••••"
          />
          <p v-if="errors.password" class="field__error">{{ errors.password }}</p>
        </div>

        <button type="submit" class="login__btn" :disabled="submitting">
          {{ submitting ? 'Вход…' : 'Войти' }}
        </button>

        <p class="login__hint">
          В ПР3 форма будет подключена к серверу: пароль проверяется по хешу,
          выдаётся JWT. Сейчас вход демонстрационный.
        </p>
      </form>
    </div>
  </section>
</template>

<style scoped>
.login {
  display: flex; align-items: center; justify-content: center;
  min-height: 60vh; padding: 24px;
}
.login__box {
  width: 100%; max-width: 400px; background: #ffffff;
  border: 1px solid #d1d5db; border-radius: 12px;
  padding: 32px; box-shadow: 0 10px 30px rgba(0, 0, 0, 0.05);
}
.login__title { margin: 0 0 4px; font-size: 22px; }
.login__subtitle { margin: 0 0 24px; color: #6b7280; font-size: 14px; }
.login__form { display: flex; flex-direction: column; gap: 16px; }

.field { display: flex; flex-direction: column; gap: 4px; }
.field__label { font-size: 13px; font-weight: 600; color: #374151; }
.field__input {
  padding: 8px 12px; border: 1px solid #d1d5db; border-radius: 6px; font-size: 14px;
}
.field__input:focus {
  outline: none; border-color: #2563eb;
  box-shadow: 0 0 0 2px rgba(37, 99, 235, 0.15);
}
.field__input--error { border-color: #dc2626; }
.field__error { margin: 0; font-size: 12px; color: #dc2626; }

.login__btn {
  margin-top: 8px; padding: 10px;
  background: #2563eb; color: #ffffff; border: none;
  border-radius: 6px; font-size: 15px; cursor: pointer;
}
.login__btn:hover:not(:disabled) { background: #1d4ed8; }
.login__btn:disabled { opacity: 0.6; cursor: not-allowed; }

.login__hint { margin: 8px 0 0; font-size: 12px; color: #6b7280; line-height: 1.4; }
</style>
