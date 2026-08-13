<template>
  <div class="h-full flex flex-col">
    <!-- Toolbar -->
    <div class="flex items-center justify-between mb-4 shrink-0">
      <input v-model="store.search" placeholder="Search users…"
        class="w-full max-w-sm border rounded-lg px-3 py-2 text-sm"
        :class="isDark ? 'bg-slate-800 border-slate-600 text-white placeholder:text-slate-400' : 'bg-white border-gray-300'" />
      <button @click="store.openForm()"
        class="ml-3 px-4 py-2 rounded-lg text-sm font-semibold text-white bg-blue-600 hover:bg-blue-700 transition-colors shrink-0">
        + New User
      </button>
    </div>

    <!-- Table -->
    <div class="flex-1 overflow-auto rounded-xl border" :class="isDark ? 'border-slate-700' : 'border-gray-200'">
      <table class="w-full text-sm">
        <thead class="sticky top-0" :class="isDark ? 'bg-slate-800 text-slate-300' : 'bg-gray-50 text-gray-600'">
          <tr>
            <th class="text-left px-4 py-3 font-medium">Client ID</th>
            <th class="text-left px-4 py-3 font-medium">Name</th>
            <th class="text-left px-4 py-3 font-medium hidden md:table-cell">Email</th>
            <th class="text-center px-4 py-3 font-medium">Role</th>
            <th class="text-center px-4 py-3 font-medium hidden lg:table-cell">Project</th>
            <th class="text-right px-4 py-3 font-medium">Actions</th>
          </tr>
        </thead>
        <tbody class="divide-y" :class="isDark ? 'divide-slate-700' : 'divide-gray-200'">
          <tr v-for="u in filtered" :key="u.id"
            :class="isDark ? 'hover:bg-slate-800/50' : 'hover:bg-gray-50'"
            class="transition-colors">
            <td class="px-4 py-3 font-mono text-xs truncate max-w-[180px] lg:max-w-[240px]">{{ u.client_id }}</td>
            <td class="px-4 py-3 font-medium">{{ u.display_name }}</td>
            <td class="px-4 py-3 text-gray-500 dark:text-slate-400 hidden md:table-cell">{{ u.email || '—' }}</td>
            <td class="px-4 py-3 text-center">
              <span class="text-[11px] font-medium px-2 py-0.5 rounded-full" :class="roleBadge(u.role)">{{ u.role }}</span>
            </td>
            <td class="px-4 py-3 text-center font-mono text-xs text-gray-400 hidden lg:table-cell">{{ u.project_id || '—' }}</td>
            <td class="px-4 py-3 text-right">
              <button @click="store.openForm(u)" class="text-xs text-blue-500 hover:text-blue-400 mr-3">Edit</button>
              <button @click="confirmDelete(u)" class="text-xs text-red-500 hover:text-red-400">Delete</button>
            </td>
          </tr>
          <tr v-if="filtered.length === 0">
            <td colspan="6" class="px-4 py-8 text-center text-gray-400">No users found</td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- CRUD Sidebar -->
    <Transition name="slide">
      <div v-if="store.showForm" class="fixed inset-0 z-50 flex justify-end">
        <div class="absolute inset-0 bg-black/30" @click="store.closeForm()"></div>
        <div class="relative w-full max-w-lg bg-white dark:bg-slate-800 border-l border-slate-700 shadow-xl flex flex-col">
          <!-- Header -->
          <div class="flex items-center justify-between px-6 h-16 border-b shrink-0" :class="isDark ? 'border-slate-700' : 'border-gray-200'">
            <h3 class="text-lg font-semibold">{{ isEditing ? 'Edit User' : 'New User' }}</h3>
            <button @click="store.closeForm()" class="p-1 rounded hover:bg-gray-100 dark:hover:bg-slate-700">&times;</button>
          </div>
          <!-- Form -->
          <form @submit.prevent="handleSubmit" class="flex-1 overflow-y-auto p-6 space-y-5">
            <div>
              <label class="block text-xs font-semibold uppercase tracking-wider text-gray-400 mb-1.5">Client ID *</label>
              <input v-model="form.client_id" required
                class="w-full border rounded-lg px-3 py-2 text-sm font-mono"
                :class="isDark ? 'bg-slate-700 border-slate-600 text-white' : 'bg-white border-gray-300'" />
              <p class="text-[10px] text-gray-400 mt-1">e.g. <code>CN=user,OU=EEO,O=Cafe</code></p>
            </div>
            <div class="grid grid-cols-2 gap-4">
              <div>
                <label class="block text-xs font-semibold uppercase tracking-wider text-gray-400 mb-1.5">Display Name *</label>
                <input v-model="form.display_name" required
                  class="w-full border rounded-lg px-3 py-2 text-sm"
                  :class="isDark ? 'bg-slate-700 border-slate-600 text-white' : 'bg-white border-gray-300'" />
              </div>
              <div>
                <label class="block text-xs font-semibold uppercase tracking-wider text-gray-400 mb-1.5">Email</label>
                <input v-model="form.email" type="email"
                  class="w-full border rounded-lg px-3 py-2 text-sm"
                  :class="isDark ? 'bg-slate-700 border-slate-600 text-white' : 'bg-white border-gray-300'" />
              </div>
            </div>
            <div v-if="!isEditing">
              <label class="block text-xs font-semibold uppercase tracking-wider text-gray-400 mb-1.5">Password</label>
              <input v-model="form.password" type="password" placeholder="Leave blank for cert-only auth"
                class="w-full border rounded-lg px-3 py-2 text-sm"
                :class="isDark ? 'bg-slate-700 border-slate-600 text-white placeholder:text-slate-400' : 'bg-white border-gray-300'" />
            </div>
            <div class="grid grid-cols-2 gap-4">
              <div>
                <label class="block text-xs font-semibold uppercase tracking-wider text-gray-400 mb-1.5">Role</label>
                <select v-model="form.role"
                  class="w-full border rounded-lg px-3 py-2 text-sm"
                  :class="isDark ? 'bg-slate-700 border-slate-600 text-white' : 'bg-white border-gray-300'">
                  <option v-for="r in store.roles" :key="r" :value="r">{{ r }}</option>
                </select>
              </div>
              <div>
                <label class="block text-xs font-semibold uppercase tracking-wider text-gray-400 mb-1.5">Project ID</label>
                <input v-model="form.project_id" placeholder="e.g. proj-downtown"
                  class="w-full border rounded-lg px-3 py-2 text-sm font-mono"
                  :class="isDark ? 'bg-slate-700 border-slate-600 text-white placeholder:text-slate-400' : 'bg-white border-gray-300'" />
              </div>
            </div>
            <div class="flex gap-3 pt-4 border-t" :class="isDark ? 'border-slate-700' : 'border-gray-200'">
              <button type="submit"
                class="flex-1 py-2.5 rounded-lg text-sm font-semibold text-white bg-blue-600 hover:bg-blue-700 transition-colors">
                {{ isEditing ? 'Update' : 'Create' }}
              </button>
              <button type="button" @click="store.closeForm()"
                class="flex-1 py-2.5 rounded-lg text-sm font-semibold transition-colors"
                :class="isDark ? 'bg-slate-700 text-slate-300 hover:bg-slate-600' : 'bg-gray-100 text-gray-600 hover:bg-gray-200'">
                Cancel
              </button>
            </div>
          </form>
        </div>
      </div>
    </Transition>

    <!-- Delete confirmation -->
    <div v-if="deleting" class="fixed inset-0 z-50 flex items-center justify-center">
      <div class="absolute inset-0 bg-black/40" @click="deleting = null"></div>
      <div class="relative bg-white dark:bg-slate-800 rounded-xl p-6 max-w-sm w-full mx-4 shadow-xl border" :class="isDark ? 'border-slate-700' : 'border-gray-200'">
        <h3 class="text-lg font-semibold mb-2">Delete User</h3>
        <p class="text-sm text-gray-400 mb-1">Remove <strong>{{ deleting.display_name }}</strong>?</p>
        <p class="text-xs text-gray-500 mb-5">This action is logged for audit. It cannot be undone.</p>
        <div class="flex gap-3">
          <button @click="doDelete"
            class="flex-1 py-2 rounded-lg text-sm font-semibold text-white bg-red-600 hover:bg-red-700">
            Delete
          </button>
          <button @click="deleting = null"
            class="flex-1 py-2 rounded-lg text-sm font-semibold transition-colors"
            :class="isDark ? 'bg-slate-700 text-slate-300 hover:bg-slate-600' : 'bg-gray-100 text-gray-600 hover:bg-gray-200'">
            Cancel
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, reactive, ref, watch } from 'vue'
import { useUserStore } from '../stores/users'

const props = defineProps({
  isDark: { type: Boolean, default: true },
})

const store = useUserStore()

const filtered = computed(() => {
  if (!store.search) return store.users
  const q = store.search.toLowerCase()
  return store.users.filter(u =>
    u.client_id.toLowerCase().includes(q) ||
    u.display_name.toLowerCase().includes(q) ||
    (u.email && u.email.toLowerCase().includes(q)),
  )
})

const isEditing = computed(() => !!store.editing)

const form = reactive({
  client_id: '',
  display_name: '',
  email: '',
  password: '',
  role: 'operator',
  project_id: '',
})

watch(() => store.editing, (u) => {
  if (u) {
    form.client_id = u.client_id || ''
    form.display_name = u.display_name || ''
    form.email = u.email || ''
    form.password = ''
    form.role = u.role || 'operator'
    form.project_id = u.project_id || ''
  } else {
    form.client_id = ''
    form.display_name = ''
    form.email = ''
    form.password = ''
    form.role = 'operator'
    form.project_id = ''
  }
})

function roleBadge(role) {
  if (role === 'admin') return 'bg-purple-100 text-purple-700 dark:bg-purple-900/30 dark:text-purple-400'
  if (role === 'operator') return 'bg-blue-100 text-blue-700 dark:bg-blue-900/30 dark:text-blue-400'
  return 'bg-gray-100 text-gray-600 dark:bg-slate-700 dark:text-slate-300'
}

const deleting = ref(null)

function confirmDelete(user) {
  deleting.value = user
}

async function doDelete() {
  if (deleting.value) {
    await store.remove(deleting.value.id)
    deleting.value = null
  }
}

async function handleSubmit() {
  const data = {
    client_id: form.client_id,
    display_name: form.display_name,
    email: form.email || null,
    role: form.role,
    project_id: form.project_id || null,
  }
  if (!isEditing.value && form.password) {
    data.password = form.password
  }
  if (isEditing.value) {
    await store.update(store.editing.id, data)
  } else {
    await store.create(data)
  }
  store.closeForm()
}
</script>

<style scoped>
.slide-enter-active,
.slide-leave-active {
  transition: transform 0.25s ease;
}
.slide-enter-from,
.slide-leave-to {
  transform: translateX(100%);
}
</style>
