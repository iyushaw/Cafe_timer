<template>
  <div class="rounded-xl border p-4 transition-colors"
       :class="$props.theme === 'dark' ? 'bg-gray-900 border-gray-700' : 'bg-white border-gray-200'">
    <div class="flex items-center justify-between mb-4">
      <h2 class="text-lg font-semibold">Real-Time Canvas</h2>
      <span class="text-sm text-gray-500">{{ $props.agents.length }} workstation(s)</span>
    </div>
    <div class="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-6 gap-3">
      <div v-for="agent in $props.agents" :key="agent.id"
           @click="selected = agent.id"
           class="relative rounded-lg border p-3 cursor-pointer transition-all hover:shadow-md"
           :class="[
             $props.theme === 'dark' ? 'border-gray-600 hover:border-blue-500' : 'border-gray-200 hover:border-blue-400',
             selected === agent.id ? 'ring-2 ring-blue-500' : '',
             agent.connection_state === 'connected' ? '' : 'opacity-50',
           ]">
        <div class="flex items-center justify-between mb-2">
          <span class="text-xs font-medium truncate">{{ agent.hostname || agent.id.slice(0, 8) }}</span>
          <span class="w-2 h-2 rounded-full"
                :class="agent.connection_state === 'connected' ? 'bg-green-500' : 'bg-gray-400'"></span>
        </div>
        <div class="space-y-1 text-xs text-gray-500">
          <div class="flex justify-between">
            <span>CPU</span>
            <span>{{ (agent.cpu_percent || 0).toFixed(1) }}%</span>
          </div>
          <div class="w-full bg-gray-200 rounded-full h-1.5">
            <div class="bg-blue-500 h-1.5 rounded-full" :style="{ width: Math.min((agent.cpu_percent || 0), 100) + '%' }"></div>
          </div>
          <div class="flex justify-between mt-1">
            <span>RAM</span>
            <span>{{ (agent.ram_percent || 0).toFixed(1) }}%</span>
          </div>
          <div class="w-full bg-gray-200 rounded-full h-1.5">
            <div class="bg-purple-500 h-1.5 rounded-full" :style="{ width: Math.min((agent.ram_percent || 0), 100) + '%' }"></div>
          </div>
          <div class="mt-1 truncate">{{ agent.active_user || 'No user' }}</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const props = defineProps({
  agents: { type: Array, default: () => [] },
  theme: { type: String, default: 'light' },
})

const selected = ref(null)
</script>
