<template>
  <div class="container post-layout" v-if="post">
    <!-- 文章主体 -->
    <article class="post-body card">
      <!-- 头部信息 -->
      <header class="post-header">
        <div class="tags">
          <TagBadge v-for="tag in post.tags" :key="tag.id" :tag="tag" />
        </div>
        <h1 class="post-title">{{ post.title }}</h1>
        <div class="meta">
          <span>{{ post.author?.username }}</span>
          <span class="dot">·</span>
          <span>{{ formatDate(post.published_at) }}</span>
          <span class="dot">·</span>
          <span>👁 {{ post.view_count }} 次阅读</span>
        </div>
      </header>

      <!-- Markdown 内容 -->
      <div class="markdown-body" v-html="renderedContent" />

      <!-- 操作按钮（作者/管理员） -->
      <div v-if="canEdit" class="edit-bar">
        <RouterLink :to="`/admin/posts/${post.slug}/edit`" class="btn btn-outline btn-sm">✏️ 编辑</RouterLink>
        <button class="btn btn-danger btn-sm" @click="showDelete = true">🗑 删除</button>
      </div>
    </article>

    <!-- 评论区 -->
    <section class="comments-section card">
      <h2 class="section-title">评论 ({{ totalComments }})</h2>

      <!-- 发表评论 -->
      <div v-if="auth.isLoggedIn" class="comment-form">
        <textarea
          v-model="newComment"
          class="form-input comment-textarea"
          :placeholder="replyTarget ? `回复 @${replyTarget.author?.username}…` : '写下你的评论…'"
          rows="3"
        />
        <div class="form-actions">
          <button v-if="replyTarget" class="btn btn-outline btn-sm" @click="replyTarget = null">取消回复</button>
          <button class="btn btn-primary btn-sm" :disabled="posting" @click="submitComment">
            {{ posting ? '发送中…' : (replyTarget ? '回复' : '发表评论') }}
          </button>
        </div>
        <div v-if="commentError" class="alert alert-error mt-1">{{ commentError }}</div>
      </div>
      <div v-else class="login-hint">
        <RouterLink to="/login">登录</RouterLink> 后才能发表评论
      </div>

      <!-- 评论列表 -->
      <div v-if="comments.length" class="comment-list">
        <CommentItem
          v-for="c in comments"
          :key="c.id"
          :comment="c"
          :current-user="auth.user"
          :can-reply="true"
          @reply="setReply"
          @delete="confirmDeleteComment"
        />
      </div>
      <EmptyState v-else icon="💬" title="还没有评论" desc="来发表第一条评论吧" />
    </section>

    <ConfirmDialog
      v-model="showDelete"
      title="删除文章"
      message="确定要删除这篇文章吗？操作不可撤销。"
      :loading="deleting"
      @confirm="deletePost"
    />
    <ConfirmDialog
      v-model="showDeleteComment"
      title="删除评论"
      message="确定要删除这条评论吗？"
      @confirm="doDeleteComment"
    />
  </div>

  <!-- 加载骨架 -->
  <div v-else-if="loading" class="container">
    <div class="skeleton" style="height:400px;border-radius:8px;" />
  </div>

  <!-- 404 -->
  <div v-else class="container">
    <EmptyState icon="🔍" title="文章不存在" desc="可能已被删除或链接有误">
      <RouterLink to="/" class="btn btn-primary" style="margin-top:1rem">回到首页</RouterLink>
    </EmptyState>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import { marked } from 'marked'
import hljs from 'highlight.js'
import 'highlight.js/styles/github-dark.css'
import TagBadge from '../components/TagBadge.vue'
import CommentItem from '../components/CommentItem.vue'
import EmptyState from '../components/EmptyState.vue'
import ConfirmDialog from '../components/ConfirmDialog.vue'
import { postsApi } from '../api/posts.js'
import { commentsApi } from '../api/comments.js'
import { useAuthStore } from '../stores/auth.js'

marked.setOptions({
  highlight(code, lang) {
    if (lang && hljs.getLanguage(lang)) return hljs.highlight(code, { language: lang }).value
    return hljs.highlightAuto(code).value
  },
  breaks: true, gfm: true,
})

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()

const post = ref(null)
const comments = ref([])
const loading = ref(true)
const newComment = ref('')
const replyTarget = ref(null)
const posting = ref(false)
const commentError = ref('')
const showDelete = ref(false)
const deleting = ref(false)
const showDeleteComment = ref(false)
const pendingDeleteCommentId = ref(null)

const canEdit = computed(() =>
  auth.isLoggedIn && (auth.isAdmin || auth.user?.id === post.value?.author?.id)
)
const totalComments = computed(() =>
  comments.value.reduce((sum, c) => sum + 1 + (c.replies?.length || 0), 0)
)

const renderedContent = computed(() => marked(post.value?.content || ''))

async function load() {
  loading.value = true
  try {
    const res = await postsApi.get(route.params.slug)
    post.value = res.data
    const cRes = await postsApi.getComments(post.value.id)
    comments.value = cRes.data
  } catch {
    post.value = null
  } finally {
    loading.value = false
  }
}

function setReply(comment) {
  replyTarget.value = comment
  newComment.value = ''
  document.querySelector('.comment-textarea')?.focus()
}

async function submitComment() {
  if (!newComment.value.trim()) return
  commentError.value = ''
  posting.value = true
  try {
    await commentsApi.create({
      post_id: post.value.id,
      content: newComment.value.trim(),
      parent_id: replyTarget.value?.id ?? null,
    })
    newComment.value = ''
    replyTarget.value = null
    const res = await postsApi.getComments(post.value.id)
    comments.value = res.data
  } catch (e) {
    commentError.value = e.response?.data?.message || '发表失败，请重试'
  } finally {
    posting.value = false
  }
}

function confirmDeleteComment(id) {
  pendingDeleteCommentId.value = id
  showDeleteComment.value = true
}

async function doDeleteComment() {
  await commentsApi.delete(pendingDeleteCommentId.value)
  pendingDeleteCommentId.value = null
  const res = await postsApi.getComments(post.value.id)
  comments.value = res.data
}

async function deletePost() {
  deleting.value = true
  try {
    await postsApi.delete(post.value.id)
    router.push('/')
  } finally {
    deleting.value = false
    showDelete.value = false
  }
}

function formatDate(iso) {
  if (!iso) return ''
  return new Date(iso).toLocaleDateString('zh-CN', { year: 'numeric', month: 'long', day: 'numeric' })
}

onMounted(load)
watch(() => route.params.slug, load)
</script>

<style scoped>
.post-layout { display: flex; flex-direction: column; gap: 1.5rem; max-width: 780px; }
.post-body { padding: 2rem 2.5rem; }
@media (max-width: 600px) { .post-body { padding: 1.25rem; } }
.post-header { margin-bottom: 1.5rem; }
.tags { display: flex; flex-wrap: wrap; gap: .4rem; margin-bottom: .75rem; }
.post-title { font-size: 2rem; font-weight: 800; line-height: 1.3; margin-bottom: .75rem; }
.meta { display: flex; gap: .5rem; font-size: .875rem; color: var(--color-text-muted); flex-wrap: wrap; }
.dot { opacity: .5; }
.edit-bar { display: flex; gap: .75rem; margin-top: 2rem; padding-top: 1rem; border-top: 1px solid var(--color-border); }
.comments-section { padding: 1.5rem; }
.section-title { font-size: 1.2rem; font-weight: 700; margin-bottom: 1rem; }
.comment-form { margin-bottom: 1.25rem; }
.comment-textarea { resize: vertical; min-height: 80px; }
.form-actions { display: flex; justify-content: flex-end; gap: .5rem; margin-top: .5rem; }
.login-hint { font-size: .9rem; color: var(--color-text-muted); padding: 1rem 0; }
.comment-list { margin-top: 1rem; }
.mt-1 { margin-top: .5rem; }
</style>
