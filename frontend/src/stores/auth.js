import { defineStore } from 'pinia'
import { ref } from 'vue'
import { apiClient } from '@/api/client'

export const useAuthStore = defineStore('auth', () => {
  const token = ref(localStorage.getItem('token') || null)
  const userRole = ref(localStorage.getItem('userRole') || null)
  const userName = ref(localStorage.getItem('userName') || null)

  async function login(username, password) {
    const response = await apiClient('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ username, password }),
    })

    token.value = response.access_token
    userRole.value = response.role
    userName.value = response.full_name

    localStorage.setItem('token', token.value)
    localStorage.setItem('userRole', userRole.value)
    localStorage.setItem('userName', userName.value)
  }

  function logout() {
    token.value = null
    userRole.value = null
    userName.value = null
    localStorage.removeItem('token')
    localStorage.removeItem('userRole')
    localStorage.removeItem('userName')
  }

  return { token, userRole, userName, login, logout }
})
