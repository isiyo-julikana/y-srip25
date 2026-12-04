<script setup>
import { ref, onMounted, computed } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { getRequests, approveRequest } from '@/api/requests'
import StatusBadge from '@/components/StatusBadge.vue'
import PaginationBar from '@/components/PaginationBar.vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const authStore = useAuthStore()
const isHead = computed(() => authStore.userRole === 'head')

const requests = ref([])
const total = ref(0)
const loading = ref(false)
const error = ref(null)
const page = ref(1)
const perPage = 10

async function loadRequests() {
  loading.value = true
  error.value = null
  try {
    const data = await getRequests({ page: page.value, per_page: perPage })
    requests.value = data.items || [] 
    total.value = data.total || 0
  } catch (e) {
    error.value = e.message || 'Не удалось загрузить заявки'
    console.error(e)
  } finally {
    loading.value = false
  }
}

onMounted(loadRequests)

async function onApprove(id) {
  if (!window.confirm('Одобрить эту заявку?')) return
  try {
    await approveRequest(id)
    await loadRequests() // Обновляем список после одобрения
  } catch (e) {
    // Если сервер вернул 409 (пересечение), показываем ошибку
    window.alert(e.message || 'Ошибка при одобрении заявки')
  }
}

function formatDateTime(iso) {
  if (!iso) return '—'
  const date = new Date(iso)
  return date.toLocaleString('ru-RU', { dateStyle: 'short', timeStyle: 'short' })
}
</script>

<template>
  <section>
    <div class="header">
      <h1>Заявки на использование</h1>
        <button class="btn btn--primary" @click="router.push({ name: 'request-create' })">
         + Создать заявку
        </button>
    </div>

    <div v-if="loading" class="state">Загрузка…</div>
    <div v-else-if="error" class="state state--error">{{ error }}</div>
    <div v-else-if="requests.length === 0" class="state">Заявок пока нет.</div>
    
    <table v-else class="table">
      <thead>
        <tr>
          <th>№</th>
          <th>Оборудование</th>
          <th>Заявитель</th>
          <th>Период</th>
          <th>Статус</th>
          <th v-if="isHead">Действия</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="req in requests" :key="req.id">
          <td>{{ req.id }}</td>
          <td>{{ req.equipment?.name || 'Неизвестно' }} ({{ req.equipment?.inventory_number }})</td>
          <td>{{ req.user?.full_name || 'Неизвестный' }}</td>
          <td>{{ formatDateTime(req.start_datetime) }} — {{ formatDateTime(req.end_datetime) }}</td>
          <td><StatusBadge :status="req.status" /></td>
          <td v-if="isHead">
            <button v-if="req.status === 'pending'" class="link link--success" @click="onApprove(req.id)">
              Одобрить
            </button>
          </td>
        </tr>
      </tbody>      
    </table>

    <PaginationBar v-if="total > perPage" v-model:page="page" :per-page="perPage" :total="total" />
  </section>
</template>

<style scoped>
.header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }
.header h1 { margin: 0; font-size: 22px; }
.state { padding: 40px; text-align: center; color: #6b7280; background: #fff; border: 1px dashed #d1d5db; border-radius: 8px; }
.state--error { color: #b91c1c; border-color: #fecaca; background: #fef2f2; }
.table { width: 100%; border-collapse: collapse; font-size: 14px; background: #fff; border: 1px solid #d1d5db; }
.table th, .table td { padding: 12px; border-bottom: 1px solid #e5e7eb; text-align: left; }
.table th { background: #f3f4f6; font-weight: 600; }
.btn { padding: 8px 16px; border-radius: 6px; border: 1px solid #d1d5db; background: #fff; cursor: pointer; }
.btn--primary { background: #2563eb; color: #fff; border-color: #2563eb; }
.link { border: none; background: none; cursor: pointer; text-decoration: underline; color: #2563eb; }
.link--success { color: #16a34a; }
</style>
