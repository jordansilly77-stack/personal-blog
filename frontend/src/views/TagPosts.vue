<template>
  <div class="container">
    <div v-if="tag" class="tag-header">
      <TagBadge :tag="tag" :linkable="false" class="tag-badge-lg" />
      <h1 class="tag-title">{{ tag.name }}</h1>
      <p class="tag-count">共 {{ total }} 篇文章</p>
    </div>

    <div v-if="loading" class="posts-list">
      <div v-for="i in 4" :key="i" class="skeleton" style="height:120px;border-radius:8px;" />
    </div>
    <template v-else-if="posts.length">
      <div class="posts-list">
        <PostCard v-for="post in posts" :key="post.id" :post="post" />
      </div>
      <Pagination :current="page" :pages="pages" @change="changePage" />
    </template>
    <EmptyState v-else title="该标签下暂无文章" />
  </div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import PostCard from '../components/PostCard.vue'
import TagBadge from '../components/TagBadge.vue'
import Pagination from '../components/Pagination.vue'
import EmptyState from '../components/EmptyState.vue'
import { tagsApi } from '../api/tags.js'

const route = useRoute()
const tag = ref(null)
const posts = ref([])
const page = ref(1)
const pages = ref(1)
const total = ref(0)
const loading = ref(true)

async function load() {
  loading.value = true
  try {
    // 先取标签信息
    const tagsRes = await tagsApi.list()
    tag.value = tagsRes.data.find(t => t.slug === route.params.slug)

    const postsRes = await tagsApi.getPosts(route.params.slug, { page: page.value, size: 8 })
    posts.value = postsRes.data.items
    pages.value = postsRes.data.pages
    total.value = postsRes.data.total
  } catch {
    tag.value = null
  } finally {
    loading.value = false
  }
}

function changePage(p) { page.value = p; load() }

onMounted(load)
watch(() => route.params.slug, () => { page.value = 1; load() })
</script>

<style scoped>
.tag-header { text-align: center; padding: 2rem 0 1.5rem; }
.tag-badge-lg { font-size: 1rem !important; padding: .35rem 1rem !important; }
.tag-title { font-size: 2rem; font-weight: 700; margin: .75rem 0 .25rem; }
.tag-count { color: var(--color-text-muted); font-size: .9rem; }
.posts-list { display: flex; flex-direction: column; gap: 1.25rem; margin-top: 1.5rem; }
</style>
