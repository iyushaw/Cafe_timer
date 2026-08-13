import { defineStore } from 'pinia'
import { ref } from 'vue'

function makeId() {
  return 'WS-' + Math.random().toString(36).slice(2, 6).toUpperCase()
}

function randomPct() {
  return Math.round(Math.random() * 100)
}

function pick(...items) {
  return items[Math.floor(Math.random() * items.length)]
}

const STATUSES = ['ready', 'active', 'locked', 'recovery', 'offline']
const USERS = ['alice', 'bob', 'charlie', 'diana', '']

const OS_IMAGES = ['Windows 11 Pro', 'Windows 10 Enterprise', 'Ubuntu 24.04 LTS', 'macOS Sequoia']
const KERNELS = ['10.0.26100.1742', '10.0.19045.4780', '6.8.0-45-generic', '24.1.0']
const CPU_MODELS = ['Intel Core i7-14700K', 'AMD Ryzen 9 7950X', 'Intel Core i5-13600K', 'AMD Ryzen 7 7800X3D']
const DISK_CONFIGS = [
  '1TB NVMe + 2TB HDD',
  '512GB NVMe',
  '2TB NVMe RAID1',
  '256GB SSD + 1TB HDD',
]
const NETWORK_MAP = [
  [{ name: 'eth0', ip: '10.0.1.10/24', mac: '00:1a:2b:3c:4d:01' }],
  [{ name: 'eth0', ip: '10.0.1.11/24', mac: '00:1a:2b:3c:4d:02' }],
  [{ name: 'eth0', ip: '10.0.1.12/24', mac: '00:1a:2b:3c:4d:03' }, { name: 'wlan0', ip: '192.168.1.5/24', mac: '00:1a:2b:3c:4d:04' }],
  [{ name: 'eth0', ip: '10.0.1.13/24', mac: '00:1a:2b:3c:4d:05' }],
]
const SOFTWARE = [
  ['Chrome 128', 'Steam', 'Discord', 'VS Code 1.92', 'OBS Studio 30.2'],
  ['Firefox 130', 'Spotify', 'Slack', 'Docker Desktop'],
  ['Edge 128', 'Adobe CC', 'Blender 4.2', 'Unity Hub'],
  ['Chrome 128', 'League of Legends', 'Valorant', 'GeForce Experience'],
]
const CUSTOMER_RECORDS = [
  { name: 'Alice Johnson', email: 'alice@mail.com', sessions: 24, spent: 12750, memberSince: '2024-03-15', notes: 'Prefers corner station' },
  { name: 'Bob Smith', email: 'bob@mail.com', sessions: 8, spent: 4100, memberSince: '2025-01-20', notes: '' },
  { name: 'Charlie Kim', email: 'charlie@mail.com', sessions: 42, spent: 28900, memberSince: '2023-09-01', notes: 'VIP - competitive gamer' },
  { name: 'Diana Torres', email: 'diana@mail.com', sessions: 3, spent: 1500, memberSince: '2025-06-10', notes: 'New customer' },
]
const PROCESS_SETS = [
  ['chrome.exe (4123)', 'steam.exe (8902)', 'discord.exe (3201)', 'obs64.exe (1567)', 'explorer.exe (1024)'],
  ['firefox.exe (5612)', 'spotify.exe (2345)', 'slack.exe (7890)', 'docker.exe (4455)'],
  ['msedge.exe (6734)', 'creativecloud.exe (2211)', 'blender.exe (9078)', 'unityhub.exe (3344)'],
  ['chrome.exe (8976)', 'leagueclient.exe (4501)', 'valorant.exe (6789)', 'geforce.exe (2233)'],
]

function randomCustomer() {
  return pick(...CUSTOMER_RECORDS)
}

function buildInterrogation(index) {
  const i = index % 4
  return {
    os: OS_IMAGES[i],
    kernel: KERNELS[i],
    cpuModel: CPU_MODELS[i],
    totalRamMb: pick(16384, 32768, 65536),
    diskInfo: DISK_CONFIGS[i],
    networkInterfaces: NETWORK_MAP[i],
    installedSoftware: SOFTWARE[i],
  }
}

export const useWorkstationStore = defineStore('workstations', () => {
  const stations = ref([])
  const selectedId = ref(null)
  let interval = null

  const selectedStation = ref(null)

  function seed(count = 12) {
    stations.value = Array.from({ length: count }, (_, i) => ({
      id: makeId(),
      label: `Station ${i + 1}`,
      status: pick(...STATUSES),
      cpu: randomPct(),
      ram: randomPct(),
      user: pick(...USERS),
      sessionElapsed: Math.floor(Math.random() * 7200),
      sessionMax: 7200,
      interrogation: buildInterrogation(i),
      customer: randomCustomer(),
      processes: pick(...PROCESS_SETS),
      screenshot: null,
    }))
  }

  function select(id) {
    selectedId.value = id
    selectedStation.value = stations.value.find(s => s.id === id) || null
  }

  function clearSelection() {
    selectedId.value = null
    selectedStation.value = null
  }

  function startHeartbeat() {
    seed()
    interval = setInterval(() => {
      for (const s of stations.value) {
        s.cpu = Math.max(0, Math.min(100, s.cpu + Math.round((Math.random() - 0.5) * 10)))
        s.ram = Math.max(0, Math.min(100, s.ram + Math.round((Math.random() - 0.5) * 6)))
        s.sessionElapsed += 5
        if (Math.random() < 0.02) {
          s.status = pick(...STATUSES)
          s.user = pick(...USERS)
        }
      }
      // Keep selectedStation ref in sync
      if (selectedId.value) {
        selectedStation.value = stations.value.find(s => s.id === selectedId.value) || null
      }
    }, 5000)
  }

  function stopHeartbeat() {
    clearInterval(interval)
  }

  function sendCommand(stationId, action) {
    const s = stations.value.find(x => x.id === stationId)
    if (!s) return
    if (action === 'LOCK') s.status = 'locked'
    else if (action === 'UNLOCK') s.status = 'ready'
    else if (action === 'REBOOT') s.status = 'recovery'
  }

  function requestScreenshot(stationId) {
    // Simulate on-demand framebuffer capture
    const s = stations.value.find(x => x.id === stationId)
    if (!s) return
    s.screenshot = `data:image/svg+xml,${encodeURIComponent(
      `<svg xmlns="http://www.w3.org/2000/svg" width="640" height="360" viewBox="0 0 640 360">
        <rect width="640" height="360" fill="${pick('#1e293b', '#0f172a', '#1e1b4b')}" rx="4"/>
        <text x="320" y="170" text-anchor="middle" fill="#64748b" font-family="monospace" font-size="14">
          Screen Capture — Station ${s.label}
        </text>
        <text x="320" y="194" text-anchor="middle" fill="#475569" font-family="monospace" font-size="11">
          Captured ${new Date().toLocaleTimeString()}
        </text>
      </svg>`
    )}`
  }

  return {
    stations, selectedId, selectedStation,
    seed, startHeartbeat, stopHeartbeat,
    sendCommand, select, clearSelection, requestScreenshot,
  }
})
