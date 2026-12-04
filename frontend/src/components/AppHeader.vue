<script setup>
import { useAuthStore } from '@/stores/auth'
import { useRouter } from 'vue-router'
import { RouterLink } from 'vue-router'

const authStore = useAuthStore()
const router = useRouter()

function handleLogout() {
  authStore.logout()
  router.push({ name: 'login' })
}

const links = [
  { to: '/equipment', label: 'Оборудование' },
  { to: '/materials', label: 'Материалы' },
  { to: '/requests', label: 'Заявки' },
  { to: '/analytics', label: 'Аналитика' },
]
</script>

<template>
  <header class="app-header">
    <div class="app-header__inner">
      <RouterLink to="/" class="app-header__brand">
        <span class="app-header__logo">ЛУ</span>
        <span class="app-header__title">
          АС «ЛабУчёт»
          <small>учёт оборудования и материалов</small>
        </span>
      </RouterLink>

      <nav class="app-header__nav" aria-label="Основная навигация">
        <RouterLink
          v-for="link in links"
          :key="link.to"
          :to="link.to"
          class="app-header__link"
          active-class="app-header__link--active"
        >
          {{ link.label }}
        </RouterLink>
      </nav>
      <div v-if="authStore.token" class="app-header__user">
        <span style="font-size: 14px; margin-right: 12px; color: #e5e7eb;">
          {{ authStore.userName }}
        </span>
        <button class="app-header__login" @click="handleLogout" style="cursor: pointer;">
          Выйти
        </button>
      </div>
      
      <RouterLink v-else to="/login" class="app-header__login">Войти</RouterLink>
    </div>
  </header>
</template>

<style scoped>
.app-header { background: #1f2937; color: #ffffff; border-bottom: 1px solid #111827; }
.app-header__inner {
  max-width: 1280px; margin: 0 auto; padding: 12px 16px;
  display: flex; align-items: center; gap: 16px; flex-wrap: wrap;
}
.app-header__brand {
  display: flex; align-items: center; gap: 10px;
  color: #ffffff; text-decoration: none; font-weight: 700;
}
.app-header__logo {
  width: 36px; height: 36px; border-radius: 8px; background: #2563eb;
  display: grid; place-items: center; font-size: 14px;
}
.app-header__title { display: flex; flex-direction: column; line-height: 1.1; }
.app-header__title small { font-size: 11px; color: #9ca3af; font-weight: 400; }
.app-header__nav { display: flex; gap: 4px; flex-wrap: wrap; margin-left: auto; }
.app-header__link {
  padding: 8px 12px; border-radius: 6px;
  color: #e5e7eb; text-decoration: none; font-size: 14px;
}
.app-header__link:hover { background: #374151; }
.app-header__link--active { background: #2563eb; color: #ffffff; }
.app-header__login {
  padding: 8px 14px; border-radius: 6px; border: 1px solid #4b5563;
  color: #ffffff; text-decoration: none; font-size: 14px;
}
.app-header__login:hover { background: #374151; }

@media (max-width: 720px) {
  .app-header__inner { gap: 8px; }
  .app-header__nav { width: 100%; margin-left: 0; }
  .app-header__link { flex: 1 1 auto; text-align: center; font-size: 13px; padding: 6px 8px; }
  .app-header__login { margin-left: auto; }
}
@media (max-width: 360px) {
  .app-header__title small { display: none; }
}
</style>
