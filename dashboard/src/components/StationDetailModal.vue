<template>
  <Teleport to="body">
    <!-- Backdrop -->
    <div v-if="station" @click="$emit('close')"
      class="fixed inset-0 z-40 bg-black/30 transition-opacity" />

    <!-- Side panel -->
    <div v-if="station"
      class="fixed top-0 right-0 z-50 h-full w-full max-w-lg shadow-2xl overflow-y-auto transition-transform duration-300"
      :class="isDark ? 'bg-slate-900 text-slate-100' : 'bg-white text-gray-900'">

      <!-- Header -->
      <div class="sticky top-0 z-10 flex items-center justify-between px-5 h-14 border-b"
        :class="isDark ? 'bg-slate-900 border-slate-700' : 'bg-white border-gray-200'">
        <div class="flex items-center gap-3">
          <span class="w-2.5 h-2.5 rounded-full" :class="statusDot"></span>
          <span class="font-semibold">{{ station.label }}</span>
          <span class="text-xs font-mono text-gray-400">{{ station.id }}</span>
        </div>
        <button @click="$emit('close')" class="p-1.5 rounded-lg hover:bg-gray-100 dark:hover:bg-slate-800">
          <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/>
          </svg>
        </button>
      </div>

      <div class="p-5 space-y-6">

        <!-- Section: gRPC Heartbeats (live CPU/RAM) -->
        <section>
          <h3 class="text-xs font-semibold uppercase tracking-wider text-gray-400 mb-3">Live Heartbeats</h3>
          <div class="rounded-xl border p-4 space-y-3"
            :class="isDark ? 'border-slate-700 bg-slate-800/30' : 'border-gray-200 bg-gray-50'">
            <div>
              <div class="flex justify-between text-sm mb-1">
                <span class="text-gray-400">CPU</span>
                <span class="font-mono font-bold text-blue-500">{{ station.cpu }}%</span>
              </div>
              <div class="w-full h-2 rounded-full bg-gray-200 dark:bg-slate-700">
                <div class="h-2 rounded-full bg-blue-500 transition-all duration-500" :style="{ width: station.cpu + '%' }"></div>
              </div>
            </div>
            <div>
              <div class="flex justify-between text-sm mb-1">
                <span class="text-gray-400">RAM</span>
                <span class="font-mono font-bold text-purple-500">{{ station.ram }}%</span>
              </div>
              <div class="w-full h-2 rounded-full bg-gray-200 dark:bg-slate-700">
                <div class="h-2 rounded-full bg-purple-500 transition-all duration-500" :style="{ width: station.ram + '%' }"></div>
              </div>
            </div>
            <div class="flex justify-between text-xs text-gray-400 pt-1 border-t"
              :class="isDark ? 'border-slate-700' : 'border-gray-200'">
              <span>Session: {{ fmtTime(station.sessionElapsed) }} / {{ fmtTime(station.sessionMax) }}</span>
              <span>{{ station.user || 'No user' }}</span>
            </div>
          </div>
        </section>

        <!-- Section: Interrogation Metadata -->
        <section>
          <h3 class="text-xs font-semibold uppercase tracking-wider text-gray-400 mb-3">Interrogation Metadata</h3>
          <div class="rounded-xl border divide-y text-sm"
            :class="isDark ? 'border-slate-700 divide-slate-700 bg-slate-800/30' : 'border-gray-200 divide-gray-200 bg-gray-50'">
            <div class="flex justify-between px-4 py-2.5">
              <span class="text-gray-400">OS</span>
              <span class="font-medium text-right">{{ station.interrogation.os }}</span>
            </div>
            <div class="flex justify-between px-4 py-2.5">
              <span class="text-gray-400">Kernel</span>
              <span class="font-mono text-xs">{{ station.interrogation.kernel }}</span>
            </div>
            <div class="flex justify-between px-4 py-2.5">
              <span class="text-gray-400">CPU</span>
              <span class="font-medium text-right text-xs">{{ station.interrogation.cpuModel }}</span>
            </div>
            <div class="flex justify-between px-4 py-2.5">
              <span class="text-gray-400">RAM</span>
              <span class="font-mono">{{ (station.interrogation.totalRamMb / 1024).toFixed(0) }} GB</span>
            </div>
            <div class="flex justify-between px-4 py-2.5">
              <span class="text-gray-400">Disk</span>
              <span class="font-medium text-right text-xs">{{ station.interrogation.diskInfo }}</span>
            </div>
            <div class="px-4 py-2.5">
              <span class="text-gray-400 block mb-1">Network</span>
              <div v-for="net in station.interrogation.networkInterfaces" :key="net.name"
                class="font-mono text-xs ml-2">
                {{ net.name }}: {{ net.ip }}
              </div>
            </div>
            <div class="px-4 py-2.5">
              <span class="text-gray-400 block mb-1">Software</span>
              <div class="flex flex-wrap gap-1">
                <span v-for="sw in station.interrogation.installedSoftware" :key="sw"
                  class="text-[10px] px-1.5 py-0.5 rounded"
                  :class="isDark ? 'bg-slate-700 text-slate-300' : 'bg-gray-200 text-gray-600'">
                  {{ sw }}
                </span>
              </div>
            </div>
          </div>
        </section>

        <!-- Section: Customer Database Record -->
        <section>
          <h3 class="text-xs font-semibold uppercase tracking-wider text-gray-400 mb-3">Customer Record</h3>
          <div class="rounded-xl border p-4"
            :class="isDark ? 'border-slate-700 bg-slate-800/30' : 'border-gray-200 bg-gray-50'">
            <div class="flex items-center gap-3 mb-3">
              <div class="w-10 h-10 rounded-full bg-blue-100 dark:bg-blue-900/50 flex items-center justify-center text-blue-600 dark:text-blue-400 font-bold text-sm">
                {{ station.customer.name.charAt(0) }}
              </div>
              <div>
                <div class="font-semibold">{{ station.customer.name }}</div>
                <div class="text-xs text-gray-400">{{ station.customer.email }}</div>
              </div>
            </div>
            <div class="grid grid-cols-3 gap-3 text-center">
              <div class="rounded-lg p-2" :class="isDark ? 'bg-slate-700/50' : 'bg-white'">
                <div class="text-lg font-bold">{{ station.customer.sessions }}</div>
                <div class="text-[10px] text-gray-400">Sessions</div>
              </div>
              <div class="rounded-lg p-2" :class="isDark ? 'bg-slate-700/50' : 'bg-white'">
                <div class="text-lg font-bold">${{ (station.customer.spent / 100).toFixed(0) }}</div>
                <div class="text-[10px] text-gray-400">Spent</div>
              </div>
              <div class="rounded-lg p-2" :class="isDark ? 'bg-slate-700/50' : 'bg-white'">
                <div class="text-lg font-bold">{{ station.customer.memberSince.slice(0, 4) }}</div>
                <div class="text-[10px] text-gray-400">Member</div>
              </div>
            </div>
            <div v-if="station.customer.notes" class="mt-3 text-xs italic text-gray-400">
              {{ station.customer.notes }}
            </div>
          </div>
        </section>

      </div>
    </div>
  </Teleport>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  station: { type: Object, default: null },
  isDark: { type: Boolean, default: true },
})

defineEmits(['close'])

const statusDot = computed(() => {
  const map = {
    ready: 'bg-emerald-500 status-pulse',
    active: 'bg-blue-500',
    locked: 'bg-red-500',
    recovery: 'bg-amber-500',
    offline: 'bg-gray-400',
  }
  return map[props.station?.status] || 'bg-gray-400'
})

function fmtTime(sec) {
  const m = Math.floor(sec / 60)
  const s = sec % 60
  return `${m.toString().padStart(2, '0')}:${s.toString().padStart(2, '0')}`
}
</script>
