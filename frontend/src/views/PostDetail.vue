<template>
  <article v-if="post" class="detail-page">
    <RouterLink to="/">返回列表</RouterLink>
    <img v-if="post.cover_url" class="detail-cover" :src="post.cover_url" :alt="post.title" />
    <h1>{{ post.title }}</h1>
    <p class="muted">
      {{ post.author.username }} · {{ post.category?.name || '未分类' }} · {{ formatDate(post.created_at) }}
    </p>
    <div class="tag-row">
      <span v-for="tag in post.tags" :key="tag.id">{{ tag.name }}</span>
    </div>
    <div ref="previewRef" class="markdown-body"></div>
  </article>
  <p v-else class="muted">加载中...</p>
</template>

<script setup>
import Vditor from 'vditor'
import 'vditor/dist/index.css'
import { nextTick, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'

import { fetchPost } from '../api/blog'

const route = useRoute()
const post = ref(null)
const previewRef = ref(null)

function formatDate(value) {
  return new Date(value).toLocaleString()
}

async function renderPreview() {
  await nextTick()
  if (previewRef.value && post.value) {
    Vditor.preview(previewRef.value, post.value.content, {
      mode: 'light',
      speech: { enable: false }
    })
  }
}

onMounted(async () => {
  post.value = await fetchPost(route.params.id)
  await renderPreview()
})
</script>

