<template>
  <div class="container home-layout">
    <!-- 主列：文章列表 -->
    <section class="main-col">
      <div class="dispatches-header">
        <span class="section-label">最新文章</span>
      </div>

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
        <h3 class="widget-title section-label">标签云</h3>
        <div v-if="tags.length" class="tag-cloud">
          <TagBadge v-for="tag in tags" :key="tag.id" :tag="tag" />
        </div>
        <p v-else class="widget-empty">暂无标签</p>
      </div>

      <!-- 编辑区（登录用户） -->
      <div v-if="auth.isLoggedIn" class="widget card editor-space">
        <h3 class="widget-title section-label">创作空间</h3>
        <div class="editor-links">
          <RouterLink to="/admin/posts/new" class="editor-link">
            <span class="el-icon">✍️</span>
            <span>写新文章</span>
          </RouterLink>
          <RouterLink v-if="auth.isAdmin" to="/admin" class="editor-link">
            <span class="el-icon">⚡</span>
            <span>管理后台</span>
          </RouterLink>
          <RouterLink v-if="auth.isAdmin" to="/admin/tags" class="editor-link">
            <span class="el-icon">🏷️</span>
            <span>管理标签</span>
          </RouterLink>
        </div>
      </div>
    </aside>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { RouterLink } from 'vue-router'
import PostCard from '../components/PostCard.vue'
import TagBadge from '../components/TagBadge.vue'
import Pagination from '../components/Pagination.vue'
import EmptyState from '../components/EmptyState.vue'
import { postsApi } from '../api/posts.js'
import { tagsApi } from '../api/tags.js'
import { useAuthStore } from '../stores/auth.js'

const auth = useAuthStore()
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
.home-layout { display: grid; grid-template-columns: 1fr 268px; gap: 2rem; padding-top: .75rem; }
@media (max-width: 768px) { .home-layout { grid-template-columns: 1fr; } .sidebar { order: -1; } }

.dispatches-header { text-align: center; margin-bottom: 1.5rem; }

.main-col { display: flex; flex-direction: column; gap: 1.25rem; }
.sidebar { display: flex; flex-direction: column; gap: 1.25rem; }

.widget { padding: 1.25rem; }
.widget-title { display: block; margin-bottom: 1rem; }
.tag-cloud { display: flex; flex-wrap: wrap; gap: .5rem; }
.widget-empty { font-size: .875rem; color: var(--color-text-muted); }

.editor-space { border-left: 2px solid var(--color-primary); }
.editor-links { display: flex; flex-direction: column; gap: .25rem; }
.editor-link {
  display: flex; align-items: center; gap: .6rem;
  padding: .5rem .6rem; border-radius: var(--radius);
  font-size: .85rem; color: var(--color-text-muted);
  transition: all .2s;
}
.editor-link:hover { background: var(--color-surface-2); color: var(--color-primary); }
.el-icon { font-size: .9rem; width: 1.2rem; }

.skeleton-card { height: 200px; }
.skeleton-list { display: flex; flex-direction: column; gap: 1.25rem; }
</style>
