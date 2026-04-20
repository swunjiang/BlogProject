<template>
  <section class="editor-page">
    <div class="section-title">
      <h1>{{ postId ? '编辑文章' : '新建文章' }}</h1>
      <RouterLink to="/admin">返回后台</RouterLink>
    </div>

    <form class="editor-form" @submit.prevent="submit">
      <label>
        标题
        <input v-model.trim="form.title" required maxlength="200" />
      </label>
      <label>
        摘要
        <textarea v-model.trim="form.summary" rows="3" maxlength="500" />
      </label>
      <label>
        封面图 URL
        <input v-model.trim="form.cover_url" placeholder="/media/uploads/example.png" />
      </label>

      <div class="two-columns">
        <label>
          分类
          <select v-model="form.category_id">
            <option value="">不选择</option>
            <option v-for="category in categories" :key="category.id" :value="category.id">
              {{ category.name }}
            </option>
          </select>
        </label>
        <label class="checkbox-line">
          <input v-model="form.published" type="checkbox" />
          发布文章
        </label>
      </div>

      <fieldset class="tag-box">
        <legend>标签</legend>
        <label v-for="tag in tags" :key="tag.id" class="tag-choice">
          <input v-model="form.tag_ids" type="checkbox" :value="tag.id" />
          {{ tag.name }}
        </label>
      </fieldset>

      <div id="vditor-editor" class="editor-host"></div>

      <div class="actions">
        <button class="primary" :disabled="saving">{{ saving ? '保存中...' : '保存文章' }}</button>
        <span v-if="message" class="muted">{{ message }}</span>
      </div>
    </form>
  </section>
</template>

<script setup>
import Vditor from 'vditor'
import 'vditor/dist/index.css'
import { computed, onBeforeUnmount, onMounted, reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { API_BASE_URL } from '../api/http'
import { createPost, fetchCategories, fetchPost, fetchTags, updatePost } from '../api/blog'
import { useAuthStore } from '../stores/auth'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()
const postId = computed(() => route.params.id)
const categories = ref([])
const tags = ref([])
const saving = ref(false)
const message = ref('')
let editor = null

const form = reactive({
  title: '',
  summary: '',
  cover_url: '',
  published: false,
  category_id: '',
  tag_ids: []
})

function uploadHeaders() {
  return auth.token ? { Authorization: `Bearer ${auth.token}` } : {}
}

function buildPayload() {
  return {
    title: form.title,
    summary: form.summary || null,
    content: editor.getValue(),
    cover_url: form.cover_url || null,
    published: form.published,
    category_id: form.category_id ? Number(form.category_id) : null,
    tag_ids: form.tag_ids.map(Number)
  }
}

async function loadOptions() {
  const [categoryList, tagList] = await Promise.all([fetchCategories(), fetchTags()])
  categories.value = categoryList
  tags.value = tagList
}

async function loadPost() {
  if (!postId.value) return
  const post = await fetchPost(postId.value)
  form.title = post.title
  form.summary = post.summary || ''
  form.cover_url = post.cover_url || ''
  form.published = post.published
  form.category_id = post.category?.id || ''
  form.tag_ids = post.tags.map((tag) => tag.id)
  editor?.setValue(post.content || '', true)
}

async function submit() {
  saving.value = true
  message.value = ''
  try {
    const payload = buildPayload()
    const saved = postId.value
      ? await updatePost(postId.value, payload)
      : await createPost(payload)
    message.value = '已保存'
    router.push(`/editor/${saved.id}`)
  } finally {
    saving.value = false
  }
}

onMounted(async () => {
  editor = new Vditor('vditor-editor', {
    height: 520,
    mode: 'ir',
    cache: { enable: false },
    placeholder: '在这里编写 Markdown 内容...',
    upload: {
      url: `${API_BASE_URL}/upload/images`,
      fieldName: 'file[]',
      multiple: true,
      accept: 'image/*',
      headers: uploadHeaders(),
      format(_files, responseText) {
        return responseText
      }
    }
  })
  await loadOptions()
  await loadPost()
})

onBeforeUnmount(() => {
  editor?.destroy()
})
</script>

