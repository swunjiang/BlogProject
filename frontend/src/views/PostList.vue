<template>
  <section>
    <div class="section-title">
      <h1>文章列表</h1>
      <span class="muted">共 {{ total }} 篇</span>
    </div>

    <div class="filters">
      <select v-model="filters.category_id" @change="loadPosts(1)">
        <option value="">全部分类</option>
        <option v-for="category in categories" :key="category.id" :value="category.id">
          {{ category.name }}
        </option>
      </select>
      <select v-model="filters.tag_id" @change="loadPosts(1)">
        <option value="">全部标签</option>
        <option v-for="tag in tags" :key="tag.id" :value="tag.id">
          {{ tag.name }}
        </option>
      </select>
    </div>

    <div class="post-list">
      <article v-for="post in posts" :key="post.id" class="post-card">
        <img v-if="post.cover_url" class="cover" :src="post.cover_url" :alt="post.title" />
        <div>
          <RouterLink class="post-title" :to="`/posts/${post.id}`">{{ post.title }}</RouterLink>
          <p class="muted">
            {{ post.category?.name || '未分类' }} · {{ formatDate(post.created_at) }}
          </p>
          <p>{{ post.summary || '暂无摘要' }}</p>
          <div class="tag-row">
            <span v-for="tag in post.tags" :key="tag.id">{{ tag.name }}</span>
          </div>
        </div>
      </article>
    </div>

    <div class="pager">
      <button :disabled="page <= 1" @click="loadPosts(page - 1)">上一页</button>
      <span>第 {{ page }} 页</span>
      <button :disabled="page * pageSize >= total" @click="loadPosts(page + 1)">下一页</button>
    </div>
  </section>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'

import { fetchCategories, fetchPosts, fetchTags } from '../api/blog'

const posts = ref([])
const categories = ref([])
const tags = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = 10
const filters = reactive({
  category_id: '',
  tag_id: ''
})

function formatDate(value) {
  return new Date(value).toLocaleDateString()
}

async function loadPosts(nextPage = page.value) {
  page.value = nextPage
  const data = await fetchPosts({
    page: page.value,
    page_size: pageSize,
    published_only: true,
    category_id: filters.category_id || undefined,
    tag_id: filters.tag_id || undefined
  })
  posts.value = data.items
  total.value = data.total
}

onMounted(async () => {
  const [categoryList, tagList] = await Promise.all([fetchCategories(), fetchTags()])
  categories.value = categoryList
  tags.value = tagList
  await loadPosts()
})
</script>

