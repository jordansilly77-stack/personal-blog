<template>
  <div class="container">
    <h1 class="page-title">
      搜索结果
      <span v-if="q" class="keyword">「{{ q }}」</span>
    </h1>

    <!-- 搜索框 -->
    <form class="search-bar" @submit.prevent="doSearch">
      <input v-model="inputQ" class="form-input search-input" placeholder="输入关键词…" />
      <button class="btn btn-primary" type="submit">搜索</button>
    </form>

    <div v-if="loading" class="posts-list">
      <div v-for="i in 4" :key="i" class="skeleton" style="height:120px;border-radius:8px;" />
    </div>
    <template v-else-if="posts.length">
      <p class="result-count">找到 {{ total }} 篇文章</p>
      <div class="posts-list">
        <PostCard v-for="post in posts" :key="post.id" :post="post" />
      </div>
      <Pagination :current="page" :pages="pages" @change="changePage" />
    </template>
    <EmptyState v-else-if="q" title="没有找到相关文章" :desc="`试试换个关键词？`" icon="🔍" />
  </div>
</template>

<script setup>
import { ref, watch, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import PostCard from '../components/PostCard.vue'
import Pagination from '../components/Pagination.vue'
import EmptyState from '../components/EmptyState.vue'
import { postsApi } from '../api/posts.js'

const route = useRoute()
const router = useRouter()
const q = ref(route.query.q || '')
const inputQ = ref(q.value)
const posts = ref([])
const page = ref(1)
const pages = ref(1)
const total = ref(0)
const loading = ref(false)

async function load() {
  if (!q.value) return
  loading.value = true
  try {
    const res = await postsApi.list({ page: page.value, size: 10, q: q.value })
    posts.value = res.data.items
    pages.value = res.data.pages
    total.value = res.data.total
  } finally {
    loading.value = false
  }
}

function doSearch() {
  q.value = inputQ.value.trim()
  page.value = 1
  router.replace({ query: { q: q.value } })
}

function changePage(p) { page.value = p; load() }

watch(q, load)
onMounted(load)
</script>

<style scoped>
.page-title { font-size: 1.75rem; font-weight: 700; margin-bottom: 1.25rem; }
.keyword { color: var(--color-primary); }
.search-bar { display: flex; gap: .75rem; margin-bottom: 1.5rem; max-width: 480px; }
.search-input { flex: 1; }
.result-count { font-size: .875rem; color: var(--color-text-muted); margin-bottom: 1rem; }
.posts-list { display: flex; flex-direction: column; gap: 1.25rem; }
</style>
