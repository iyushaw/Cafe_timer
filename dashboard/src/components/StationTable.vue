<template>
  <div class="h-full flex flex-col">
    <div class="px-3 py-3 border-b shrink-0" :class="isDark ? 'border-slate-700' : 'border-gray-200'">
      <input v-model="filter"
        placeholder="Search stations…"
        class="w-full border rounded-lg px-3 py-1.5 text-sm"
        :class="isDark ? 'bg-slate-800 border-slate-600 text-white placeholder:text-slate-400' : 'bg-white border-gray-300'" />
    </div>
    <div class="flex-1 overflow-y-auto">
      <button
        v-for="s in filtered"
        :key="s.id"
        @click="$emit('select', s.id)"
        class="w-full text-left px-3 py-2.5 border-b transition-colors"
        :class="[
          isDark
            ? 'border-slate-700/50 hover:bg-slate-800'
            : 'border-gray-100 hover:bg-gray-50',
          s.id === selectedId
            ? (isDark ? 'bg-slate-800 border-l-2 border-l-blue-500' : 'bg-blue-50 border-l-2 border-l-blue-500')
            : 'border-l-2 border-l-transparent',
        ]"
      >
        <div class="flex items-center justify-between">
          <div class="flex items-center gap-2 min-w-0">
            <span class="w-2 h-2 rounded-full shrink-0" :class="statusDot(s.status)"></span>
            <span class="text-sm font-medium truncate">{{ s.label }}</span>
          </div>
          <span class="text-[10px] font-mono shrink-0 ml-2" :class="isDark ? 'text-slate-500' : 'text-gray-400'">{{ s.id }}</span>
        </div>
        <div class="flex items-center gap-2 mt-1">
          <span class="text-[11px] font-medium px-1.5 py-0.5 rounded-full" :class="statusBadge(s.status)">
            {{ statusLabel(s.status) }}
          </span>
          <span v-if="s.user" class="text-[11px] text-gray-400 truncate">{{ s.user }}</span>
          <span class="text-[11px] text-gray-500 ml-auto font-mono">{{ s.cpu }}% / {{ s.ram }}%</span>
        </div>
      </button>
      <div v-if="filtered.length === 0" class="text-sm text-gray-400 text-center py-8">No stations match</div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'

const props = defineProps({
  stations: { type: Array, default: () => [] },
  selectedId: { type: String, default: null },
  isDark: { type: Boolean, default: true },
})

defineEmits(['select'])

const filter = ref('')

const filtered = computed(() => {
  if (!filter.value) return props.stations
  const q = filter.value.toLowerCase()
  return props.stations.filter(
    s => s.label.toLowerCase().includes(q) || s.id.toLowerCase().includes(q) || (s.user && s.user.toLowerCase().includes(q)),
  )
})

function statusDot(status) {
  const map = { ready: 'bg-emerald-500 status-pulse', active: 'bg-blue-500', locked: 'bg-red-500', recovery: 'bg-amber-500', offline: 'bg-gray-400' }
  return map[status] || 'bg-gray-400'
}
function statusLabel(status) {
  const map = { ready: 'Ready', active: 'Active', locked: 'Locked', recovery: 'Cleaning', offline: 'Offline' }
  return map[status] || status
}
function statusBadge(status) {
  const map = {
    ready: 'bg-emerald-100 text-emerald-700 dark:bg-emerald-900/30 dark:text-emerald-400',
    active: 'bg-blue-100 text-blue-700 dark:bg-blue-900/30 dark:text-blue-400',
    locked: 'bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-400',
    recovery: 'bg-amber-100 text-amber-700 dark:bg-amber-900/30 dark:text-amber-400',
    offline: 'bg-gray-100 text-gray-500 dark:bg-slate-700 dark:text-slate-400',
  }
  return map[status] || ''
}
</script>
