<template>
  <div class="rounded-xl border p-4 transition-colors"
       :class="$props.theme === 'dark' ? 'bg-gray-900 border-gray-700' : 'bg-white border-gray-200'">
    <h2 class="text-lg font-semibold mb-3">Overview</h2>
    <div class="space-y-3">
      <div class="flex justify-between items-center">
        <span class="text-sm text-gray-500">Total</span>
        <span class="text-2xl font-bold">{{ $props.agents.length }}</span>
      </div>
      <div class="flex justify-between items-center">
        <span class="text-sm text-gray-500">Online</span>
        <span class="text-2xl font-bold text-green-600">{{ online }}</span>
      </div>
      <div class="flex justify-between items-center">
        <span class="text-sm text-gray-500">Offline</span>
        <span class="text-2xl font-bold text-gray-400">{{ offline }}</span>
      </div>
      <div class="flex justify-between items-center">
        <span class="text-sm text-gray-500">Active Users</span>
        <span class="text-2xl font-bold">{{ activeUsers }}</span>
      </div>
      <div class="flex justify-between items-center pt-2 border-t"
           :class="$props.theme === 'dark' ? 'border-gray-700' : 'border-gray-200'">
        <span class="text-sm text-gray-500">Avg CPU</span>
        <span class="text-lg font-semibold">{{ avgCpu.toFixed(1) }}%</span>
      </div>
      <div class="flex justify-between items-center">
        <span class="text-sm text-gray-500">Avg RAM</span>
        <span class="text-lg font-semibold">{{ avgRam.toFixed(1) }}%</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  agents: { type: Array, default: () => [] },
  theme: { type: String, default: 'light' },
})

const online = computed(() => props.agents.filter(a => a.connection_state === 'connected').length)
const offline = computed(() => props.agents.length - online.value)
const activeUsers = computed(() => props.agents.filter(a => a.active_user && a.active_user !== 'unknown').length)
const avgCpu = computed(() => {
  const vals = props.agents.map(a => a.cpu_percent || 0)
  return vals.length ? vals.reduce((a, b) => a + b, 0) / vals.length : 0
})
const avgRam = computed(() => {
  const vals = props.agents.map(a => a.ram_percent || 0)
  return vals.length ? vals.reduce((a, b) => a + b, 0) / vals.length : 0
})
</script>
