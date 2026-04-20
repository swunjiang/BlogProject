<template>
  <div class="app-shell">
    <header class="topbar">
      <RouterLink class="brand" to="/">FastAPI Vue Blog</RouterLink>
      <nav class="nav">
        <RouterLink to="/">文章</RouterLink>
        <RouterLink v-if="auth.isAuthenticated" to="/admin">后台</RouterLink>
        <RouterLink v-if="auth.isAuthenticated" to="/editor">写文章</RouterLink>
        <RouterLink v-if="!auth.isAuthenticated" to="/login">登录</RouterLink>
        <button v-else class="link-button" @click="logout">退出</button>
      </nav>
    </header>
    <main class="main">
      <RouterView />
    </main>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'
import { useAuthStore } from './stores/auth'

const auth = useAuthStore()
const router = useRouter()

function logout() {
  auth.logout()
  router.push('/')
}
</script>

