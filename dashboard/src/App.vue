<template>
  <MainLayout
    :active="view"
    :is-dark="isDark"
    :live="live"
    :auth-status="authStatus"
    @toggle-theme="toggleTheme"
    @navigate="view = $event"
  >
    <!-- Pre-auth waiting state -->
    <div v-if="authStore.status === 'waiting-cert'" class="flex items-center justify-center h-64">
      <div class="text-center">
        <div class="text-4xl mb-3 animate-pulse">🔐</div>
        <p class="text-sm text-gray-400">Waiting for Certificate — complete mTLS handshake</p>
      </div>
    </div>

    <!-- Auth error — self-service cert generation -->
    <CertificateSetup v-else-if="authStore.status === 'no-cert'" :dark="isDark" />

    <!-- Workstations — Master-Detail layout -->
    <template v-else-if="view === 'workstations'">
      <div class="flex h-full">
        <!-- Left: Master table -->
        <div class="w-72 lg:w-80 shrink-0 border-r overflow-hidden"
          :class="isDark ? 'border-slate-700 bg-slate-900/50' : 'border-gray-200 bg-gray-50/50'">
          <StationTable
            :stations="wsStore.stations"
            :selected-id="wsStore.selectedId"
            :is-dark="isDark"
            @select="wsStore.select($event)"
          />
        </div>
        <!-- Right: Detail view -->
        <div class="flex-1 overflow-hidden" :class="isDark ? 'bg-slate-900' : 'bg-white'">
          <StationDetailView
            v-if="wsStore.selectedStation"
            :station="wsStore.selectedStation"
            :is-dark="isDark"
            @command="wsStore.sendCommand($event.stationId, $event.action)"
            @screenshot="wsStore.requestScreenshot($event)"
          />
          <div v-else class="flex items-center justify-center h-full">
            <div class="text-center text-gray-400">
              <div class="text-5xl mb-3">🖥</div>
              <p class="text-sm font-medium">Select a workstation</p>
              <p class="text-xs mt-1">Choose a station from the left panel to view details</p>
            </div>
          </div>
        </div>
      </div>
    </template>

    <!-- Users / Admin (admin only) -->
    <UsersAdmin v-else-if="view === 'users' && authStore.isAdmin" :is-dark="isDark" />
    <div v-else-if="view === 'users' && !authStore.isAdmin" class="flex items-center justify-center h-64">
      <p class="text-sm text-gray-400">🔒 Access denied — admin role required.</p>
    </div>

    <!-- Customers -->
    <CustomerTable v-else-if="view === 'customers'" :is-dark="isDark" />

    <!-- POS -->
    <POSSystem v-else-if="view === 'pos'" :is-dark="isDark" />

    <!-- Reports placeholder -->
    <div v-else-if="view === 'reports'" class="flex items-center justify-center h-64">
      <p class="text-sm text-gray-400">📊 Reports &amp; Statistics — coming soon</p>
    </div>

    <!-- Certificate management (admin only) -->
    <CertificateSetup v-else-if="view === 'certificates' && authStore.isAdmin" :dark="isDark" />
    <div v-else-if="view === 'certificates' && !authStore.isAdmin" class="flex items-center justify-center h-64">
      <p class="text-sm text-gray-400">🔒 Access denied — admin role required.</p>
    </div>
  </MainLayout>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import MainLayout from './components/MainLayout.vue'
import StationTable from './components/StationTable.vue'
import StationDetailView from './components/StationDetailView.vue'
import UsersAdmin from './components/UsersAdmin.vue'
import CustomerTable from './components/CustomerTable.vue'
import POSSystem from './components/POSSystem.vue'
import CertificateSetup from './components/CertificateSetup.vue'
import { useAuthStore } from './stores/auth'
import { useWorkstationStore } from './stores/workstations'
import { useCustomerStore } from './stores/customers'
import { useUserStore } from './stores/users'

const authStore = useAuthStore()
const wsStore = useWorkstationStore()
const customerStore = useCustomerStore()
const userStore = useUserStore()

const view = ref('workstations')
const live = ref(false)

const isDark = ref(localStorage.getItem('eeo-theme') !== 'light')

const authStatus = computed(() => {
  if (authStore.status === 'waiting-cert') return 'Waiting for Certificate'
  if (authStore.status === 'no-cert') return 'No Certificate'
  return 'Authenticated'
})

function toggleTheme() {
  isDark.value = !isDark.value
  localStorage.setItem('eeo-theme', isDark.value ? 'dark' : 'light')
}

onMounted(() => {
  authStore.verifyTls()
  wsStore.startHeartbeat()
  customerStore.seed()
  userStore.fetchAll()
  live.value = true
})

onUnmounted(() => {
  wsStore.stopHeartbeat()
})
</script>
