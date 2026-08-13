<template>
  <div class="flex items-center justify-center py-12">
    <div class="w-full max-w-lg mx-4">
      <div class="text-center mb-6">
        <div class="text-4xl mb-3">🔒</div>
        <p class="text-base font-semibold mb-1">Client Certificate</p>
        <p class="text-sm" :class="dark ? 'text-gray-400' : 'text-gray-500'">
          Generate a certificate to access the dashboard over HTTPS.
        </p>
        <p class="text-xs mt-2" :class="dark ? 'text-gray-500' : 'text-gray-400'">
          First time here? Use <code class="px-1 py-0.5 rounded font-mono" :class="dark ? 'bg-slate-900' : 'bg-gray-200'">http://localhost:8080</code> to set up without a certificate.
        </p>
      </div>

      <div :class="['rounded-xl border p-6 mb-6', dark ? 'bg-slate-800/50 border-slate-700' : 'bg-gray-50 border-gray-200']">
        <label class="block text-sm font-medium mb-1.5" :class="dark ? 'text-gray-300' : 'text-gray-700'">
          Your Name
        </label>
        <div class="flex gap-2">
          <input v-model="name" type="text" placeholder="e.g. Alice Operator"
            :class="['flex-1 px-3 py-2 rounded-lg border text-sm outline-none',
              dark ? 'bg-slate-900 border-slate-600 text-white placeholder-slate-500 focus:border-blue-500' : 'bg-white border-gray-300 text-gray-900 placeholder-gray-400 focus:border-blue-500']"
            @keyup.enter="generate">
          <button @click="generate" :disabled="busy || !name.trim()"
            :class="['px-5 py-2 rounded-lg text-sm font-medium transition-colors disabled:opacity-40',
              dark ? 'bg-blue-600 hover:bg-blue-500 text-white' : 'bg-blue-600 hover:bg-blue-700 text-white']">
            <span v-if="busy" class="inline-flex items-center gap-2">
              <svg class="animate-spin h-4 w-4" viewBox="0 0 24 24"><circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4" fill="none"/><path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"/></svg>
              Generating…
            </span>
            <span v-else>Generate</span>
          </button>
        </div>
        <p v-if="error" class="text-xs text-red-500 mt-2">{{ error }}</p>
        <p v-if="success" class="text-xs text-green-500 mt-2">Certificate generated! Download should start automatically.</p>
      </div>

      <div v-if="savedName" :class="['rounded-xl border p-5', dark ? 'bg-slate-800/50 border-slate-700' : 'bg-gray-50 border-gray-200']">
        <div class="flex items-center gap-2 mb-3">
          <span class="text-lg">📋</span>
          <span class="text-sm font-semibold" :class="dark ? 'text-gray-200' : 'text-gray-800'">
            Installation Instructions
          </span>
        </div>
        <div class="text-xs space-y-3 leading-relaxed" :class="dark ? 'text-gray-400' : 'text-gray-600'">
          <p><strong>1. Download the certificate</strong> — the file <code class="px-1 py-0.5 rounded font-mono" :class="dark ? 'bg-slate-900 text-green-400' : 'bg-gray-200 text-green-700'">{{ fileName }}</code> should already be downloading.</p>
          <p v-if="!downloaded">
            <button @click="doDownload" class="underline font-medium text-blue-500 hover:text-blue-400">Click here to download again</button> if it didn't start.
          </p>
          <p><strong>2. Import into your browser:</strong></p>
          <ul class="list-disc pl-4 space-y-1">
            <li><strong>Chrome / Edge:</strong> Settings → Privacy &amp; Security → Security → Manage Certificates → Import → select the <code class="px-1 py-0.5 rounded font-mono">.p12</code> file</li>
            <li><strong>Firefox:</strong> Settings → Privacy &amp; Security → Certificates → View Certificates → Your Certificates → Import → select the <code class="px-1 py-0.5 rounded font-mono">.p12</code> file</li>
            <li><strong>Safari (macOS):</strong> Double-click the <code class="px-1 py-0.5 rounded font-mono">.p12</code> file → Keychain Access will prompt for import → select login keychain</li>
          </ul>
          <p class="mt-2"><strong>3. Refresh this page</strong> — the browser will use the imported certificate for the TLS handshake.</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'

defineProps({
  dark: { type: Boolean, default: true },
})

const name = ref('')
const busy = ref(false)
const error = ref('')
const success = ref(false)
const savedName = ref('')
const downloaded = ref(false)
let blob = null

const fileName = ref('')

async function generate() {
  const n = name.value.trim()
  if (!n) return
  busy.value = true
  error.value = ''
  success.value = false
  downloaded.value = false
  blob = null
  try {
    const res = await fetch('/api/certificates/generate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ common_name: n }),
    })
    if (!res.ok) {
      const text = await res.text()
      throw new Error(text || `Server responded with ${res.status}`)
    }
    blob = await res.blob()
    savedName.value = n
    fileName.value = `${n}.p12`
    success.value = true
    downloaded.value = true
    doDownload()
  } catch (e) {
    error.value = e.message || 'Failed to generate certificate. Is the backend running?'
  } finally {
    busy.value = false
  }
}

function doDownload() {
  if (!blob || !fileName.value) return
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = fileName.value
  document.body.appendChild(a)
  a.click()
  document.body.removeChild(a)
  URL.revokeObjectURL(url)
  downloaded.value = true
}
</script>
