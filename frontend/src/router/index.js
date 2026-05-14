import { createRouter, createWebHistory } from 'vue-router'
import LoginView from '../views/LoginView.vue'
import RegisterView from '../views/RegisterView.vue'
import LayoutView from '../views/LayoutView.vue'
import DashboardView from '../views/DashboardView.vue'
import DetectView from '../views/DetectView.vue'
import RealtimeView from '../views/RealtimeView.vue'
import RecordsView from '../views/RecordsView.vue'
import AlertsView from '../views/AlertsView.vue'
import UsersView from '../views/UsersView.vue'
import SimplePanelView from '../views/SimplePanelView.vue'
import DeviceManagementView from '../views/DeviceManagementView.vue'

const routes = [
  { path: '/login', component: LoginView },
  { path: '/register', component: RegisterView },
  {
    path: '/',
    component: LayoutView,
    redirect: '/dashboard',
    children: [
      { path: 'dashboard', component: DashboardView },
      { path: 'detect', component: DetectView },
      { path: 'realtime', component: RealtimeView },
      { path: 'records', component: RecordsView },
      { path: 'alerts', component: AlertsView },
      { path: 'stats', component: DashboardView },
      { path: 'devices', component: DeviceManagementView, meta: { adminOnly: true, title: '设备管理' } },
      { path: 'system', component: SimplePanelView, meta: { adminOnly: true, title: '系统管理' } },
      { path: 'profile', component: SimplePanelView, meta: { title: '个人中心' } },
      { path: 'users', redirect: '/admin/users' },
      { path: 'admin/users', component: UsersView, meta: { adminOnly: true } }
    ]
  }
]

const router = createRouter({ history: createWebHistory(), routes })

router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('token')
  if (to.path !== '/login' && to.path !== '/register' && !token) return next('/login')
  const user = JSON.parse(localStorage.getItem('user') || '{}')
  if (to.meta.adminOnly && user.role !== 'admin') return next('/dashboard')
  next()
})

export default router
