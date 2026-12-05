<script setup>
import { ref, onMounted } from 'vue'
import { apiClient } from '@/api/client'
import { Bar, Doughnut } from 'vue-chartjs'
import {
  Chart as ChartJS, Title, Tooltip, Legend, BarElement, CategoryScale, LinearScale, ArcElement
} from 'chart.js'

ChartJS.register(Title, Tooltip, Legend, BarElement, CategoryScale, LinearScale, ArcElement)

const metrics = ref({ total_equipment: 0, total_materials_used: 0, total_load_hours: 0 })
const matChartData = ref(null)
const eqChartData = ref(null)
const loading = ref(false)

const filters = ref({
  date_from: new Date(new Date().setDate(1)).toISOString().split('T')[0], // 1-е число месяца
  date_to: new Date().toISOString().split('T')[0], // сегодня
})

async function fetchAnalytics() {
  loading.value = true
  try {
    const query = new URLSearchParams(filters.value).toString()
    const data = await apiClient(`/analytics/summary?${query}`)
    
    metrics.value = data.metrics
    
    // Настройка столбчатой диаграммы (Загрузка)
    eqChartData.value = {
      labels: data.charts.equipment_load.map(i => i.name),
      datasets: [{
        label: 'Кол-во использований',
        backgroundColor: '#3b82f6',
        data: data.charts.equipment_load.map(i => i.value)
      }]
    }

    // Настройка кольцевой диаграммы (Расход)
    matChartData.value = {
      labels: data.charts.materials.map(i => i.name),
      datasets: [{
        backgroundColor: ['#ef4444', '#f97316', '#eab308', '#22c55e', '#3b82f6'],
        data: data.charts.materials.map(i => i.value)
      }]
    }
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

function downloadFile(endpoint, filename) {
  const query = new URLSearchParams({ ...filters.value, laboratory_id: 1 }).toString()
  
  fetch(`http://localhost:8000/api/documents/${endpoint}?${query}`, {
    headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
  })
  .then(res => {
    // Если сервер вернул ошибку (500, 403 и т.д.)
    if (!res.ok) {
      throw new Error('Ошибка на сервере при генерации документа. Проверьте логи uvicorn.')
    }
    return res.blob()
  })
  .then(blob => {
    const url = window.URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = filename
    document.body.appendChild(a) // Добавляем в DOM для надежности
    a.click()
    a.remove()
    window.URL.revokeObjectURL(url)
  })
  .catch(err => {
    alert(err.message)
  })
}

onMounted(fetchAnalytics)
</script>

<template>
  <section class="analytics">
    <h1>Аналитика</h1>

    <div class="filters">
      <label>С: <input type="date" v-model="filters.date_from" @change="fetchAnalytics"></label>
      <label>По: <input type="date" v-model="filters.date_to" @change="fetchAnalytics"></label>
      <div class="docs">
        <button class="btn btn--docx" @click="downloadFile('act-docx', 'act.docx')">Скачать Акт (DOCX)</button>
        <button class="btn btn--xlsx" @click="downloadFile('consumption-xlsx', 'report.xlsx')">Скачать Ведомость (XLSX)</button>
      </div>
    </div>

    <div v-if="loading" class="state">Загрузка данных...</div>
    
    <template v-else>
      <!-- Показатели -->
      <div class="metrics">
        <div class="card">
          <span class="label">Всего оборудования</span>
          <span class="value">{{ metrics.total_equipment }}</span>
        </div>
        <div class="card">
          <span class="label">Израсходовано материалов</span>
          <span class="value">{{ metrics.total_materials_used }}</span>
        </div>
        <div class="card">
          <span class="label">Часов загрузки</span>
          <span class="value">{{ metrics.total_load_hours }}</span>
        </div>
      </div>

      <!-- Диаграммы -->
      <div class="charts-grid" v-if="eqChartData && matChartData">
        <div class="chart-box">
          <h3>Загрузка оборудования (использований)</h3>
          <Bar :data="eqChartData" />
        </div>
        <div class="chart-box">
          <h3>Расход материалов</h3>
          <Doughnut :data="matChartData" />
        </div>
      </div>
    </template>
  </section>
</template>

<style scoped>
.filters { display: flex; gap: 16px; align-items: center; margin-bottom: 24px; background: #fff; padding: 16px; border-radius: 8px; border: 1px solid #d1d5db; }
.docs { margin-left: auto; display: flex; gap: 8px; }
.btn { padding: 8px 12px; border: none; border-radius: 6px; color: #fff; cursor: pointer; font-weight: 600; }
.btn--docx { background: #2563eb; }
.btn--xlsx { background: #16a34a; }
.metrics { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; margin-bottom: 24px; }
.card { background: #fff; padding: 20px; border-radius: 8px; border: 1px solid #d1d5db; display: flex; flex-direction: column; }
.label { color: #6b7280; font-size: 14px; }
.value { font-size: 28px; font-weight: 700; margin-top: 8px; }
.charts-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 24px; }
.chart-box { background: #fff; padding: 20px; border-radius: 8px; border: 1px solid #d1d5db; height: 400px; display: flex; flex-direction: column; }
.chart-box h3 { margin: 0 0 16px; font-size: 16px; text-align: center; }
</style>
