<template>
  <div class="h-full overflow-y-auto p-5 space-y-5">

    <!-- Header -->
    <div class="flex items-start justify-between">
      <div class="flex items-center gap-3">
        <span class="w-3 h-3 rounded-full" :class="statusDot"></span>
        <div>
          <h2 class="text-lg font-bold">{{ s.label }}</h2>
          <div class="flex items-center gap-2 text-xs text-gray-400">
            <span class="font-mono">{{ s.id }}</span>
            <span>·</span>
            <span>{{ s.interrogation.os }}</span>
          </div>
        </div>
      </div>
      <div class="text-right text-xs text-gray-400">
        <div>Session</div>
        <div class="font-mono text-sm text-gray-300">{{ fmtTime(s.sessionElapsed) }} / {{ fmtTime(s.sessionMax) }}</div>
      </div>
    </div>

    <div class="grid grid-cols-2 gap-4">
      <!-- Live Telemetry -->
      <div class="rounded-xl border p-4" :class="isDark ? 'border-slate-700 bg-slate-800/30' : 'border-gray-200 bg-gray-50'">
        <h3 class="text-xs font-semibold uppercase tracking-wider text-gray-400 mb-3">Live Telemetry</h3>
        <div class="space-y-4">
          <div>
            <div class="flex justify-between text-sm mb-1">
              <span class="text-gray-400">CPU</span>
              <span class="font-mono font-bold text-lg" :class="cpuColor">{{ s.cpu }}%</span>
            </div>
            <div class="w-full h-3 rounded-full bg-gray-200 dark:bg-slate-700 overflow-hidden">
              <div class="h-3 rounded-full transition-all duration-700 ease-out" :class="cpuBarColor" :style="{ width: s.cpu + '%' }"></div>
            </div>
          </div>
          <div>
            <div class="flex justify-between text-sm mb-1">
              <span class="text-gray-400">RAM</span>
              <span class="font-mono font-bold text-lg" :class="ramColor">{{ s.ram }}%</span>
            </div>
            <div class="w-full h-3 rounded-full bg-gray-200 dark:bg-slate-700 overflow-hidden">
              <div class="h-3 rounded-full transition-all duration-700 ease-out" :class="ramBarColor" :style="{ width: s.ram + '%' }"></div>
            </div>
          </div>
          <div class="flex justify-between text-xs text-gray-400 pt-1 border-t" :class="isDark ? 'border-slate-700' : 'border-gray-200'">
            <span>{{ s.user || 'No active user' }}</span>
            <span>Uptime: {{ fmtTime(s.sessionElapsed) }}</span>
          </div>
        </div>
      </div>

      <!-- Customer Record -->
      <div class="rounded-xl border p-4" :class="isDark ? 'border-slate-700 bg-slate-800/30' : 'border-gray-200 bg-gray-50'">
        <h3 class="text-xs font-semibold uppercase tracking-wider text-gray-400 mb-3">Customer</h3>
        <div class="flex items-center gap-3 mb-3">
          <div class="w-10 h-10 rounded-full bg-blue-100 dark:bg-blue-900/50 flex items-center justify-center text-blue-600 dark:text-blue-400 font-bold">
            {{ s.customer.name.charAt(0) }}
          </div>
          <div>
            <div class="font-semibold text-sm">{{ s.customer.name }}</div>
            <div class="text-xs text-gray-400">{{ s.customer.email }}</div>
          </div>
        </div>
        <div class="grid grid-cols-3 gap-2 text-center">
          <div class="rounded-lg p-1.5" :class="isDark ? 'bg-slate-700/50' : 'bg-white'">
            <div class="text-base font-bold">{{ s.customer.sessions }}</div>
            <div class="text-[10px] text-gray-400">Sessions</div>
          </div>
          <div class="rounded-lg p-1.5" :class="isDark ? 'bg-slate-700/50' : 'bg-white'">
            <div class="text-base font-bold">${{ (s.customer.spent / 100).toFixed(0) }}</div>
            <div class="text-[10px] text-gray-400">Spent</div>
          </div>
          <div class="rounded-lg p-1.5" :class="isDark ? 'bg-slate-700/50' : 'bg-white'">
            <div class="text-base font-bold">{{ s.customer.memberSince.slice(0, 4) }}</div>
            <div class="text-[10px] text-gray-400">Member</div>
          </div>
        </div>
        <div v-if="s.customer.notes" class="mt-2 text-xs italic text-gray-400">{{ s.customer.notes }}</div>
      </div>
    </div>

    <!-- Screen Capture -->
    <div class="rounded-xl border p-4" :class="isDark ? 'border-slate-700 bg-slate-800/30' : 'border-gray-200 bg-gray-50'">
      <div class="flex items-center justify-between mb-3">
        <h3 class="text-xs font-semibold uppercase tracking-wider text-gray-400">Screen Capture</h3>
        <button @click="$emit('screenshot', s.id)"
          class="text-xs px-3 py-1 rounded-lg font-medium transition-colors"
          :class="isDark ? 'bg-blue-900/30 text-blue-400 hover:bg-blue-900/50' : 'bg-blue-50 text-blue-600 hover:bg-blue-100'">
          Refresh
        </button>
      </div>
      <div v-if="s.screenshot" class="rounded-lg overflow-hidden border" :class="isDark ? 'border-slate-700' : 'border-gray-200'">
        <img :src="s.screenshot" alt="Screen capture" class="w-full h-auto" />
      </div>
      <div v-else class="flex items-center justify-center h-40 rounded-lg border-2 border-dashed"
        :class="isDark ? 'border-slate-700 text-slate-500' : 'border-gray-300 text-gray-400'">
        <div class="text-center">
          <div class="text-2xl mb-1">🖵</div>
          <div class="text-xs">Click <strong>Refresh</strong> to request a framebuffer capture</div>
        </div>
      </div>
    </div>

    <!-- Control Panel -->
    <div class="rounded-xl border p-4" :class="isDark ? 'border-slate-700 bg-slate-800/30' : 'border-gray-200 bg-gray-50'">
      <h3 class="text-xs font-semibold uppercase tracking-wider text-gray-400 mb-3">Control Panel</h3>
      <div v-if="auth.hasRole('operator', 'admin')" class="flex flex-wrap gap-2">
        <button @click="$emit('command', { stationId: s.id, action: 'LOCK' })"
          class="px-5 py-2 rounded-lg text-sm font-semibold transition-colors"
          :class="isDark ? 'bg-red-900/40 text-red-400 hover:bg-red-900/60' : 'bg-red-50 text-red-600 hover:bg-red-100'">
          🔒 LOCK
        </button>
        <button @click="$emit('command', { stationId: s.id, action: 'UNLOCK' })"
          class="px-5 py-2 rounded-lg text-sm font-semibold transition-colors"
          :class="isDark ? 'bg-green-900/40 text-green-400 hover:bg-green-900/60' : 'bg-green-50 text-green-600 hover:bg-green-100'">
          🔓 UNLOCK
        </button>
        <button @click="$emit('command', { stationId: s.id, action: 'REBOOT' })"
          class="px-5 py-2 rounded-lg text-sm font-semibold transition-colors"
          :class="isDark ? 'bg-amber-900/40 text-amber-400 hover:bg-amber-900/60' : 'bg-amber-50 text-amber-600 hover:bg-amber-100'">
          🔄 REBOOT
        </button>
        <button @click="showScriptInput = !showScriptInput"
          class="px-5 py-2 rounded-lg text-sm font-semibold transition-colors"
          :class="isDark ? 'bg-slate-700 text-slate-300 hover:bg-slate-600' : 'bg-gray-100 text-gray-600 hover:bg-gray-200'">
          📜 EXECUTE SCRIPT
        </button>
      </div>
      <div v-if="showScriptInput && auth.hasRole('operator', 'admin')" class="mt-3">
        <textarea v-model="scriptPayload" rows="2" placeholder="Enter script or command…"
          class="w-full border rounded-lg px-3 py-2 text-sm font-mono"
          :class="isDark ? 'bg-slate-800 border-slate-600 text-white placeholder:text-slate-400' : 'bg-white border-gray-300'"></textarea>
        <button @click="runScript"
          class="mt-2 text-xs px-4 py-1.5 rounded-lg font-semibold text-white bg-blue-600 hover:bg-blue-700 transition-colors">
          Execute
        </button>
      </div>
      <div v-else-if="auth.role === 'viewer'" class="text-xs text-gray-400 italic py-2">
        Read-only — contact an operator or admin to perform actions on this station.
      </div>
    </div>

    <!-- Interrogation / Running Processes -->
    <div class="rounded-xl border p-4" :class="isDark ? 'border-slate-700 bg-slate-800/30' : 'border-gray-200 bg-gray-50'">
      <h3 class="text-xs font-semibold uppercase tracking-wider text-gray-400 mb-3">Evidence of Execution</h3>
      <div class="space-y-1">
        <div v-for="proc in s.processes" :key="proc"
          class="flex items-center gap-2 text-xs font-mono py-1 px-2 rounded"
          :class="isDark ? 'hover:bg-slate-700/50' : 'hover:bg-gray-100'">
          <span class="w-1.5 h-1.5 rounded-full bg-green-500 shrink-0"></span>
          <span>{{ proc }}</span>
        </div>
      </div>
    </div>

  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useAuthStore } from '../stores/auth'

const auth = useAuthStore()

const props = defineProps({
  station: { type: Object, default: null },
  isDark: { type: Boolean, default: true },
})

defineEmits(['command', 'screenshot'])

const showScriptInput = ref(false)
const scriptPayload = ref('')

const s = computed(() => props.station)

const statusDot = computed(() => {
  const map = {
    ready: 'bg-emerald-500 status-pulse',
    active: 'bg-blue-500',
    locked: 'bg-red-500',
    recovery: 'bg-amber-500',
    offline: 'bg-gray-400',
  }
  return map[s.value?.status] || 'bg-gray-400'
})

const cpuColor = computed(() => {
  if (!s.value) return ''
  const v = s.value.cpu
  if (v > 80) return 'text-red-500'
  if (v > 50) return 'text-amber-500'
  return 'text-emerald-500'
})
const cpuBarColor = computed(() => {
  if (!s.value) return ''
  const v = s.value.cpu
  if (v > 80) return 'bg-red-500'
  if (v > 50) return 'bg-amber-500'
  return 'bg-emerald-500'
})
const ramColor = computed(() => {
  if (!s.value) return ''
  const v = s.value.ram
  if (v > 80) return 'text-red-500'
  if (v > 50) return 'text-amber-500'
  return 'text-purple-500'
})
const ramBarColor = computed(() => {
  if (!s.value) return ''
  const v = s.value.ram
  if (v > 80) return 'bg-red-500'
  if (v > 50) return 'bg-amber-500'
  return 'bg-purple-500'
})

function runScript() {
  if (scriptPayload.value && s.value) {
    alert(`Script sent to ${s.value.label}: ${scriptPayload.value}`)
    scriptPayload.value = ''
    showScriptInput.value = false
  }
}

function fmtTime(sec) {
  const m = Math.floor(sec / 60)
  const s2 = sec % 60
  return `${m.toString().padStart(2, '0')}:${s2.toString().padStart(2, '0')}`
}
</script>
