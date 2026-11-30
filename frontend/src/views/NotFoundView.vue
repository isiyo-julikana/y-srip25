<script setup>
import { useRouter } from 'vue-router'
const router = useRouter()
function goHome() {
  router.push({ name: 'equipment-list' })
}
</script>

<template>
  <section class="nf">
    <p class="nf__code">404</p>
    <h1 class="nf__title">Страница не найдена</h1>
    <p class="nf__text">
      По адресу, который вы открыли, ничего нет. Возможно, ссылка устарела
      или содержит опечатку.
    </p>
    <button type="button" class="nf__btn" @click="goHome">
      На главную
    </button>
  </section>
</template>

<style scoped>
.nf {
  display: flex; flex-direction: column; align-items: center;
  justify-content: center; padding: 64px 24px; text-align: center;
}
.nf__code {
  margin: 0; font-size: 72px; font-weight: 800; color: #2563eb; line-height: 1;
}
.nf__title { margin: 8px 0 12px; font-size: 24px; }
.nf__text { margin: 0 0 24px; color: #6b7280; max-width: 480px; font-size: 15px; line-height: 1.5; }
.nf__btn {
  padding: 10px 20px; border: none; border-radius: 6px;
  background: #2563eb; color: #ffffff; cursor: pointer; font-size: 15px;
}
.nf__btn:hover { background: #1d4ed8; }
</style>
