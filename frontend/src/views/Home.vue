<template>
  <div class="container home-layout">
    <!-- 主列：文章列表 -->
    <section class="main-col">
      <div v-if="loading" class="skeleton-list">
        <div v-for="i in 4" :key="i" class="skeleton-card skeleton" />
      </div>

      <template v-else-if="posts.length">
        <PostCard v-for="post in posts" :key="post.id" :post="post" />
        <Pagination :current="page" :pages="pages" @change="changePage" />
      </template>

      <EmptyState v-else title="暂无文章" desc="快去写第一篇文章吧！" icon="📝" />
    </section>

    <!-- 侧边栏 -->
    <aside class="sidebar">
      <!-- 标签云 -->
      <div class="widget card">
        <h3 class="widget-title">标签云</h3>
        <div v-if="tags.length" class="tag-cloud">
          <TagBadge v-for="tag in tags" :key="tag.id" :tag="tag" />
        </div>
        <p v-else class="widget-empty">暂无标签</p>
      </div>
    </aside>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import PostCard from '../components/PostCard.vue'
import TagBadge from '../components/TagBadge.vue'
import Pagination from '../components/Pagination.vue'
import EmptyState from '../components/EmptyState.vue'
import { postsApi } from '../api/posts.js'
import { tagsApi } from '../api/tags.js'

const posts = ref([])
const page = ref(1)
const pages = ref(1)
const tags = ref([])
const loading = ref(true)

async function fetchPosts() {
  loading.value = true
  try {
    const res = await postsApi.list({ page: page.value, size: 8 })
    posts.value = res.data.items
    pages.value = res.data.pages
  } finally {
    loading.value = false
  }
}

async function fetchTags() {
  const res = await tagsApi.list()
  tags.value = res.data.slice(0, 20)
}

function changePage(p) {
  page.value = p
  fetchPosts()
  window.scrollTo({ top: 0, behavior: 'smooth' })
}

onMounted(() => {
  fetchPosts()
  fetchTags()
})
</script>

<style scoped>
.home-layout { display: grid; grid-template-columns: 1fr 280px; gap: 2rem; padding-top: .5rem; }
@media (max-width: 768px) { .home-layout { grid-template-columns: 1fr; } .sidebar { order: -1; } }
.main-col { display: flex; flex-direction: column; gap: 1.25rem; }
.sidebar { display: flex; flex-direction: column; gap: 1.25rem; }
.widget { padding: 1.25rem; }
.widget-title { font-size: 1rem; font-weight: 700; margin-bottom: .75rem; }
.tag-cloud { display: flex; flex-wrap: wrap; gap: .5rem; }
.widget-empty { font-size: .875rem; color: var(--color-text-muted); }
.skeleton-card { height: 140px; border-radius: var(--radius); }
.skeleton-list { display: flex; flex-direction: column; gap: 1.25rem; }
</style>
