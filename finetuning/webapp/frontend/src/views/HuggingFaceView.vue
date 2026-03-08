<template>
  <div class="p-8">
    <div class="mb-8">
      <h1 class="text-2xl font-bold text-gray-900">HuggingFace Hub</h1>
      <p class="text-gray-500 mt-1">Publica tus datasets aprobados directamente en HuggingFace</p>
    </div>

    <!-- HF Login -->
    <div class="card max-w-2xl mb-8">
      <div class="flex items-center gap-4 mb-4">
        <div class="w-10 h-10 bg-yellow-50 rounded-xl flex items-center justify-center">
          <span class="text-xl">&#129303;</span>
        </div>
        <div class="flex-1">
          <h3 class="font-semibold text-gray-900">Autenticacion</h3>
          <p v-if="hfLoggedIn" class="text-sm text-emerald-600">Conectado como <strong>{{ hfUsername }}</strong></p>
          <p v-else class="text-sm text-gray-500">Ingresa tu token de acceso de HuggingFace</p>
        </div>
        <span v-if="hfLoggedIn" class="badge badge-approved">Conectado</span>
      </div>

      <div v-if="!hfLoggedIn" class="flex gap-3">
        <input v-model="hfToken" type="password" class="input-field flex-1"
          placeholder="hf_xxxxxxxxxxxxxxxxxxxx" />
        <button @click="loginHF" :disabled="!hfToken || loggingIn" class="btn-primary">
          {{ loggingIn ? 'Conectando...' : 'Conectar' }}
        </button>
      </div>
      <p v-if="hfError" class="text-sm text-red-600 mt-2">{{ hfError }}</p>
    </div>

    <!-- Publish -->
    <div v-if="hfLoggedIn" class="card max-w-2xl">
      <h3 class="font-semibold text-gray-900 mb-4">Publicar Dataset</h3>

      <div class="space-y-4">
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">Proyecto</label>
          <select v-model="publishProject" class="input-field">
            <option :value="null" disabled>Seleccionar proyecto...</option>
            <option v-for="p in projects" :key="p.id" :value="p.id">
              {{ p.name }} ({{ p.total_samples }} audios)
            </option>
          </select>
        </div>
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">Nombre del Repositorio</label>
          <div class="flex items-center">
            <span class="text-sm text-gray-500 mr-2">{{ hfUsername }}/</span>
            <input v-model="repoName" class="input-field flex-1" placeholder="mi-dataset-tts" />
          </div>
        </div>
        <div class="flex items-center gap-2">
          <input type="checkbox" v-model="privateRepo" id="private" class="w-4 h-4 text-primary-600 rounded" />
          <label for="private" class="text-sm text-gray-700">Repositorio privado <span class="text-gray-400">(recomendado)</span></label>
        </div>
        <div class="flex gap-3 pt-2">
          <button @click="publishDataset" :disabled="!publishProject || !repoName || publishing"
            class="btn-primary flex items-center gap-2">
            <svg v-if="publishing" class="animate-spin h-4 w-4" viewBox="0 0 24 24">
              <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4" fill="none" />
              <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
            </svg>
            {{ publishing ? 'Publicando...' : 'Publicar en HuggingFace' }}
          </button>
        </div>
      </div>

      <div v-if="publishResult" class="mt-4 p-4 bg-emerald-50 rounded-lg border border-emerald-200">
        <p class="text-sm text-emerald-800 font-medium">{{ publishResult.message }}</p>
        <a :href="publishResult.repo_url" target="_blank" class="text-sm text-primary-600 hover:underline mt-1 block">
          {{ publishResult.repo_url }}
        </a>
      </div>
      <p v-if="publishError" class="text-sm text-red-600 mt-4">{{ publishError }}</p>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '../api/client'

const projects = ref([])
const hfToken = ref('')
const hfLoggedIn = ref(false)
const hfUsername = ref('')
const hfError = ref('')
const loggingIn = ref(false)

const publishProject = ref(null)
const repoName = ref('')
const privateRepo = ref(true)
const publishing = ref(false)
const publishResult = ref(null)
const publishError = ref('')

onMounted(async () => {
  const [pRes, sRes] = await Promise.all([
    api.get('/projects/'),
    api.get('/huggingface/status'),
  ])
  projects.value = pRes.data
  if (sRes.data.logged_in) {
    hfLoggedIn.value = true
    hfUsername.value = sRes.data.username
  }
})

async function loginHF() {
  hfError.value = ''
  loggingIn.value = true
  try {
    const res = await api.post('/huggingface/login', { token: hfToken.value })
    hfLoggedIn.value = true
    hfUsername.value = res.data.username
    hfToken.value = ''
  } catch (e) {
    hfError.value = e.response?.data?.detail || 'Error al conectar'
  } finally {
    loggingIn.value = false
  }
}

async function publishDataset() {
  publishError.value = ''
  publishResult.value = null
  publishing.value = true
  try {
    const fullRepo = `${hfUsername.value}/${repoName.value}`
    const res = await api.post('/huggingface/publish', {
      project_id: publishProject.value,
      repo_id: fullRepo,
      private: privateRepo.value,
    })
    publishResult.value = res.data
  } catch (e) {
    publishError.value = e.response?.data?.detail || 'Error al publicar'
  } finally {
    publishing.value = false
  }
}
</script>
