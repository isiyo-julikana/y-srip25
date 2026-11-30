<script setup>
// Заявки будут подключены к серверу в ПР3 (Ф-11…Ф-14).
// Сейчас это заглушка, чтобы навигация и роутинг работали.
</script>

<template>
  <section class="stub">
    <h1>Заявки на использование оборудования</h1>
    <p class="stub__lead">
      Раздел будет реализован в ПР3–ПР4: создание заявок (Ф-11), список с
      фильтрацией по статусу (Ф-12), одобрение/отклонение (Ф-13) и проверка
      пересечений по времени (Ф-14).
    </p>
    <p class="stub__hint">
      Пока данные хранятся в мок-слое. Структура экрана описана в ТЗ,
      п. 4.6.1 (экраны 9–11) и в макетах: <code>mockups/09-requests-list.png</code>.
    </p>
  </section>
</template>

<style scoped>
.stub {
  background: #ffffff; border: 1px solid #d1d5db; border-radius: 8px;
  padding: 32px; max-width: 720px;
}
.stub h1 { margin: 0 0 12px; font-size: 22px; }
.stub__lead { margin: 0 0 12px; color: #374151; font-size: 15px; line-height: 1.5; }
.stub__hint { margin: 0; color: #6b7280; font-size: 13px; }
.stub code { background: #f3f4f6; padding: 2px 6px; border-radius: 4px; font-size: 12px; }
</style>
