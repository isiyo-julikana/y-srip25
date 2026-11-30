<script setup>
// Аналитика будет реализована в ПР4 (Ф-15, Ф-16, A-1, A-2).
</script>

<template>
  <section class="stub">
    <h1>Аналитика</h1>
    <p class="stub__lead">
      Раздел будет реализован в ПР4: загрузка оборудования по неделям (A-1, Ф-15)
      и расход материалов за период (A-2, Ф-16). Требования к показателям — в ТЗ,
      п. 4.7.1.
    </p>
    <p class="stub__hint">
      Макеты: <code>mockups/12-analytics-equipment-load.png</code>,
      <code>mockups/13-analytics-consumption.png</code>.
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
