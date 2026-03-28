<template>
  <div class="container admin-page">
    <h1>评论管理</h1>
    <p class="sub">评论默认自动审核通过，可在此删除不当评论。</p>

    <div v-if="loading" class="skeleton-list">
      <div v-for="i in 5" :key="i" class="skeleton" style="height:64px;border-radius:8px;" />
    </div>

    <div v-else-if="comments.length" class="comment-table card">
      <table class="simple-table">
        <thead><tr><th>评论内容</th><th>评论者</th><th>文章</th><th>时间</th><th>操作</th></tr></thead>
        <tbody>
          <tr v-for="c in comments" :key="c.id">
            <td class="content-cell">{{ truncate(c.content, 60) }}</td>
            <td>{{ c.author?.username }}</td>
            <td><RouterLink :to="`/posts/${c.post_slug}`" class="link-sm">{{ truncate(c.post_title, 20) }}</RouterLink></td>
            <td class="date-cell">{{ formatDate(c.created_at) }}</td>
            <td><button class="link-sm danger" @click="confirmDel(c)">删除</button></td>
          </tr>
        </tbody>
      </table>
    </div>

    <EmptyState v-else title="暂无评论" />

    <ConfirmDialog
      v-model="showDelete"
      title="删除评论"
      message="确定要删除这条评论吗？"
      :loading="deleting"
      @confirm="doDelete"
    />
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { RouterLink } from 'vue-router'
import EmptyState from '../../components/EmptyState.vue'
import ConfirmDialog from '../../components/ConfirmDialog.vue'
import { postsApi } from '../../api/posts.js'
import { commentsApi } from '../../api/comments.js'

const comments = ref([])   // 扁平列表，含文章信息
const loading = ref(true)
const showDelete = ref(false)
const deleteTarget = ref(null)
const deleting = ref(false)

async function load() {
  loading.value = true
  try {
    // 遍历所有文章，收集评论
    const pubRes = await postsApi.list({ page: 1, size: 100 })
    const all = []
    for (const post of pubRes.data.items) {
      const cRes = await postsApi.getComments(post.id)
      for (const c of cRes.data) {
        all.push({ ...c, post_title: post.title, post_slug: post.slug })
        for (const r of (c.replies || [])) {
          all.push({ ...r, post_title: post.title, post_slug: post.slug })
        }
      }
    }
    comments.value = all.sort((a, b) => new Date(b.created_at) - new Date(a.created_at))
  } finally {
    loading.value = false
  }
}

function confirmDel(c) { deleteTarget.value = c; showDelete.value = true }

async function doDelete() {
  deleting.value = true
  try {
    await commentsApi.delete(deleteTarget.value.id)
    showDelete.value = false
    await load()
  } finally {
    deleting.value = false
  }
}

function truncate(str, len) { return str?.length > len ? str.slice(0, len) + '…' : str }
function formatDate(iso) { return iso ? new Date(iso).toLocaleDateString('zh-CN') : '' }

onMounted(load)
</script>

<style scoped>
.admin-page { padding-bottom: 3rem; }
h1 { font-size: 1.5rem; font-weight: 700; margin-bottom: .25rem; }
.sub { font-size: .875rem; color: var(--color-text-muted); margin-bottom: 1.25rem; }
.skeleton-list { display: flex; flex-direction: column; gap: .5rem; }
.comment-table { overflow-x: auto; }
.simple-table { width: 100%; border-collapse: collapse; font-size: .875rem; }
.simple-table th,.simple-table td { padding: .75rem 1rem; border-bottom: 1px solid var(--color-border); text-align: left; vertical-align: middle; }
.simple-table th { font-weight: 600; color: var(--color-text-muted); font-size: .78rem; background: #f8fafc; }
.content-cell { max-width: 300px; word-break: break-word; }
.date-cell { white-space: nowrap; font-size: .8rem; color: var(--color-text-muted); }
.link-sm { font-size: .8rem; color: var(--color-primary); background: none; border: none; cursor: pointer; padding: 0; }
.link-sm.danger { color: var(--color-danger); }
</style>
