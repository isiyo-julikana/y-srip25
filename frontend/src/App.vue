<script setup>
import AppHeader from '@/components/AppHeader.vue'
import AppFooter from '@/components/AppFooter.vue'
</script>

<template>
  <div class="app-shell">
    <AppHeader />

    <main class="app-main">
      <div class="app-main__inner">
        <RouterView />
      </div>
    </main>

    <AppFooter />
  </div>
</template>

<style scoped>
.app-shell {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
  background: #f3f4f6;
  color: #111827;
}

.app-main {
  flex: 1;
  padding: 24px 16px;
}

.app-main__inner {
  max-width: 1280px;
  margin: 0 auto;
}

@media (max-width: 480px) {
  .app-main {
    padding: 16px 12px;
  }
}
</style>
