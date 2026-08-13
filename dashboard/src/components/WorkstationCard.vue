<template>
  <button
    @click="$emit('select', station)"
    class="workstation-card w-full text-left cursor-pointer"
    :class="isDark ? 'bg-slate-800/50 border-slate-700 hover:border-blue-500' : 'bg-white border-gray-200 hover:border-blue-400'"
  >
    <!-- Computer icon + label -->
    <div class="flex flex-col items-center py-3">
      <div class="relative mb-2">
        <svg class="w-16 h-16" :class="iconColor" viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="1.5">
          <rect x="6" y="8" width="36" height="24" rx="2" />
          <line x1="16" y1="36" x2="32" y2="36" />
          <line x1="14" y1="40" x2="34" y2="40" />
          <line x1="24" y1="36" x2="24" y2="40" />
          <line x1="10" y1="14" x2="22" y2="14" />
          <line x1="10" y1="18" x2="18" y2="18" />
          <line x1="10" y1="22" x2="26" y2="22" />
        </svg>
        <span class="absolute top-0 right-0 w-3.5 h-3.5 rounded-full border-2"
          :class="[statusDot, isDark ? 'border-slate-800' : 'border-white']">
        </span>
      </div>
      <span class="text-sm font-semibold">{{ station.label }}</span>
      <span class="text-[11px] font-mono mt-0.5" :class="isDark ? 'text-slate-500' : 'text-gray-400'">
        {{ station.id }}
      </span>
    </div>

    <!-- Status badge -->
    <div class="text-center mb-3">
      <span class="text-[11px] font-medium px-2 py-0.5 rounded-full" :class="statusBadge">
        {{ statusLabel }}
      </span>
    </div>

    <!-- Mini CPU/RAM -->
    <div class="space-y-1.5 mb-3 px-1">
      <div class="flex justify-between text-[10px]">
        <span class="text-gray-400">CPU</span>
        <span class="font-mono">{{ station.cpu }}%</span>
      </div>
      <div class="w-full h-1 rounded-full bg-gray-200 dark:bg-slate-700">
        <div class="h-1 rounded-full bg-blue-500 transition-all duration-700" :style="{ width: station.cpu + '%' }"></div>
      </div>
      <div class="flex justify-between text-[10px]">
        <span class="text-gray-400">RAM</span>
        <span class="font-mono">{{ station.ram }}%</span>
      </div>
      <div class="w-full h-1 rounded-full bg-gray-200 dark:bg-slate-700">
        <div class="h-1 rounded-full bg-purple-500 transition-all duration-700" :style="{ width: station.ram + '%' }"></div>
      </div>
    </div>

    <div v-if="station.user" class="text-[10px] text-gray-400 text-center truncate">
      👤 {{ station.user }}
    </div>

    <!-- Quick actions -->
    <div class="flex gap-1 mt-3">
      <button @click.stop="$emit('command', { stationId: station.id, action: 'LOCK' })"
        class="flex-1 text-[10px] py-1.5 rounded-md font-medium transition-colors"
        :class="isDark ? 'bg-red-900/30 text-red-400 hover:bg-red-900/50' : 'bg-red-50 text-red-600 hover:bg-red-100'">
        LOCK
      </button>
      <button @click.stop="$emit('command', { stationId: station.id, action: 'UNLOCK' })"
        class="flex-1 text-[10px] py-1.5 rounded-md font-medium transition-colors"
        :class="isDark ? 'bg-green-900/30 text-green-400 hover:bg-green-900/50' : 'bg-green-50 text-green-600 hover:bg-green-100'">
        UNLOCK
      </button>
      <button @click.stop="$emit('command', { stationId: station.id, action: 'REBOOT' })"
        class="flex-1 text-[10px] py-1.5 rounded-md font-medium transition-colors"
        :class="isDark ? 'bg-slate-700 text-slate-300 hover:bg-slate-600' : 'bg-gray-100 text-gray-600 hover:bg-gray-200'">
        REBOOT
      </button>
    </div>
  </button>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  station: { type: Object, required: true },
  isDark: { type: Boolean, default: true },
})

defineEmits(['select', 'command'])

const iconColor = computed(() => {
  const map = {
    ready: 'text-emerald-500',
    active: 'text-blue-500',
    locked: 'text-red-500',
    recovery: 'text-amber-500',
    offline: 'text-gray-400',
  }
  return map[props.station.status] || 'text-gray-400'
})

const statusDot = computed(() => {
  const map = {
    ready: 'bg-emerald-500 status-pulse',
    active: 'bg-blue-500',
    locked: 'bg-red-500',
    recovery: 'bg-amber-500',
    offline: 'bg-gray-400',
  }
  return map[props.station.status] || 'bg-gray-400'
})

const statusLabel = computed(() => {
  const map = {
    ready: 'Ready for Use',
    active: 'In Use',
    locked: 'Locked',
    recovery: 'Cleaning…',
    offline: 'Offline',
  }
  return map[props.station.status] || props.station.status
})

const statusBadge = computed(() => {
  const map = {
    ready: 'bg-emerald-100 text-emerald-700 dark:bg-emerald-900/30 dark:text-emerald-400',
    active: 'bg-blue-100 text-blue-700 dark:bg-blue-900/30 dark:text-blue-400',
    locked: 'bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-400',
    recovery: 'bg-amber-100 text-amber-700 dark:bg-amber-900/30 dark:text-amber-400',
    offline: 'bg-gray-100 text-gray-500 dark:bg-slate-700 dark:text-slate-400',
  }
  return map[props.station.status] || ''
})
</script>
