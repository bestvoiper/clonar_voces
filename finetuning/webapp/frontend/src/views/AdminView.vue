<template>
  <div class="p-8">
    <div class="flex items-center justify-between mb-8">
      <div>
        <h1 class="text-2xl font-bold text-gray-900">Usuarios</h1>
        <p class="text-gray-500 mt-1">Administra los miembros de tu equipo</p>
      </div>
      <button @click="showCreate = true" class="btn-primary flex items-center gap-2">
        <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4" />
        </svg>
        Nuevo Usuario
      </button>
    </div>

    <div class="card">
      <div class="overflow-x-auto">
        <table class="w-full text-sm">
          <thead>
            <tr class="border-b border-gray-100">
              <th class="text-left py-3 px-4 font-medium text-gray-500">Usuario</th>
              <th class="text-left py-3 px-4 font-medium text-gray-500">Email</th>
              <th class="text-left py-3 px-4 font-medium text-gray-500">Rol</th>
              <th class="text-center py-3 px-4 font-medium text-gray-500">Estado</th>
              <th class="text-left py-3 px-4 font-medium text-gray-500">Creado</th>
              <th class="text-center py-3 px-4 font-medium text-gray-500">Acciones</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="u in users" :key="u.id" class="border-b border-gray-50">
              <td class="py-3 px-4">
                <div class="flex items-center gap-3">
                  <div class="w-8 h-8 rounded-full flex items-center justify-center text-white text-sm font-bold"
                    :class="u.role === 'admin' ? 'bg-primary-600' : 'bg-gray-400'">
                    {{ u.username.charAt(0).toUpperCase() }}
                  </div>
                  <span class="font-medium text-gray-900">{{ u.username }}</span>
                </div>
              </td>
              <td class="py-3 px-4 text-gray-600">{{ u.email || '-' }}</td>
              <td class="py-3 px-4">
                <span class="badge" :class="u.role === 'admin' ? 'bg-primary-100 text-primary-800' : 'bg-gray-100 text-gray-700'">
                  {{ u.role }}
                </span>
              </td>
              <td class="py-3 px-4 text-center">
                <span class="badge" :class="u.is_active ? 'badge-approved' : 'badge-rejected'">
                  {{ u.is_active ? 'Activo' : 'Inactivo' }}
                </span>
              </td>
              <td class="py-3 px-4 text-gray-500">{{ formatDate(u.created_at) }}</td>
              <td class="py-3 px-4 text-center">
                <button @click="toggleUser(u)" class="text-sm font-medium"
                  :class="u.is_active ? 'text-red-600 hover:text-red-800' : 'text-emerald-600 hover:text-emerald-800'">
                  {{ u.is_active ? 'Desactivar' : 'Activar' }}
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Create User Modal -->
    <ModalDialog :show="showCreate" title="Nuevo Usuario" @close="showCreate = false">
      <form @submit.prevent="handleCreate" class="space-y-4">
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">Nombre de Usuario *</label>
          <input v-model="form.username" class="input-field" placeholder="juanperez" required />
        </div>
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">Email</label>
          <input v-model="form.email" type="email" class="input-field" placeholder="juan@equipo.com" />
        </div>
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">Contrasena *</label>
          <input v-model="form.password" type="password" class="input-field" required />
        </div>
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">Rol</label>
          <select v-model="form.role" class="input-field">
            <option value="member">Miembro</option>
            <option value="admin">Administrador</option>
          </select>
        </div>
      </form>
      <template #footer>
        <button @click="showCreate = false" class="btn-secondary">Cancelar</button>
        <button @click="handleCreate" :disabled="creating" class="btn-primary">
          {{ creating ? 'Creando...' : 'Crear Usuario' }}
        </button>
      </template>
    </ModalDialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import api from '../api/client'
import ModalDialog from '../components/ModalDialog.vue'

const users = ref([])
const showCreate = ref(false)
const creating = ref(false)

const form = reactive({
  username: '',
  email: '',
  password: '',
  role: 'member',
})

onMounted(async () => {
  const res = await api.get('/users/')
  users.value = res.data
})

async function handleCreate() {
  if (!form.username || !form.password) return
  creating.value = true
  try {
    const res = await api.post('/users/', { ...form })
    users.value.unshift(res.data)
    showCreate.value = false
    Object.assign(form, { username: '', email: '', password: '', role: 'member' })
  } finally {
    creating.value = false
  }
}

async function toggleUser(u) {
  const res = await api.patch(`/users/${u.id}/toggle`)
  const idx = users.value.findIndex(x => x.id === u.id)
  if (idx >= 0) users.value[idx] = res.data
}

function formatDate(d) {
  if (!d) return ''
  return new Date(d).toLocaleDateString('es-ES', { day: 'numeric', month: 'short', year: 'numeric' })
}
</script>
