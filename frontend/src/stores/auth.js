import { defineStore } from 'pinia'

import http from '../api/http'

const TOKEN_KEY = 'blog_token'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: localStorage.getItem(TOKEN_KEY) || '',
    user: null
  }),
  getters: {
    isAuthenticated: (state) => Boolean(state.token)
  },
  actions: {
    setToken(token) {
      this.token = token
      localStorage.setItem(TOKEN_KEY, token)
    },
    async login(payload) {
      const { data } = await http.post('/auth/login', payload)
      this.setToken(data.access_token)
      await this.fetchMe()
    },
    async register(payload) {
      await http.post('/auth/register', payload)
    },
    async fetchMe() {
      if (!this.token) return
      const { data } = await http.get('/auth/me')
      this.user = data
    },
    logout() {
      this.token = ''
      this.user = null
      localStorage.removeItem(TOKEN_KEY)
    }
  }
})

