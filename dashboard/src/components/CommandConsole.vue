<template>
  <div class="rounded-xl border p-4 transition-colors"
       :class="$props.theme === 'dark' ? 'bg-gray-900 border-gray-700' : 'bg-white border-gray-200'">
    <h2 class="text-lg font-semibold mb-3">Remote Console</h2>
    <div class="space-y-3">
      <div>
        <label class="block text-xs text-gray-500 mb-1">Agent ID</label>
        <input v-model="agentId" placeholder="agent-id"
               class="w-full border rounded px-2 py-1.5 text-sm font-mono"
               :class="$props.theme === 'dark' ? 'bg-gray-800 border-gray-600 text-white' : 'bg-white border-gray-300'" />
      </div>
      <div>
        <label class="block text-xs text-gray-500 mb-1">Action</label>
        <select v-model="action"
                class="w-full border rounded px-2 py-1.5 text-sm"
                :class="$props.theme === 'dark' ? 'bg-gray-800 border-gray-600 text-white' : 'bg-white border-gray-300'">
          <option value="LOCK">LOCK</option>
          <option value="UNLOCK">UNLOCK</option>
          <option value="REBOOT">REBOOT</option>
          <option value="SHUTDOWN">SHUTDOWN</option>
          <option value="EXECUTE_SCRIPT">EXECUTE_SCRIPT</option>
        </select>
      </div>
      <div v-if="action === 'EXECUTE_SCRIPT'">
        <label class="block text-xs text-gray-500 mb-1">Payload (script)</label>
        <textarea v-model="payload" rows="3"
                  class="w-full border rounded px-2 py-1.5 text-sm font-mono"
                  :class="$props.theme === 'dark' ? 'bg-gray-800 border-gray-600 text-white' : 'bg-white border-gray-300'"></textarea>
      </div>
      <button @click="send"
              class="w-full py-2 rounded-lg text-sm font-semibold text-white transition-colors"
              :class="sending ? 'bg-gray-400 cursor-not-allowed' : 'bg-blue-600 hover:bg-blue-700'"
              :disabled="sending || !agentId">
        {{ sending ? 'Sending...' : 'Execute' }}
      </button>
      <div v-if="result" class="mt-2 p-2 rounded text-xs font-mono"
           :class="result.ok ? 'bg-green-50 text-green-700' : 'bg-red-50 text-red-700'">
        {{ result.msg }}
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const props = defineProps({
  theme: { type: String, default: 'light' },
})

const emit = defineEmits(['send'])

const agentId = ref('')
const action = ref('LOCK')
const payload = ref('')
const sending = ref(false)
const result = ref(null)

async function send() {
  sending.value = true
  result.value = null
  try {
    const res = await fetch(`/api/agents/${agentId.value}/command?action=${action.value}&payload=${encodeURIComponent(payload.value)}`, { method: 'POST' })
    const data = await res.json()
    result.value = { ok: res.ok, msg: res.ok ? `Command queued (${data.action})` : data.detail }
  } catch (e) {
    result.value = { ok: false, msg: e.message }
  } finally {
    sending.value = false
  }
}
</script>
