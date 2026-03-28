<template>
  <article class="post-card card">
    <!-- 封面图（有则显示） -->
    <RouterLink v-if="post.cover_image" :to="{ name: 'PostDetail', params: { slug: post.slug } }" class="cover-link">
      <div class="cover" :style="{ backgroundImage: `url(${post.cover_image})` }" />
    </RouterLink>

    <div class="body">
      <!-- 标签 -->
      <div v-if="post.tags?.length" class="tags">
        <TagBadge v-for="tag in post.tags.slice(0,3)" :key="tag.id" :tag="tag" />
      </div>

      <!-- 标题 -->
      <RouterLink :to="{ name: 'PostDetail', params: { slug: post.slug } }" class="title-link">
        <h2 class="title">{{ post.title }}</h2>
      </RouterLink>

      <!-- 摘要 -->
      <p v-if="post.summary" class="summary">{{ post.summary }}</p>

      <!-- 元信息 -->
      <div class="meta">
        <span class="author">{{ post.author?.username }}</span>
        <span class="sep">·</span>
        <span class="date">{{ formatDate(post.published_at || post.created_at) }}</span>
        <span class="sep">·</span>
        <span class="views">{{ post.view_count ?? 0 }} 次阅读</span>
      </div>
    </div>
  </article>
</template>

<script setup>
import TagBadge from './TagBadge.vue'
import { RouterLink } from 'vue-router'

defineProps({ post: { type: Object, required: true } })

function formatDate(iso) {
  if (!iso) return ''
  return new Date(iso).toLocaleDateString('zh-CN', { year: 'numeric', month: 'short', day: 'numeric' })
}
</script>

<style scoped>
.post-card { overflow: hidden; transition: box-shadow .25s, transform .25s; }
.post-card:hover { box-shadow: var(--shadow-md); transform: translateY(-2px); }

.cover-link { display: block; }
.cover {
  height: 180px;
  background-size: cover; background-position: center;
  background-color: var(--color-surface-2);
}

.body { padding: 1.25rem 1.4rem 1.4rem; }
.tags { display: flex; flex-wrap: wrap; gap: .4rem; margin-bottom: .75rem; }

.title-link { text-decoration: none; }
.title {
  font-family: var(--font-heading);
  font-size: 1.2rem; font-weight: 700;
  color: var(--color-text); margin-bottom: .5rem; line-height: 1.35;
  transition: color .2s;
}
.title-link:hover .title { color: var(--color-primary); }

.summary {
  font-size: .9rem; color: var(--color-text-muted);
  margin-bottom: .875rem; line-height: 1.65;
  display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden;
}

.meta { display: flex; align-items: center; gap: .4rem; font-size: .78rem; color: var(--color-text-muted); flex-wrap: wrap; }
.sep { opacity: .4; }
.author { color: var(--color-primary); font-weight: 500; }
</style>
