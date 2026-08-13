<template>
  <div :class="['h-screen flex flex-col transition-colors duration-300', isDark ? 'dark' : '']">
    <!-- Top bar -->
    <header :class="[
      'h-16 border-b flex items-center justify-between px-4 lg:px-6 shrink-0',
      isDark ? 'bg-slate-900 border-slate-700' : 'bg-white border-gray-200',
    ]">
      <div class="flex items-center gap-3">
        <button @click="showMobileNav = !showMobileNav" class="p-2 rounded-lg hover:bg-gray-100 dark:hover:bg-slate-800 lg:hidden">
          <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6h16M4 12h16M4 18h16"/></svg>
        </button>
        <h1 class="text-lg font-bold tracking-tight">EEO</h1>
      </div>

      <div class="flex items-center gap-2">
        <!-- Desktop nav -->
        <nav class="hidden lg:flex items-center gap-1 mr-2">
          <button v-for="item in navItems" :key="item.id"
            @click="$emit('navigate', item.id)"
            :class="['px-3 py-1.5 rounded-lg text-sm font-medium transition-colors',
              active === item.id
                ? isDark ? 'bg-slate-700 text-white' : 'bg-gray-200 text-gray-900'
                : isDark ? 'text-gray-300 hover:bg-slate-800 hover:text-white' : 'text-gray-600 hover:bg-gray-100 hover:text-gray-900']">
            <span class="mr-1.5">{{ item.icon }}</span>
            {{ item.label }}
          </button>
        </nav>

        <span class="text-xs px-2 py-1 rounded-full font-medium" :class="authBadgeClass">{{ authStatus }}</span>
        <span class="text-[10px] px-1.5 py-0.5 rounded font-mono" :class="live ? 'bg-green-100 text-green-700' : 'bg-red-100 text-red-700'">
          {{ live ? 'LIVE' : 'OFF' }}
        </span>
        <button @click="$emit('toggle-theme')" class="p-2 rounded-lg hover:bg-gray-100 dark:hover:bg-slate-800 transition-colors">
          <span v-if="isDark">☀️</span>
          <span v-else>🌙</span>
        </button>
      </div>
    </header>

    <!-- Mobile nav dropdown -->
    <div v-if="showMobileNav" :class="['border-b lg:hidden', isDark ? 'bg-slate-900 border-slate-700' : 'bg-white border-gray-200']">
      <nav class="flex flex-col p-2 gap-1">
        <button v-for="item in navItems" :key="item.id"
          @click="$emit('navigate', item.id); showMobileNav = false"
          :class="['px-3 py-2 rounded-lg text-sm font-medium text-left transition-colors',
            active === item.id
              ? isDark ? 'bg-slate-700 text-white' : 'bg-gray-200 text-gray-900'
              : isDark ? 'text-gray-300 hover:bg-slate-800' : 'text-gray-600 hover:bg-gray-100']">
          <span class="mr-2">{{ item.icon }}</span>
          {{ item.label }}
        </button>
      </nav>
    </div>

    <!-- Page content -->
    <main class="flex-1 overflow-hidden">
      <slot />
    </main>

    <footer :class="['border-t px-4 lg:px-6 py-2 text-xs shrink-0', isDark ? 'border-slate-700 text-slate-500' : 'border-gray-200 text-gray-400']">
      EEO v0.1.0
    </footer>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useAuthStore } from '../stores/auth'

const auth = useAuthStore()

const props = defineProps({
  active: { type: String, default: 'workstations' },
  isDark: { type: Boolean, default: true },
  live: { type: Boolean, default: false },
  authStatus: { type: String, default: 'Waiting for Certificate' },
})

defineEmits(['toggle-theme', 'navigate'])

const showMobileNav = ref(false)

const allNavItems = [
  { id: 'workstations', label: 'Workstations', icon: '🖥', roles: ['viewer', 'operator', 'admin'] },
  { id: 'users', label: 'Users', icon: '🔐', roles: ['admin'] },
  { id: 'customers', label: 'Customers', icon: '👤', roles: ['viewer', 'operator', 'admin'] },
  { id: 'pos', label: 'POS / Sales', icon: '🛒', roles: ['operator', 'admin'] },
  { id: 'reports', label: 'Reports', icon: '📊', roles: ['viewer', 'operator', 'admin'] },
  { id: 'certificates', label: 'Certificates', icon: '📜', roles: ['admin'] },
]

const navItems = computed(() =>
  allNavItems.filter(item => auth.hasRole(...item.roles))
)

const authBadgeClass = computed(() => {
  if (props.authStatus === 'Authenticated') return 'bg-green-100 text-green-700'
  if (props.authStatus === 'Waiting for Certificate') return 'bg-yellow-100 text-yellow-700'
  return 'bg-red-100 text-red-700'
})
</script>
