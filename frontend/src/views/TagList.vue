<template>
  <div class="container">
    <h1 class="page-title">标签云</h1>
    <div v-if="loading" class="tag-cloud">
      <div v-for="i in 12" :key="i" class="skeleton" :style="`height:32px;width:${60+i*8}px;border-radius:999px;`" />
    </div>
    <div v-else-if="tags.length" class="tag-cloud">
      <RouterLink
        v-for="tag in tags"
        :key="tag.id"
        :to="{ name: 'TagPosts', params: { slug: tag.slug } }"
        class="tag-item"
        :style="{ background: `${tag.color}18`, color: tag.color, fontSize: calcSize(tag.post_count) }"
      >
        {{ tag.name }}
        <span class="count">{{ tag.post_count }}</span>
      </RouterLink>
    </div>
    <EmptyState v-else title="暂无标签" />
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { RouterLink } from 'vue-router'
import EmptyState from '../components/EmptyState.vue'
import { tagsApi } from '../api/tags.js'

const tags = ref([])
const loading = ref(true)

onMounted(async () => {
  const res = await tagsApi.list()
  tags.value = res.data.sort((a, b) => b.post_count - a.post_count)
  loading.value = false
})

function calcSize(count) {
  const base = 0.85, max = 1.6
  const n = Math.max(0, Math.min(count, 50))
  return `${base + (n / 50) * (max - base)}rem`
}
</script>

<style scoped>
.page-title { font-size: 1.75rem; font-weight: 700; margin-bottom: 2rem; }
.tag-cloud { display: flex; flex-wrap: wrap; gap: .75rem; padding: 1rem 0; }
.tag-item {
  display: inline-flex; align-items: center; gap: .4rem;
  padding: .35rem .9rem;
  border-radius: 999px;
  font-weight: 500;
  text-decoration: none;
  transition: opacity .15s, transform .15s;
}
.tag-item:hover { opacity: .8; transform: translateY(-1px); text-decoration: none; }
.count { font-size: .75em; opacity: .7; }
</style>
