<template>
  <div class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 xl:grid-cols-4 gap-4">
    <WorkstationCard
      v-for="s in stations"
      :key="s.id"
      :station="s"
      :is-dark="isDark"
      @select="(s) => $emit('select', s)"
      @command="(c) => $emit('command', c)"
    />
  </div>
</template>

<script setup>
import WorkstationCard from './WorkstationCard.vue'

defineProps({
  stations: { type: Array, default: () => [] },
  isDark: { type: Boolean, default: true },
})

defineEmits(['select', 'command'])
</script>
