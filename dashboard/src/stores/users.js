import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useUserStore = defineStore('users', () => {
  const users = ref([])
  const search = ref('')
  const loading = ref(false)
  const editing = ref(null)
  const showForm = ref(false)

  const roles = ['admin', 'operator', 'viewer']

  async function fetchAll() {
    loading.value = true
    try {
      const res = await fetch('/api/users')
      if (res.ok) {
        users.value = await res.json()
      }
    } catch {
      // fallback mock data when backend is unreachable
      seedMock()
    } finally {
      loading.value = false
    }
  }

  function seedMock() {
    users.value = [
      { id: '1', client_id: 'CN=admin,OU=EEO,O=Cafe', display_name: 'Admin User', email: 'admin@cafe.local', role: 'admin', project_id: null, created_at: '2026-01-01T00:00:00Z' },
      { id: '2', client_id: 'CN=operator-1,OU=EEO,O=Cafe', display_name: 'Alice Operator', email: 'alice@cafe.local', role: 'operator', project_id: 'proj-downtown', created_at: '2026-02-15T00:00:00Z' },
      { id: '3', client_id: 'CN=viewer-1,OU=EEO,O=Cafe', display_name: 'Bob Viewer', email: 'bob@cafe.local', role: 'viewer', project_id: 'proj-uptown', created_at: '2026-03-01T00:00:00Z' },
    ]
  }

  async function create(data) {
    try {
      const res = await fetch('/api/users', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data),
      })
      if (res.ok) {
        const created = await res.json()
        users.value.unshift(created)
        return created
      }
    } catch { /* offline */ }
    // fallback: optimistically add
    const mock = { id: crypto.randomUUID(), ...data, created_at: new Date().toISOString() }
    users.value.unshift(mock)
    return mock
  }

  async function update(id, data) {
    try {
      const res = await fetch(`/api/users/${id}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data),
      })
      if (res.ok) {
        const updated = await res.json()
        const idx = users.value.findIndex(u => u.id === id)
        if (idx >= 0) users.value[idx] = updated
        return updated
      }
    } catch { /* offline */ }
    const idx = users.value.findIndex(u => u.id === id)
    if (idx >= 0) Object.assign(users.value[idx], data)
    return users.value[idx]
  }

  async function remove(id) {
    try {
      await fetch(`/api/users/${id}`, { method: 'DELETE' })
    } catch { /* offline */ }
    users.value = users.value.filter(u => u.id !== id)
  }

  function openForm(user = null) {
    editing.value = user ? { ...user } : null
    showForm.value = true
  }

  function closeForm() {
    showForm.value = false
    editing.value = null
  }

  return {
    users, search, loading, editing, showForm, roles,
    fetchAll, seedMock, create, update, remove, openForm, closeForm,
  }
})
