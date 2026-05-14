<template>
  <div class="app-shell" :class="{ 'app-shell-admin': isAdmin }">
    <aside class="sidebar">
      <div class="sidebar-brand">
        <div class="brand-mark">
          <span class="mask-icon">
            <img :src="maskDetectIconUrl" alt="" />
          </span>
        </div>
        <h1>口罩佩戴检测<br />与违规提醒系统</h1>
      </div>

      <nav class="sidebar-nav">
        <router-link
          v-for="item in navigation"
          :key="item.path"
          :to="item.path"
          class="nav-link"
        >
          <span class="nav-icon">{{ item.icon }}</span>
          <strong>{{ item.label }}</strong>
        </router-link>
      </nav>

      <div class="sidebar-help">
        <strong>2026版权所有|原创作品</strong>
        <span>作者:次珠</span>
      </div>
    </aside>

    <main class="main">
      <header class="topbar">
        <div class="topbar-title">
          <button class="menu-btn" type="button" aria-label="菜单">☰</button>
          <h2>{{ currentPage.title }}</h2>
        </div>

        <div class="topbar-actions">
          <button class="icon-btn notification-btn" type="button" aria-label="消息">
            ♢
            <span class="notice-badge">{{ isAdmin ? 12 : 5 }}</span>
          </button>
          <button class="icon-btn" type="button" aria-label="全屏">↗</button>
          <div class="user-card">
            <div class="user-avatar">{{ userInitial }}</div>
            <strong>{{ user.nickname || user.username || (isAdmin ? 'admin' : 'user01') }}</strong>
            <span>⌄</span>
          </div>
          <button class="logout-btn" @click="logout">退出</button>
        </div>
      </header>

      <section class="content-shell">
        <router-view />
      </section>
    </main>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import maskDetectIconUrl from '../../口罩检测.png'

const route = useRoute()
const user = computed(() => JSON.parse(localStorage.getItem('user') || '{}'))
const isAdmin = computed(() => (user.value.role || '') === 'admin')

const navigation = computed(() => {
  const baseItems = [
    { path: '/dashboard', label: '首页', icon: '⌂' },
    { path: '/detect', label: '图片检测', icon: '▧' },
    { path: '/realtime', label: '实时检测', icon: '◷' },
    { path: '/records', label: '检测记录', icon: '☷' },
    { path: '/alerts', label: '警告记录', icon: '♢' },
    { path: '/stats', label: '统计分析', icon: '▥' }
  ]

  if (isAdmin.value) {
    return [
      ...baseItems,
      { path: '/devices', label: '设备管理', icon: '⚙' },
      { path: '/system', label: '系统管理', icon: '⚙' },
      { path: '/admin/users', label: '用户管理', icon: '♙' }
    ]
  }

  return [
    ...baseItems,
    { path: '/profile', label: '个人中心', icon: '♙' }
  ]
})

const pageMap = {
  '/dashboard': { title: '首页' },
  '/detect': { title: '图片检测' },
  '/realtime': { title: '实时检测' },
  '/records': { title: '检测记录' },
  '/alerts': { title: '警告记录' },
  '/stats': { title: '统计分析' },
  '/devices': { title: '设备管理' },
  '/system': { title: '系统管理' },
  '/profile': { title: '个人中心' },
  '/admin/users': { title: '用户管理' }
}

const currentPage = computed(() => pageMap[route.path] || pageMap['/dashboard'])
const userInitial = computed(() => (user.value.username || (isAdmin.value ? 'A' : 'U')).slice(0, 1).toUpperCase())

const logout = () => {
  localStorage.removeItem('token')
  localStorage.removeItem('user')
  window.location.href = '/login'
}
</script>
