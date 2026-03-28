<template>
  <div class="container admin-page">
    <div class="page-header">
      <h1>管理后台</h1>
      <RouterLink to="/admin/posts/new" class="btn btn-primary">✍️ 写新文章</RouterLink>
    </div>

    <!-- 统计卡片 -->
    <div class="stats-grid">
      <div class="stat-card card">
        <div class="stat-icon">📝</div>
        <div class="stat-body">
          <div class="stat-num">{{ stats.totalPosts }}</div>
          <div class="stat-label">文章总数</div>
        </div>
      </div>
      <div class="stat-card card">
        <div class="stat-icon">👁</div>
        <div class="stat-body">
          <div class="stat-num">{{ stats.totalViews }}</div>
          <div class="stat-label">总阅读数</div>
        </div>
      </div>
      <div class="stat-card card">
        <div class="stat-icon">🏷️</div>
        <div class="stat-body">
          <div class="stat-num">{{ stats.totalTags }}</div>
          <div class="stat-label">标签数量</div>
        </div>
      </div>
    </div>

    <!-- 快速导航 -->
    <div class="quick-nav">
      <RouterLink to="/admin/posts" class="nav-btn card">
        <span class="nav-icon">📄</span>
        <span>文章管理</span>
      </RouterLink>
      <RouterLink to="/admin/comments" class="nav-btn card">
        <span class="nav-icon">💬</span>
        <span>评论管理</span>
      </RouterLink>
      <RouterLink to="/admin/tags" class="nav-btn card">
        <span class="nav-icon">🏷️</span>
        <span>标签管理</span>
      </RouterLink>
    </div>

    <!-- 最近文章 -->
    <div v-if="recentPosts.length" class="recent-posts card">
      <h2 class="section-title">最近文章</h2>
      <table class="simple-table">
        <thead><tr><th>标题</th><th>状态</th><th>阅读</th><th>操作</th></tr></thead>
        <tbody>
          <tr v-for="p in recentPosts" :key="p.id">
            <td><RouterLink :to="`/posts/${p.slug}`">{{ p.title }}</RouterLink></td>
            <td><span :class="['status-badge', p.status]">{{ p.status === 'published' ? '已发布' : '草稿' }}</span></td>
            <td>{{ p.view_count }}</td>
            <td><RouterLink :to="`/admin/posts/${p.id}/edit`" class="link-sm">编辑</RouterLink></td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { RouterLink } from 'vue-router'
import { postsApi } from '../../api/posts.js'
import { tagsApi } from '../../api/tags.js'
import { useAuthStore } from '../../stores/auth.js'

const auth = useAuthStore()
const stats = ref({ totalPosts: 0, totalViews: 0, totalTags: 0 })
const recentPosts = ref([])

onMounted(async () => {
  const [pubRes, draftRes, tagsRes] = await Promise.all([
    postsApi.list({ page: 1, size: 5 }),
    postsApi.list({ page: 1, size: 5, status: 'draft' }),
    tagsApi.list(),
  ])
  const pub = pubRes.data
  const draft = draftRes.data
  stats.value = {
    totalPosts: pub.total + draft.total,
    totalViews: pub.items.reduce((s, p) => s + p.view_count, 0),
    totalTags: tagsRes.data.length,
  }
  recentPosts.value = pub.items
})
</script>

<style scoped>
.admin-page { padding-bottom: 3rem; }
.page-header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 1.5rem; }
h1 { font-size: 1.5rem; font-weight: 700; }
.stats-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 1rem; margin-bottom: 1.5rem; }
@media (max-width: 600px) { .stats-grid { grid-template-columns: 1fr; } }
.stat-card { padding: 1.25rem; display: flex; gap: 1rem; align-items: center; }
.stat-icon { font-size: 2rem; }
.stat-num { font-size: 1.75rem; font-weight: 700; }
.stat-label { font-size: .8rem; color: var(--color-text-muted); }
.quick-nav { display: flex; gap: 1rem; margin-bottom: 1.5rem; flex-wrap: wrap; }
.nav-btn { padding: 1rem 1.5rem; display: flex; gap: .75rem; align-items: center; font-weight: 500; text-decoration: none; color: var(--color-text); transition: box-shadow .15s; }
.nav-btn:hover { box-shadow: var(--shadow-md); text-decoration: none; }
.nav-icon { font-size: 1.25rem; }
.recent-posts { padding: 1.25rem; }
.section-title { font-size: 1rem; font-weight: 700; margin-bottom: 1rem; }
.simple-table { width: 100%; border-collapse: collapse; font-size: .9rem; }
.simple-table th,.simple-table td { padding: .6rem .75rem; border-bottom: 1px solid var(--color-border); text-align: left; }
.simple-table th { font-weight: 600; color: var(--color-text-muted); font-size: .8rem; }
.status-badge { padding: .15rem .5rem; border-radius: 999px; font-size: .75rem; font-weight: 500; }
.status-badge.published { background: #dcfce7; color: #15803d; }
.status-badge.draft { background: #fef9c3; color: #a16207; }
.link-sm { font-size: .8rem; color: var(--color-primary); }
</style>
