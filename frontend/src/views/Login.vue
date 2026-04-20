<template>
  <section class="auth-page">
    <div class="auth-panel">
      <h1>{{ isRegister ? '注册账号' : '登录后台' }}</h1>
      <p class="muted">登录后可以创建分类、标签和 Markdown 文章。</p>

      <form class="form" @submit.prevent="submit">
        <label>
          用户名
          <input v-model.trim="form.username" required minlength="3" autocomplete="username" />
        </label>
        <label v-if="isRegister">
          邮箱
          <input v-model.trim="form.email" required type="email" autocomplete="email" />
        </label>
        <label>
          密码
          <input v-model="form.password" required minlength="6" type="password" autocomplete="current-password" />
        </label>
        <button class="primary" :disabled="loading">{{ loading ? '提交中...' : submitText }}</button>
      </form>

      <p v-if="error" class="error">{{ error }}</p>
      <button class="link-button" @click="isRegister = !isRegister">
        {{ isRegister ? '已有账号，去登录' : '没有账号，先注册' }}
      </button>
    </div>
  </section>
</template>

<script setup>
import { computed, reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { useAuthStore } from '../stores/auth'

const auth = useAuthStore()
const route = useRoute()
const router = useRouter()
const isRegister = ref(false)
const loading = ref(false)
const error = ref('')
const form = reactive({
  username: '',
  email: '',
  password: ''
})

const submitText = computed(() => (isRegister.value ? '注册并登录' : '登录'))

async function submit() {
  loading.value = true
  error.value = ''
  try {
    if (isRegister.value) {
      await auth.register({ ...form })
    }
    await auth.login({ username: form.username, password: form.password })
    router.push(route.query.redirect || '/admin')
  } catch (err) {
    error.value = err.response?.data?.detail || '操作失败，请检查输入'
  } finally {
    loading.value = false
  }
}
</script>

