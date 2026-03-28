<template>
  <div class="container admin-page">
    <div class="page-header">
      <h1>文章管理</h1>
      <RouterLink to="/admin/posts/new" class="btn btn-primary">✍️ 新建文章</RouterLink>
    </div>

    <!-- Tab -->
    <div class="tabs">
      <button :class="['tab', { active: statusTab === 'published' }]" @click="setTab('published')">已发布 ({{ pubTotal }})</button>
      <button :class="['tab', { active: statusTab === 'draft' }]" @click="setTab('draft')">草稿 ({{ draftTotal }})</button>
    </div>

    <!-- 搜索 -->
    <div class="search-bar">
      <input v-model="q" class="form-input" placeholder="搜索文章标题…" @keyup.enter="search" style="max-width:320px" />
      <button class="btn btn-outline btn-sm" @click="search">搜索</button>
      <button v-if="q" class="btn btn-sm" style="color:var(--color-text-muted)" @click="clearSearch">清除</button>
    </div>

    <div v-if="loading" class="skeleton-list">
      <div v-for="i in 5" :key="i" class="skeleton" style="height:52px;border-radius:8px;" />
    </div>

    <div v-else-if="posts.length" class="post-table card">
      <table class="simple-table">
        <thead><tr><th>标题</th><th>标签</th><th>阅读</th><th>操作</th></tr></thead>
        <tbody>
          <tr v-for="post in posts" :key="post.id">
            <td>
              <RouterLink :to="`/posts/${post.slug}`" class="post-title-link">{{ post.title }}</RouterLink>
              <span class="post-date">{{ formatDate(post.created_at) }}</span>
            </td>
            <td>
              <div class="tag-list">
                <TagBadge v-for="tag in post.tags" :key="tag.id" :tag="tag" :linkable="false" />
              </div>
            </td>
            <td>{{ post.view_count }}</td>
            <td>
              <div class="row-actions">
                <RouterLink :to="`/admin/posts/${post.slug}/edit`" class="link-sm">编辑</RouterLink>
                <button class="link-sm danger" @click="confirmDelete(post)">删除</button>
              </div>
            </td>
          </tr>
        </tbody>
      </table>
      <div class="table-footer">
        <Pagination :current="page" :pages="pages" @change="changePage" />
      </div>
    </div>

    <EmptyState v-else title="暂无文章" />

    <ConfirmDialog
      v-model="showDelete"
      :title="`删除「${deleteTarget?.title}」`"
      message="确定要删除这篇文章吗？操作不可撤销。"
      :loading="deleting"
      @confirm="doDelete"
    />
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { RouterLink } from 'vue-router'
import TagBadge from '../../components/TagBadge.vue'
import Pagination from '../../components/Pagination.vue'
import EmptyState from '../../components/EmptyState.vue'
import ConfirmDialog from '../../components/ConfirmDialog.vue'
import { postsApi } from '../../api/posts.js'

const statusTab = ref('published')
const posts = ref([])
const page = ref(1)
const pages = ref(1)
const pubTotal = ref(0)
const draftTotal = ref(0)
const loading = ref(true)
const q = ref('')
const showDelete = ref(false)
const deleteTarget = ref(null)
const deleting = ref(false)

async function fetchPosts() {
  loading.value = true
  try {
    const res = await postsApi.list({ page: page.value, size: 15, status: statusTab.value, q: q.value || undefined })
    posts.value = res.data.items
    pages.value = res.data.pages
    if (statusTab.value === 'published') pubTotal.value = res.data.total
    else draftTotal.value = res.data.total
  } finally {
    loading.value = false
  }
}

async function fetchTotals() {
  const [pub, draft] = await Promise.all([
    postsApi.list({ page: 1, size: 1 }),
    postsApi.list({ page: 1, size: 1, status: 'draft' }),
  ])
  pubTotal.value = pub.data.total
  draftTotal.value = draft.data.total
}

function setTab(tab) {
  statusTab.value = tab
  page.value = 1
  q.value = ''
  fetchPosts()
}

function search() { page.value = 1; fetchPosts() }
function clearSearch() { q.value = ''; fetchPosts() }
function changePage(p) { page.value = p; fetchPosts() }

function confirmDelete(post) {
  deleteTarget.value = post
  showDelete.value = true
}

async function doDelete() {
  deleting.value = true
  try {
    await postsApi.delete(deleteTarget.value.id)
    showDelete.value = false
    await fetchPosts()
    await fetchTotals()
  } finally {
    deleting.value = false
  }
}

function formatDate(iso) {
  return iso ? new Date(iso).toLocaleDateString('zh-CN') : ''
}

onMounted(async () => {
  await fetchTotals()
  await fetchPosts()
})
</script>

<style scoped>
.admin-page { padding-bottom: 3rem; }
.page-header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 1.25rem; }
h1 { font-size: 1.5rem; font-weight: 700; }
.tabs { display: flex; gap: 0; border-bottom: 1px solid var(--color-border); margin-bottom: 1rem; }
.tab { padding: .6rem 1.25rem; border: none; background: none; cursor: pointer; font-size: .9rem; color: var(--color-text-muted); border-bottom: 2px solid transparent; margin-bottom: -1px; }
.tab.active { color: var(--color-primary); border-bottom-color: var(--color-primary); font-weight: 500; }
.search-bar { display: flex; gap: .5rem; align-items: center; margin-bottom: 1rem; }
.skeleton-list { display: flex; flex-direction: column; gap: .5rem; }
.post-table { overflow: hidden; }
.simple-table { width: 100%; border-collapse: collapse; font-size: .875rem; }
.simple-table th,.simple-table td { padding: .75rem 1rem; border-bottom: 1px solid var(--color-border); text-align: left; vertical-align: middle; }
.simple-table th { font-weight: 600; color: var(--color-text-muted); font-size: .78rem; background: #f8fafc; }
.post-title-link { font-weight: 500; display: block; }
.post-date { display: block; font-size: .75rem; color: var(--color-text-muted); margin-top: .1rem; }
.tag-list { display: flex; flex-wrap: wrap; gap: .3rem; }
.row-actions { display: flex; gap: .75rem; }
.link-sm { font-size: .8rem; color: var(--color-primary); background: none; border: none; cursor: pointer; padding: 0; }
.link-sm.danger { color: var(--color-danger); }
.table-footer { padding: .75rem 1rem; }
</style>
