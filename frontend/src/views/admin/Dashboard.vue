<template>
  <div class="container admin-page">
    <div class="page-header">
      <h1>管理<span>后台</span></h1>
      <RouterLink to="/admin/posts/new" class="btn btn-primary">✍️ 写新文章</RouterLink>
    </div>

    <!-- 统计卡片 -->
    <div class="stats-grid">
      <div class="stat-card card" data-icon="✍">
        <div class="stat-num">{{ stats.totalPosts }}</div>
        <div class="stat-label">文章总数</div>
        <div class="stat-accent" style="background: var(--color-primary)" />
      </div>
      <div class="stat-card card" data-icon="👁">
        <div class="stat-num">{{ stats.totalViews }}</div>
        <div class="stat-label">总阅读数</div>
        <div class="stat-accent" style="background: var(--color-secondary)" />
      </div>
      <div class="stat-card card" data-icon="🏷">
        <div class="stat-num">{{ stats.totalTags }}</div>
        <div class="stat-label">标签数量</div>
        <div class="stat-accent" style="background: var(--color-tertiary)" />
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
            <td><RouterLink :to="`/admin/posts/${p.slug}/edit`" class="link-sm">编辑</RouterLink></td>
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

.page-header {
  display: flex; align-items: center; justify-content: space-between;
  margin-bottom: 2rem; padding-bottom: 1.25rem;
  border-bottom: 1px solid var(--color-border);
}
h1 {
  font-family: var(--font-heading); font-size: 1.75rem; font-weight: 700;
  font-style: italic; color: var(--color-text);
}
h1 span { color: var(--color-primary); }

/* Stats */
.stats-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 1rem; margin-bottom: 1.75rem; }
@media (max-width: 600px) { .stats-grid { grid-template-columns: 1fr; } }
.stat-card { padding: 1.5rem 1.25rem; position: relative; overflow: hidden; }
.stat-card::after {
  content: attr(data-icon); position: absolute; right: 1rem; top: .75rem;
  font-size: 2.5rem; opacity: .08;
}
.stat-num { font-size: 2rem; font-weight: 700; color: var(--color-text); line-height: 1; margin-bottom: .3rem; }
.stat-label { font-size: .72rem; font-weight: 600; text-transform: uppercase; letter-spacing: .08em; color: var(--color-text-muted); }
.stat-accent { width: 28px; height: 3px; border-radius: 2px; margin-top: .75rem; }

/* Quick nav */
.quick-nav { display: flex; gap: 1rem; margin-bottom: 1.75rem; flex-wrap: wrap; }
.nav-btn {
  padding: .9rem 1.25rem; display: flex; gap: .7rem; align-items: center;
  font-size: .875rem; font-weight: 500; text-decoration: none; color: var(--color-text-muted);
  transition: all .2s; border-radius: var(--radius);
}
.nav-btn:hover { color: var(--color-primary); background: var(--color-surface-2); transform: translateY(-1px); }
.nav-icon { font-size: 1.1rem; }

/* Table */
.recent-posts { padding: 1.25rem 1.5rem; }
.section-title {
  font-size: .68rem; font-weight: 700; letter-spacing: .14em; text-transform: uppercase;
  color: var(--color-text-muted); margin-bottom: 1rem;
  display: flex; align-items: center; gap: .5rem;
}
.section-title::after { content: ''; flex: 1; height: 1px; background: var(--color-border); }
.simple-table { width: 100%; border-collapse: collapse; font-size: .875rem; }
.simple-table th { padding: .5rem .75rem; text-align: left; font-size: .7rem; font-weight: 700; text-transform: uppercase; letter-spacing: .07em; color: var(--color-text-muted); border-bottom: 1px solid var(--color-border); }
.simple-table td { padding: .7rem .75rem; border-bottom: 1px solid rgba(45,55,72,.5); }
.simple-table tr:last-child td { border-bottom: none; }
.simple-table a { color: var(--color-text); transition: color .15s; }
.simple-table a:hover { color: var(--color-primary); }
</style>
