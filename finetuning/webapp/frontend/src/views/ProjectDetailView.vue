<template>
  <div class="p-8" v-if="project">
    <!-- Header -->
    <div class="flex items-start justify-between mb-8">
      <div>
        <button @click="$router.push('/projects')" class="text-gray-400 hover:text-gray-600 text-sm mb-2 flex items-center gap-1">
          <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7" />
          </svg>
          Proyectos
        </button>
        <h1 class="text-2xl font-bold text-gray-900">{{ project.name }}</h1>
        <p class="text-gray-500 mt-1">{{ project.language }} &middot; {{ project.label }}</p>
      </div>
    </div>

    <!-- Stats row -->
    <div class="grid grid-cols-3 gap-4 mb-8">
      <div class="card text-center">
        <p class="text-2xl font-bold text-gray-900">{{ project.total_samples }}</p>
        <p class="text-xs text-gray-500">Audios</p>
      </div>
      <div class="card text-center">
        <p class="text-2xl font-bold text-violet-600">{{ formatDuration(project.total_duration) }}</p>
        <p class="text-xs text-gray-500">Duracion</p>
      </div>
      <div class="card text-center">
        <p class="text-2xl font-bold text-amber-600">{{ activeJobsCount }}</p>
        <p class="text-xs text-gray-500">Jobs Activos</p>
      </div>
    </div>

    <!-- Tabs -->
    <div class="border-b border-gray-200 mb-6">
      <nav class="flex gap-6">
        <button v-for="tab in tabs" :key="tab.id" @click="activeTab = tab.id"
          class="pb-3 text-sm font-medium border-b-2 transition-colors"
          :class="activeTab === tab.id
            ? 'border-primary-600 text-primary-600'
            : 'border-transparent text-gray-500 hover:text-gray-700'">
          {{ tab.label }}
        </button>
      </nav>
    </div>

    <!-- Generate Tab -->
    <div v-if="activeTab === 'generate'">
      <div class="card mb-6">
        <h3 class="font-semibold text-gray-900 mb-4">Generar Audios</h3>
        <div class="bg-blue-50 border border-blue-200 rounded-lg p-4 mb-4">
          <h4 class="text-sm font-semibold text-blue-800 mb-2">Formato del archivo de textos (.txt)</h4>
          <ul class="text-sm text-blue-700 space-y-1">
            <li>Una frase por linea, sin encabezados ni delimitadores</li>
            <li>Longitud ideal: 20 - 200 caracteres por frase</li>
            <li>Numeros escritos en texto: "mil doscientos" en vez de "1200"</li>
            <li>Evitar abreviaciones: "doctor" en vez de "Dr."</li>
          </ul>
        </div>
        <div class="space-y-4">
          <div class="flex gap-4 items-end">
            <div class="flex-1">
              <label class="block text-sm font-medium text-gray-700 mb-1">Archivo de Textos (.txt)</label>
              <input type="file" accept=".txt" @change="textsFile = $event.target.files[0]"
                class="input-field text-sm" />
            </div>
            <div class="w-48">
              <label class="block text-sm font-medium text-gray-700 mb-1">Workers (GPU)</label>
              <div class="flex items-center gap-2">
                <input type="range" v-model.number="numWorkers" min="1" max="30" class="flex-1" />
                <span class="text-sm font-mono font-bold text-gray-700 w-6 text-center">{{ numWorkers }}</span>
              </div>
              <p class="text-xs text-gray-400 mt-1">RTX 6000 48GB: ~8</p>
            </div>
            <button @click="startGeneration" :disabled="!textsFile || generating" class="btn-primary flex items-center gap-2 shrink-0">
              <svg v-if="generating" class="animate-spin h-4 w-4" viewBox="0 0 24 24">
                <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4" fill="none" />
                <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
              </svg>
              Iniciar Generacion
            </button>
          </div>
        </div>
      </div>

      <!-- Jobs list -->
      <div class="card" v-if="jobs.length">
        <h3 class="font-semibold text-gray-900 mb-4">Jobs de Generacion</h3>
        <div class="space-y-4">
          <div v-for="job in jobs" :key="job.id" class="border border-gray-200 rounded-lg overflow-hidden">
            <div class="flex items-center gap-4 p-4 bg-gray-50">
              <div class="flex-1">
                <div class="flex items-center gap-2 mb-1">
                  <span class="badge" :class="{
                    'badge-pending': job.status === 'queued',
                    'bg-blue-100 text-blue-800': job.status === 'running',
                    'badge-approved': job.status === 'completed',
                    'badge-rejected': job.status === 'failed',
                  }">{{ job.status }}</span>
                  <span class="text-sm font-medium text-gray-700">Job #{{ job.id }}</span>
                  <span class="text-xs text-gray-400">{{ job.num_workers }} worker{{ job.num_workers > 1 ? 's' : '' }}</span>
                </div>
                <div class="w-full bg-gray-200 rounded-full h-2 mt-2">
                  <div class="bg-primary-600 h-2 rounded-full transition-all duration-500"
                    :style="{ width: `${job.total_items ? (job.completed_items / job.total_items * 100) : 0}%` }" />
                </div>
                <div class="flex items-center gap-4 mt-1">
                  <p class="text-xs text-gray-500">{{ job.completed_items }} / {{ job.total_items }}</p>
                  <p v-if="job.failed_items" class="text-xs text-red-500">{{ job.failed_items }} errores</p>
                </div>
              </div>
              <button @click="toggleLogs(job.id)"
                class="btn-secondary btn-sm flex items-center gap-1">
                <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                    d="M4 6h16M4 10h16M4 14h16M4 18h16" />
                </svg>
                Logs
              </button>
            </div>
            <!-- Logs panel -->
            <div v-if="openLogs === job.id" class="border-t border-gray-200">
              <pre class="p-4 text-xs font-mono text-gray-700 bg-gray-900 text-green-400 max-h-80 overflow-y-auto whitespace-pre-wrap">{{ jobLogs || 'Cargando logs...' }}</pre>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Samples Tab (Auditoria) -->
    <div v-if="activeTab === 'samples'">
      <div v-if="samples.length === 0" class="text-center py-12 text-gray-400">
        <p>No hay muestras de audio</p>
      </div>

      <div v-else class="space-y-3">
        <div v-for="sample in samples" :key="sample.id"
          class="card flex items-center gap-4 !p-4">
          <div class="flex-1 min-w-0">
            <p class="text-sm text-gray-900 mb-1 truncate">{{ sample.text }}</p>
            <WaveformPlayer :src="`/media/${project.id}/wavs/${sample.filename}`" />
          </div>
          <div class="text-right shrink-0">
            <p class="text-xs text-gray-400">{{ sample.duration ? sample.duration + 's' : '' }}</p>
          </div>
        </div>
      </div>

      <div v-if="samples.length > 0" class="flex justify-center mt-6 gap-2">
        <button @click="prevPage" :disabled="page <= 1" class="btn-secondary btn-sm">Anterior</button>
        <span class="px-3 py-1.5 text-sm text-gray-500">Pagina {{ page }}</span>
        <button @click="nextPage" :disabled="samples.length < perPage" class="btn-secondary btn-sm">Siguiente</button>
      </div>
    </div>

    <!-- Config Tab -->
    <div v-if="activeTab === 'config'">
      <div class="card max-w-2xl">
        <h3 class="font-semibold text-gray-900 mb-4">Configuracion del Proyecto</h3>
        <dl class="space-y-4">
          <div>
            <dt class="text-sm font-medium text-gray-500">Modelo</dt>
            <dd class="text-sm text-gray-900 mt-1 font-mono bg-gray-50 p-2 rounded">{{ project.model_path }}</dd>
          </div>
          <div>
            <dt class="text-sm font-medium text-gray-500">Audio de Referencia</dt>
            <dd class="text-sm text-gray-900 mt-1 font-mono bg-gray-50 p-2 rounded">{{ project.ref_audio_path }}</dd>
          </div>
          <div>
            <dt class="text-sm font-medium text-gray-500">Texto de Referencia</dt>
            <dd class="text-sm text-gray-900 mt-1 bg-gray-50 p-3 rounded">{{ project.ref_text }}</dd>
          </div>
        </dl>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRoute } from 'vue-router'
import api from '../api/client'
import WaveformPlayer from '../components/WaveformPlayer.vue'

const route = useRoute()
const projectId = route.params.id

const project = ref(null)
const activeTab = ref('generate')
const tabs = [
  { id: 'generate', label: 'Generar' },
  { id: 'samples', label: 'Audios' },
  { id: 'config', label: 'Configuracion' },
]

const textsFile = ref(null)
const numWorkers = ref(1)
const generating = ref(false)
const jobs = ref([])
const samples = ref([])
const page = ref(1)
const perPage = 50

const openLogs = ref(null)
const jobLogs = ref('')
let pollInterval = null
let logsPollInterval = null

const activeJobsCount = computed(() =>
  jobs.value.filter(j => j.status === 'running' || j.status === 'queued').length
)

onMounted(async () => {
  const res = await api.get(`/projects/${projectId}`)
  project.value = res.data
  await loadJobs()
  await loadSamples()
  pollInterval = setInterval(async () => {
    if (activeTab.value === 'generate') {
      await loadJobs()
      if (openLogs.value) await fetchLogs(openLogs.value)
    }
  }, 3000)
})

onUnmounted(() => {
  if (pollInterval) clearInterval(pollInterval)
  if (logsPollInterval) clearInterval(logsPollInterval)
})

async function loadJobs() {
  const res = await api.get(`/generation/${projectId}/jobs`)
  jobs.value = res.data
}

async function loadSamples() {
  const params = { page: page.value, per_page: perPage }
  const res = await api.get(`/audio/project/${projectId}`, { params })
  samples.value = res.data
}

async function startGeneration() {
  if (!textsFile.value) return
  generating.value = true
  try {
    const fd = new FormData()
    fd.append('texts_file', textsFile.value)
    fd.append('num_workers', numWorkers.value)
    await api.post(`/generation/${projectId}/start`, fd, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
    textsFile.value = null
    await loadJobs()
  } finally {
    generating.value = false
  }
}

async function toggleLogs(jobId) {
  if (openLogs.value === jobId) {
    openLogs.value = null
    jobLogs.value = ''
  } else {
    openLogs.value = jobId
    await fetchLogs(jobId)
  }
}

async function fetchLogs(jobId) {
  try {
    const res = await api.get(`/generation/job/${jobId}/logs`)
    jobLogs.value = res.data.logs || '(sin logs aun)'
  } catch {
    jobLogs.value = 'Error al cargar logs'
  }
}

function formatDuration(seconds) {
  if (!seconds) return '0s'
  const m = Math.floor(seconds / 60)
  const s = Math.round(seconds % 60)
  if (m > 0) return `${m}m ${s}s`
  return `${s}s`
}

function prevPage() { if (page.value > 1) { page.value--; loadSamples() } }
function nextPage() { page.value++; loadSamples() }
</script>
