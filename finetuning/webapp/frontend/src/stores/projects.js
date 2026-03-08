import { defineStore } from 'pinia'
import { ref } from 'vue'
import api from '../api/client'

export const useProjectsStore = defineStore('projects', () => {
  const projects = ref([])
  const current = ref(null)
  const stats = ref(null)
  const loading = ref(false)

  async function fetchStats() {
    const res = await api.get('/projects/stats')
    stats.value = res.data
  }

  async function fetchProjects() {
    loading.value = true
    try {
      const res = await api.get('/projects/')
      projects.value = res.data
    } finally {
      loading.value = false
    }
  }

  async function fetchProject(id) {
    const res = await api.get(`/projects/${id}`)
    current.value = res.data
    return res.data
  }

  async function createProject(formData) {
    const res = await api.post('/projects/', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
    projects.value.unshift(res.data)
    return res.data
  }

  async function deleteProject(id) {
    await api.delete(`/projects/${id}`)
    projects.value = projects.value.filter((p) => p.id !== id)
  }

  return { projects, current, stats, loading, fetchStats, fetchProjects, fetchProject, createProject, deleteProject }
})
