import { defineStore } from 'pinia'
import { getEquipment } from '@/api/equipment'

export const useEquipmentStore = defineStore('equipment', {
  state: () => ({
    items: [],
    total: 0,
    loading: false,
    error: null,
    filters: {
      q: '',
      status: '',
      laboratory_id: '', // '' = без фильтра
    },
    sort: 'inventory_number',
    order: 'asc',
    page: 1,
    per_page: 10,
  }),

  actions: {
    async fetchEquipment() {
      this.loading = true
      this.error = null
      try {
        const params = {
          q: this.filters.q,
          status: this.filters.status,
          laboratory_id:
            this.filters.laboratory_id === '' ? null : Number(this.filters.laboratory_id),
          sort: this.sort,
          order: this.order,
          page: this.page,
          per_page: this.per_page,
        }
        const result = await getEquipment(params)
        this.items = result.items
        this.total = result.total
      } catch (e) {
        this.error = e.message || 'Не удалось загрузить список'
      } finally {
        this.loading = false
      }
    },

    resetFilters() {
      this.filters = { q: '', status: '', laboratory_id: '' }
      this.page = 1
      return this.fetchEquipment()
    },
  },
})
