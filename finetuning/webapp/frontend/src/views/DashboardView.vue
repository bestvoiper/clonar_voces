<template>
  <div class="p-8">
    <div class="mb-8">
      <h1 class="text-2xl font-bold text-gray-900">Dashboard</h1>
      <p class="text-gray-500 mt-1">Vista general de tus datasets de voz</p>
    </div>

    <!-- Stats cards -->
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
      <div v-for="stat in statCards" :key="stat.label" class="card">
        <div class="flex items-center gap-4">
          <div :class="stat.bgColor" class="w-12 h-12 rounded-xl flex items-center justify-center">
            <svg class="w-6 h-6" :class="stat.iconColor" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" :d="stat.icon" />
            </svg>
          </div>
          <div>
            <p class="text-2xl font-bold text-gray-900">{{ stat.value }}</p>
            <p class="text-sm text-gray-500">{{ stat.label }}</p>
          </div>
        </div>
      </div>
    </div>

    <!-- Recent projects -->
    <div class="card">
      <div class="flex items-center justify-between mb-6">
        <h2 class="text-lg font-semibold text-gray-900">Proyectos Recientes</h2>
        <router-link to="/projects" class="text-primary-600 hover:text-primary-700 text-sm font-medium">
          Ver todos &rarr;
        </router-link>
      </div>
      <div v-if="projects.length === 0" class="text-center py-12 text-gray-400">
        <svg class="w-12 h-12 mx-auto mb-3 opacity-50" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5"
            d="M3 7v10a2 2 0 002 2h14a2 2 0 002-2V9a2 2 0 00-2-2h-6l-2-2H5a2 2 0 00-2 2z" />
        </svg>
        <p>No hay proyectos aun</p>
        <router-link to="/projects" class="btn-primary inline-block mt-4">Crear Proyecto</router-link>
      </div>
      <div v-else class="overflow-x-auto">
        <table class="w-full text-sm">
          <thead>
            <tr class="border-b border-gray-100">
              <th class="text-left py-3 px-4 font-medium text-gray-500">Nombre</th>
              <th class="text-left py-3 px-4 font-medium text-gray-500">Idioma</th>
              <th class="text-center py-3 px-4 font-medium text-gray-500">Audios</th>
              <th class="text-center py-3 px-4 font-medium text-gray-500">Duracion</th>
              <th class="text-left py-3 px-4 font-medium text-gray-500">Fecha</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="p in projects.slice(0, 5)" :key="p.id"
              class="border-b border-gray-50 hover:bg-gray-50 cursor-pointer transition-colors"
              @click="$router.push(`/projects/${p.id}`)">
              <td class="py-3 px-4 font-medium text-gray-900">{{ p.name }}</td>
              <td class="py-3 px-4 text-gray-600">{{ p.language }}</td>
              <td class="py-3 px-4 text-center">
                <span class="badge bg-primary-100 text-primary-800">{{ p.total_samples }}</span>
              </td>
              <td class="py-3 px-4 text-center text-gray-600">{{ formatDuration(p.total_duration) }}</td>
              <td class="py-3 px-4 text-gray-500">{{ formatDate(p.created_at) }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted } from 'vue'
import { useProjectsStore } from '../stores/projects'

const store = useProjectsStore()

onMounted(async () => {
  await Promise.all([store.fetchStats(), store.fetchProjects()])
})

const projects = computed(() => store.projects)
const s = computed(() => store.stats || {})

const statCards = computed(() => [
  { label: 'Proyectos', value: s.value.total_projects ?? 0, icon: 'M3 7v10a2 2 0 002 2h14a2 2 0 002-2V9a2 2 0 00-2-2h-6l-2-2H5a2 2 0 00-2 2z', bgColor: 'bg-primary-50', iconColor: 'text-primary-600' },
  { label: 'Audios Totales', value: s.value.total_samples ?? 0, icon: 'M9 19V6l12-3v13M9 19c0 1.105-1.343 2-3 2s-3-.895-3-2 1.343-2 3-2 3 .895 3 2zm12-3c0 1.105-1.343 2-3 2s-3-.895-3-2 1.343-2 3-2 3 .895 3 2zM9 10l12-3', bgColor: 'bg-emerald-50', iconColor: 'text-emerald-600' },
  { label: 'Duracion Total', value: formatDuration(s.value.total_duration ?? 0), icon: 'M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z', bgColor: 'bg-violet-50', iconColor: 'text-violet-600' },
  { label: 'Jobs Activos', value: s.value.active_jobs ?? 0, icon: 'M13 10V3L4 14h7v7l9-11h-7z', bgColor: 'bg-amber-50', iconColor: 'text-amber-600' },
])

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
