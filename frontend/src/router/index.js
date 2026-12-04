import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  { path: '/', redirect: '/equipment' },
  {
    path: '/equipment',
    name: 'equipment-list',
    component: () => import('@/views/EquipmentListView.vue'),
    meta: { title: 'Оборудование' },
  },
  {
    path: '/equipment/new',
    name: 'equipment-create',
    component: () => import('@/views/EquipmentCreateView.vue'),
    meta: { title: 'Новое оборудование' },
  },
  {
    path: '/equipment/:id',
    name: 'equipment-detail',
    component: () => import('@/views/EquipmentDetailView.vue'),
    props: true,
    meta: { title: 'Карточка оборудования' },
  },
  {
    path: '/equipment/:id/edit',
    name: 'equipment-edit',
    component: () => import('@/views/EquipmentEditView.vue'),
    props: true,
    meta: { title: 'Редактирование оборудования' },
  },
  {
    path: '/materials',
    name: 'materials',
    component: () => import('@/views/MaterialsListView.vue'),
    meta: { title: 'Материалы' },
  },
  {
    path: '/requests',
    name: 'requests',
    component: () => import('@/views/RequestsListView.vue'),
    meta: { title: 'Заявки' },
  },
  {
    path: '/requests/new',
    name: 'request-create',
    component: () => import('@/views/RequestCreateView.vue'),
    meta: { title: 'Новая заявка' },
  },
  {
    path: '/analytics',
    name: 'analytics',
    component: () => import('@/views/AnalyticsView.vue'),
    meta: { title: 'Аналитика' },
  },
  {
    path: '/login',
    name: 'login',
    component: () => import('@/views/LoginView.vue'),
    meta: { title: 'Вход' },
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'not-found',
    component: () => import('@/views/NotFoundView.vue'),
    meta: { title: 'Страница не найдена' },
  },
]

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes,
  scrollBehavior() {
    return { top: 0 }
  },
})

router.afterEach((to) => {
  const base = 'АС «ЛабУчёт»'
  document.title = to.meta?.title ? `${to.meta.title} — ${base}` : base
})

router.beforeEach((to, from) => {
  const token = localStorage.getItem('token')
  const role = localStorage.getItem('userRole')

  // Если не авторизован и идет не на страницу входа
  if (!token && to.name !== 'login' && to.name !== 'not-found') {
    return { name: 'login' }
  }
  
  // Если авторизован, но пытается зайти на страницы создания/редактирования (только для head)
  if (token && role !== 'head' && (to.name === 'equipment-create' || to.name === 'equipment-edit')) {
    return { name: 'equipment-list' }
  }

  // Всё ок, пропускаем (return true или ничего не возвращать)
  return true
})


export default router
