import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/LoginView.vue'),
    meta: { guest: true },
  },
  {
    path: '/',
    component: () => import('../components/AppLayout.vue'),
    meta: { auth: true },
    children: [
      { path: '', name: 'Dashboard', component: () => import('../views/DashboardView.vue') },
      { path: 'projects', name: 'Projects', component: () => import('../views/ProjectsView.vue') },
      { path: 'projects/:id', name: 'ProjectDetail', component: () => import('../views/ProjectDetailView.vue'), props: true },
      { path: 'audit', name: 'Audit', component: () => import('../views/AuditView.vue') },
      { path: 'huggingface', name: 'HuggingFace', component: () => import('../views/HuggingFaceView.vue') },
      { path: 'admin', name: 'Admin', component: () => import('../views/AdminView.vue'), meta: { admin: true } },
    ],
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach(async (to) => {
  const auth = useAuthStore()
  if (to.meta.auth && !auth.isLoggedIn) return '/login'
  if (to.meta.guest && auth.isLoggedIn) return '/'
  if (to.meta.admin && !auth.isAdmin) return '/'
  if (auth.isLoggedIn && !auth.user) {
    try { await auth.fetchUser() } catch { /* redirect handled by interceptor */ }
  }
})

export default router
