<template>
  <article class="post-card card">
    <RouterLink :to="{ name: 'PostDetail', params: { slug: post.slug } }" class="title-link">
      <h2 class="title">{{ post.title }}</h2>
    </RouterLink>
    <p v-if="post.summary" class="summary">{{ post.summary }}</p>
    <div class="meta">
      <span class="author">{{ post.author?.username }}</span>
      <span class="dot">·</span>
      <span class="date">{{ formatDate(post.published_at || post.created_at) }}</span>
      <span class="dot">·</span>
      <span class="views">👁 {{ post.view_count ?? 0 }}</span>
    </div>
    <div v-if="post.tags?.length" class="tags">
      <TagBadge v-for="tag in post.tags" :key="tag.id" :tag="tag" />
    </div>
  </article>
</template>

<script setup>
import TagBadge from './TagBadge.vue'
import { RouterLink } from 'vue-router'

defineProps({ post: { type: Object, required: true } })

function formatDate(iso) {
  if (!iso) return ''
  return new Date(iso).toLocaleDateString('zh-CN', { year: 'numeric', month: 'long', day: 'numeric' })
}
</script>

<style scoped>
.post-card { padding: 1.5rem; transition: box-shadow .2s; }
.post-card:hover { box-shadow: var(--shadow-md); }
.title-link { text-decoration: none; }
.title { font-size: 1.25rem; font-weight: 700; color: var(--color-text); margin-bottom: .5rem; line-height: 1.4; }
.title:hover { color: var(--color-primary); }
.summary { font-size: .9375rem; color: var(--color-text-muted); margin-bottom: .75rem; line-height: 1.6;
           display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
.meta { display: flex; align-items: center; gap: .4rem; font-size: .825rem; color: var(--color-text-muted); margin-bottom: .75rem; flex-wrap: wrap; }
.dot { opacity: .5; }
.tags { display: flex; flex-wrap: wrap; gap: .4rem; }
</style>
