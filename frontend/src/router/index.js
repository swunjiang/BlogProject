import { createRouter, createWebHistory } from 'vue-router'

import Admin from '../views/Admin.vue'
import Editor from '../views/Editor.vue'
import Login from '../views/Login.vue'
import PostDetail from '../views/PostDetail.vue'
import PostList from '../views/PostList.vue'
import { useAuthStore } from '../stores/auth'

const routes = [
  { path: '/', name: 'posts', component: PostList },
  { path: '/posts/:id', name: 'post-detail', component: PostDetail, props: true },
  { path: '/login', name: 'login', component: Login },
  { path: '/admin', name: 'admin', component: Admin, meta: { requiresAuth: true } },
  { path: '/editor/:id?', name: 'editor', component: Editor, meta: { requiresAuth: true } }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to) => {
  const auth = useAuthStore()
  if (to.meta.requiresAuth && !auth.isAuthenticated) {
    return { name: 'login', query: { redirect: to.fullPath } }
  }
})

export default router

