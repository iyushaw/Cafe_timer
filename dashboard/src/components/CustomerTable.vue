<template>
  <div>
    <!-- Search -->
    <div class="mb-4">
      <input v-model="store.search" placeholder="Search customers…"
        class="w-full max-w-sm border rounded-lg px-3 py-2 text-sm"
        :class="isDark ? 'bg-slate-800 border-slate-600 text-white placeholder:text-slate-400' : 'bg-white border-gray-300'" />
    </div>

    <!-- Table -->
    <div class="overflow-x-auto rounded-xl border" :class="isDark ? 'border-slate-700' : 'border-gray-200'">
      <table class="w-full text-sm">
        <thead>
          <tr :class="isDark ? 'bg-slate-800 text-slate-300' : 'bg-gray-50 text-gray-600'">
            <th class="text-left px-4 py-3 font-medium">Name</th>
            <th class="text-left px-4 py-3 font-medium">Email</th>
            <th class="text-center px-4 py-3 font-medium">Sessions</th>
            <th class="text-right px-4 py-3 font-medium">Total Spent</th>
          </tr>
        </thead>
        <tbody class="divide-y" :class="isDark ? 'divide-slate-700' : 'divide-gray-200'">
          <tr v-for="c in filtered" :key="c.id"
            :class="isDark ? 'hover:bg-slate-800/50' : 'hover:bg-gray-50'"
            class="transition-colors">
            <td class="px-4 py-3 font-medium">{{ c.name }}</td>
            <td class="px-4 py-3 text-gray-500 dark:text-slate-400">{{ c.email }}</td>
            <td class="px-4 py-3 text-center">{{ c.sessions }}</td>
            <td class="px-4 py-3 text-right font-mono">${{ (c.spent / 100).toFixed(2) }}</td>
          </tr>
          <tr v-if="filtered.length === 0">
            <td colspan="4" class="px-4 py-8 text-center text-gray-400">No customers found</td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useCustomerStore } from '../stores/customers'

const props = defineProps({
  isDark: { type: Boolean, default: true },
})

const store = useCustomerStore()

const filtered = computed(() => {
  if (!store.search) return store.customers
  const q = store.search.toLowerCase()
  return store.customers.filter(c =>
    c.name.toLowerCase().includes(q) || c.email.toLowerCase().includes(q),
  )
})
</script>
