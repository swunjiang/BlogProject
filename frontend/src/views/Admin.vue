<template>
  <section class="page-grid">
    <div>
      <div class="section-title">
        <h1>后台管理</h1>
        <RouterLink class="primary small" to="/editor">新建文章</RouterLink>
      </div>

      <div class="admin-list">
        <article v-for="post in posts" :key="post.id" class="item-card">
          <div>
            <h2>{{ post.title }}</h2>
            <p class="muted">
              {{ post.published ? '已发布' : '草稿' }} · {{ formatDate(post.created_at) }}
            </p>
          </div>
          <div class="actions">
            <RouterLink :to="`/posts/${post.id}`">查看</RouterLink>
            <RouterLink :to="`/editor/${post.id}`">编辑</RouterLink>
            <button class="danger" @click="removePost(post.id)">删除</button>
          </div>
        </article>
      </div>
    </div>

    <aside class="side-panel">
      <h2>分类</h2>
      <form class="inline-form" @submit.prevent="addCategory">
        <input v-model.trim="categoryName" placeholder="分类名" required />
        <button>添加</button>
      </form>
      <ul class="compact-list">
        <li v-for="category in categories" :key="category.id">
          <span>{{ category.name }}</span>
          <button class="plain" @click="removeCategory(category.id)">删除</button>
        </li>
      </ul>

      <h2>标签</h2>
      <form class="inline-form" @submit.prevent="addTag">
        <input v-model.trim="tagName" placeholder="标签名" required />
        <button>添加</button>
      </form>
      <ul class="compact-list">
        <li v-for="tag in tags" :key="tag.id">
          <span>{{ tag.name }}</span>
          <button class="plain" @click="removeTag(tag.id)">删除</button>
        </li>
      </ul>
    </aside>
  </section>
</template>

<script setup>
import { onMounted, ref } from 'vue'

import {
  createCategory,
  createTag,
  deleteCategory,
  deletePost,
  deleteTag,
  fetchCategories,
  fetchPosts,
  fetchTags
} from '../api/blog'

const posts = ref([])
const categories = ref([])
const tags = ref([])
const categoryName = ref('')
const tagName = ref('')

function formatDate(value) {
  return new Date(value).toLocaleString()
}

async function loadAll() {
  const [postPage, categoryList, tagList] = await Promise.all([
    fetchPosts({ page: 1, page_size: 50 }),
    fetchCategories(),
    fetchTags()
  ])
  posts.value = postPage.items
  categories.value = categoryList
  tags.value = tagList
}

async function addCategory() {
  await createCategory({ name: categoryName.value })
  categoryName.value = ''
  categories.value = await fetchCategories()
}

async function removeCategory(id) {
  await deleteCategory(id)
  categories.value = await fetchCategories()
}

async function addTag() {
  await createTag({ name: tagName.value })
  tagName.value = ''
  tags.value = await fetchTags()
}

async function removeTag(id) {
  await deleteTag(id)
  tags.value = await fetchTags()
}

async function removePost(id) {
  if (!window.confirm('确认删除这篇文章？')) return
  await deletePost(id)
  posts.value = posts.value.filter((post) => post.id !== id)
}

onMounted(loadAll)
</script>

