<script setup>
const year = new Date().getFullYear()
</script>

<template>
  <footer class="app-footer">
    <div class="app-footer__inner">
      <p class="app-footer__line">
        АС «ЛабУчёт» · учебный проект по дисциплине
        «Языки и средства разработки интернет-приложений»
      </p>
      <p class="app-footer__line app-footer__line--muted">
        Вариант А-5 · {{ year }}
      </p>
    </div>
  </footer>
</template>

<style scoped>
.app-footer {
  background: #ffffff;
  border-top: 1px solid #d1d5db;
  padding: 16px;
}

.app-footer__inner {
  max-width: 1280px;
  margin: 0 auto;
  text-align: center;
}

.app-footer__line {
  margin: 4px 0;
  font-size: 13px;
  color: #374151;
}

.app-footer__line--muted {
  color: #6b7280;
  font-size: 12px;
}
</style>
