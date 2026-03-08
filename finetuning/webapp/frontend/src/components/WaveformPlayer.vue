<template>
  <div class="flex items-center gap-3">
    <button @click="toggle"
      class="w-10 h-10 shrink-0 rounded-full flex items-center justify-center transition-colors"
      :class="isPlaying ? 'bg-primary-600 text-white' : 'bg-gray-100 text-gray-600 hover:bg-gray-200'">
      <svg v-if="!isPlaying" class="w-4 h-4 ml-0.5" fill="currentColor" viewBox="0 0 24 24">
        <path d="M8 5v14l11-7z" />
      </svg>
      <svg v-else class="w-4 h-4" fill="currentColor" viewBox="0 0 24 24">
        <path d="M6 4h4v16H6zM14 4h4v16h-4z" />
      </svg>
    </button>
    <div ref="container" class="flex-1 min-w-0" style="height: 48px" />
    <span class="text-xs text-gray-400 shrink-0 w-12 text-right">{{ timeLabel }}</span>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount, watch, computed } from 'vue'
import WaveSurfer from 'wavesurfer.js'

const props = defineProps({
  src: { type: String, required: true },
})

const container = ref(null)
const isPlaying = ref(false)
const duration = ref(0)
const currentTime = ref(0)
let ws = null

const timeLabel = computed(() => {
  const t = isPlaying.value ? currentTime.value : duration.value
  const m = Math.floor(t / 60)
  const s = Math.floor(t % 60)
  return `${m}:${s.toString().padStart(2, '0')}`
})

onMounted(() => {
  ws = WaveSurfer.create({
    container: container.value,
    waveColor: '#cbd5e1',
    progressColor: '#3b82f6',
    cursorColor: '#2563eb',
    barWidth: 2,
    barGap: 1,
    barRadius: 2,
    height: 48,
    responsive: true,
    normalize: true,
  })
  ws.load(props.src)
  ws.on('ready', () => { duration.value = ws.getDuration() })
  ws.on('audioprocess', () => { currentTime.value = ws.getCurrentTime() })
  ws.on('play', () => { isPlaying.value = true })
  ws.on('pause', () => { isPlaying.value = false })
  ws.on('finish', () => { isPlaying.value = false })
})

watch(() => props.src, (newSrc) => {
  if (ws) {
    ws.load(newSrc)
    isPlaying.value = false
  }
})

onBeforeUnmount(() => {
  if (ws) ws.destroy()
})

function toggle() {
  if (ws) ws.playPause()
}
</script>
