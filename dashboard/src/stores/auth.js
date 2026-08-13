import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export const useAuthStore = defineStore('auth', () => {
  const tlsVerified = ref(false)
  const checking = ref(true)
  const currentUser = ref(null)

  const status = computed(() => {
    if (checking.value) return 'waiting-cert'
    if (!tlsVerified.value) return 'no-cert'
    return 'authenticated'
  })

  const role = computed(() => currentUser.value?.role || null)

  const isAdmin = computed(() => role.value === 'admin')
  const isOperator = computed(() => role.value === 'operator')
  const isViewer = computed(() => role.value === 'viewer')

  function hasRole(...roles) {
    return roles.includes(role.value)
  }

  async function verifyTls() {
    checking.value = true
    try {
      const res = await fetch('/api/agents', { signal: AbortSignal.timeout(3000) })
      tlsVerified.value = res.ok
      if (res.ok) {
        await fetchCurrentUser()
      }
    } catch {
      tlsVerified.value = false
    } finally {
      checking.value = false
    }
  }

  async function fetchCurrentUser() {
    try {
      const res = await fetch('/api/users/me')
      if (res.ok) {
        currentUser.value = await res.json()
      }
    } catch {
      currentUser.value = null
    }
  }

  return {
    tlsVerified, checking, status, currentUser,
    role, isAdmin, isOperator, isViewer,
    hasRole, verifyTls, fetchCurrentUser,
  }
})
