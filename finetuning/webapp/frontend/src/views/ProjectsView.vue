<template>
  <div class="p-8">
    <div class="flex items-center justify-between mb-8">
      <div>
        <h1 class="text-2xl font-bold text-gray-900">Proyectos</h1>
        <p class="text-gray-500 mt-1">Gestiona tus datasets de clonacion de voz</p>
      </div>
      <button @click="showCreate = true" class="btn-primary flex items-center gap-2">
        <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4" />
        </svg>
        Nuevo Proyecto
      </button>
    </div>

    <div v-if="store.loading" class="text-center py-20">
      <div class="animate-spin w-8 h-8 border-4 border-primary-200 border-t-primary-600 rounded-full mx-auto" />
    </div>

    <div v-else-if="store.projects.length === 0" class="text-center py-20">
      <svg class="w-16 h-16 mx-auto mb-4 text-gray-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5"
          d="M3 7v10a2 2 0 002 2h14a2 2 0 002-2V9a2 2 0 00-2-2h-6l-2-2H5a2 2 0 00-2 2z" />
      </svg>
      <p class="text-gray-500 mb-4">No hay proyectos creados</p>
      <button @click="showCreate = true" class="btn-primary">Crear tu primer proyecto</button>
    </div>

    <div v-else class="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-6">
      <div v-for="p in store.projects" :key="p.id"
        class="card hover:shadow-md transition-shadow cursor-pointer group"
        @click="$router.push(`/projects/${p.id}`)">
        <div class="flex items-start justify-between mb-4">
          <div>
            <h3 class="font-semibold text-gray-900 group-hover:text-primary-600 transition-colors">{{ p.name }}</h3>
            <p class="text-sm text-gray-500 mt-1">{{ p.language }} &middot; {{ p.label }}</p>
          </div>
          <button @click.stop="confirmDelete(p)" class="opacity-0 group-hover:opacity-100 text-gray-400 hover:text-red-500 transition-all">
            <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
            </svg>
          </button>
        </div>
        <p v-if="p.description" class="text-sm text-gray-600 mb-4 line-clamp-2">{{ p.description }}</p>
        <div class="flex gap-3 text-xs">
          <span class="badge bg-primary-100 text-primary-800">{{ p.total_samples }} audios</span>
          <span class="badge bg-violet-100 text-violet-800">{{ formatDuration(p.total_duration) }}</span>
        </div>
        <p class="text-xs text-gray-400 mt-3">{{ formatDate(p.created_at) }}</p>
      </div>
    </div>

    <!-- Create Project Modal -->
    <ModalDialog :show="showCreate" title="Nuevo Proyecto" size="lg" @close="showCreate = false">
      <form @submit.prevent="handleCreate" class="space-y-5">
        <div class="grid grid-cols-2 gap-4">
          <div class="col-span-2">
            <label class="block text-sm font-medium text-gray-700 mb-1">Nombre del Proyecto *</label>
            <input v-model="form.name" class="input-field" placeholder="Ej: Dataset Daniela" required />
          </div>
          <div class="col-span-2">
            <label class="block text-sm font-medium text-gray-700 mb-1">Descripcion</label>
            <textarea v-model="form.description" class="input-field" rows="2" placeholder="Descripcion breve..." />
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">Idioma</label>
            <select v-model="form.language" class="input-field">
              <option>Spanish</option>
              <option>English</option>
              <option>Portuguese</option>
              <option>French</option>
              <option>German</option>
              <option>Italian</option>
              <option>Chinese</option>
              <option>Japanese</option>
              <option>Korean</option>
            </select>
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">Etiqueta del Speaker</label>
            <input v-model="form.label" class="input-field" placeholder="Ej: daniela_voice" />
          </div>
          <div class="col-span-2">
            <label class="block text-sm font-medium text-gray-700 mb-1">Audio de Referencia * (.wav)</label>
            <div class="border-2 border-dashed border-gray-300 rounded-lg p-6 text-center hover:border-primary-400 transition-colors">
              <input type="file" accept=".wav,audio/wav" @change="onFileChange" class="hidden" ref="fileInput" />
              <div v-if="!form.ref_audio" @click="$refs.fileInput.click()" class="cursor-pointer">
                <svg class="w-8 h-8 mx-auto text-gray-400 mb-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                    d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
                </svg>
                <p class="text-sm text-gray-500">Click para subir un archivo WAV</p>
                <p class="text-xs text-gray-400 mt-1">3-15 seg, sin silencios, sin ruido, una sola voz</p>
              </div>
              <div v-else class="flex items-center justify-center gap-2">
                <svg class="w-5 h-5 text-emerald-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7" />
                </svg>
                <span class="text-sm text-gray-700">{{ form.ref_audio.name }}</span>
                <button type="button" @click="form.ref_audio = null" class="text-red-400 hover:text-red-600">
                  <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
                  </svg>
                </button>
              </div>
            </div>
          </div>
          <div class="col-span-2">
            <label class="block text-sm font-medium text-gray-700 mb-1">Texto de Referencia *</label>
            <textarea v-model="form.ref_text" class="input-field" rows="3"
              placeholder="Transcripcion del audio de referencia..." required />
          </div>
          <div class="col-span-2">
            <label class="block text-sm font-medium text-gray-700 mb-1">Ruta del Modelo (opcional)</label>
            <input v-model="form.model_path" class="input-field" placeholder="Dejar vacio para usar el modelo por defecto" />
          </div>
        </div>
      </form>
      <template #footer>
        <button @click="showCreate = false" class="btn-secondary">Cancelar</button>
        <button @click="handleCreate" :disabled="creating" class="btn-primary flex items-center gap-2">
          <svg v-if="creating" class="animate-spin h-4 w-4" viewBox="0 0 24 24">
            <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4" fill="none" />
            <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
          </svg>
          Crear Proyecto
        </button>
      </template>
    </ModalDialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useProjectsStore } from '../stores/projects'
import ModalDialog from '../components/ModalDialog.vue'

const store = useProjectsStore()
const showCreate = ref(false)
const creating = ref(false)
const fileInput = ref(null)

const form = reactive({
  name: '',
  description: '',
  language: 'Spanish',
  label: 'custom_voice',
  ref_audio: null,
  ref_text: '',
  model_path: '',
})

onMounted(() => store.fetchProjects())

function onFileChange(e) {
  form.ref_audio = e.target.files[0] || null
}

async function handleCreate() {
  if (!form.name || !form.ref_audio || !form.ref_text) return
  creating.value = true
  try {
    const fd = new FormData()
    fd.append('name', form.name)
    fd.append('description', form.description)
    fd.append('language', form.language)
    fd.append('label', form.label)
    fd.append('ref_audio', form.ref_audio)
    fd.append('ref_text', form.ref_text)
    fd.append('model_path', form.model_path)
    await store.createProject(fd)
    showCreate.value = false
    Object.assign(form, { name: '', description: '', ref_audio: null, ref_text: '', model_path: '' })
  } finally {
    creating.value = false
  }
}

function confirmDelete(p) {
  if (confirm(`Eliminar proyecto "${p.name}"? Esto borrara todos los audios generados.`)) {
    store.deleteProject(p.id)
  }
}

function formatDate(d) {
  if (!d) return ''
  return new Date(d).toLocaleDateString('es-ES', { day: 'numeric', month: 'short', year: 'numeric' })
}

function formatDuration(seconds) {
  if (!seconds) return '0s'
  const m = Math.floor(seconds / 60)
  const s = Math.round(seconds % 60)
  if (m > 0) return `${m}m ${s}s`
  return `${s}s`
}
</script>
