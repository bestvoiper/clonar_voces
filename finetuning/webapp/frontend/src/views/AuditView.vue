<template>
  <div class="p-8">
    <div class="mb-8">
      <h1 class="text-2xl font-bold text-gray-900">Auditoria de Audios</h1>
      <p class="text-gray-500 mt-1">Escucha y revisa las muestras generadas de todos los proyectos</p>
    </div>

    <div class="flex items-center gap-4 mb-6">
      <select v-model="selectedProject" class="input-field w-64" @change="onFilterChange">
        <option :value="0">Todos los proyectos</option>
        <option v-for="p in projects" :key="p.id" :value="p.id">{{ p.name }} ({{ p.total_samples }})</option>
      </select>
    </div>

    <div v-if="loading" class="text-center py-20">
      <div class="animate-spin w-8 h-8 border-4 border-primary-200 border-t-primary-600 rounded-full mx-auto" />
    </div>

    <div v-else-if="samples.length === 0" class="text-center py-20 text-gray-400">
      <svg class="w-12 h-12 mx-auto mb-3 opacity-50" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5"
          d="M9 19V6l12-3v13M9 19c0 1.105-1.343 2-3 2s-3-.895-3-2 1.343-2 3-2 3 .895 3 2zm12-3c0 1.105-1.343 2-3 2s-3-.895-3-2 1.343-2 3-2 3 .895 3 2zM9 10l12-3" />
      </svg>
      <p>No hay muestras para escuchar</p>
    </div>

    <div v-else class="space-y-3">
      <div v-for="sample in samples" :key="sample.id" class="card !p-4">
        <div class="flex items-center gap-3 mb-2">
          <span class="text-xs font-medium text-primary-600 bg-primary-50 px-2 py-0.5 rounded">P#{{ sample.project_id }}</span>
          <p class="text-sm text-gray-900 truncate flex-1">{{ sample.text }}</p>
          <span class="text-xs text-gray-400 shrink-0">{{ sample.duration ? sample.duration + 's' : '' }}</span>
        </div>
        <WaveformPlayer :src="`/media/${sample.project_id}/wavs/${sample.filename}`" />
      </div>
    </div>

    <div v-if="samples.length > 0" class="flex justify-center mt-6 gap-2">
      <button @click="prevPage" :disabled="page <= 1" class="btn-secondary btn-sm">Anterior</button>
      <span class="px-3 py-1.5 text-sm text-gray-500">Pagina {{ page }}</span>
      <button @click="nextPage" :disabled="samples.length < 50" class="btn-secondary btn-sm">Siguiente</button>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '../api/client'
import WaveformPlayer from '../components/WaveformPlayer.vue'

const projects = ref([])
const samples = ref([])
const selectedProject = ref(0)
const page = ref(1)
const loading = ref(false)

onMounted(async () => {
  const res = await api.get('/projects/')
  projects.value = res.data
  await loadSamples()
})

async function loadSamples() {
  loading.value = true
  try {
    if (selectedProject.value) {
      const params = { page: page.value, per_page: 50 }
      const res = await api.get(`/audio/project/${selectedProject.value}`, { params })
      samples.value = res.data
    } else {
      let all = []
      for (const p of projects.value) {
        const res = await api.get(`/audio/project/${p.id}`, { params: { page: 1, per_page: 20 } })
        all = all.concat(res.data)
      }
      samples.value = all
    }
  } finally {
    loading.value = false
  }
}

function onFilterChange() {
  page.value = 1
  loadSamples()
}

function prevPage() { if (page.value > 1) { page.value--; loadSamples() } }
function nextPage() { page.value++; loadSamples() }
</script>
