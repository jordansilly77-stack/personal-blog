<template>
  <div class="container editor-page">
    <div class="page-header">
      <RouterLink to="/admin/posts" class="back-link">← 返回文章列表</RouterLink>
      <h1>{{ isEdit ? '编辑文章' : '新建文章' }}</h1>
    </div>

    <div v-if="loadingPost" class="skeleton" style="height:600px;border-radius:8px;" />

    <form v-else class="editor-form" @submit.prevent="handleSubmit">
      <div class="editor-layout">
        <!-- 左侧：编辑器主体 -->
        <div class="editor-main">
          <div class="form-group">
            <label class="form-label">标题 *</label>
            <input v-model="form.title" class="form-input" placeholder="文章标题" required />
          </div>
          <div class="form-group">
            <label class="form-label">内容 *（Markdown）</label>
            <MarkdownEditor v-model="form.content" />
          </div>
        </div>

        <!-- 右侧：元信息面板 -->
        <aside class="meta-panel">
          <div class="panel-section card">
            <h3 class="panel-title">发布设置</h3>

            <div class="form-group">
              <label class="form-label">Slug（URL 标识）*</label>
              <input v-model="form.slug" class="form-input" placeholder="my-first-post" :disabled="isEdit" />
              <span v-if="isEdit" class="form-hint">发布后 slug 不可修改</span>
            </div>

            <div class="form-group">
              <label class="form-label">摘要</label>
              <textarea v-model="form.summary" class="form-input" rows="3" placeholder="文章摘要（可选）" />
            </div>

            <div class="form-group">
              <label class="form-label">封面图 URL</label>
              <input v-model="form.cover_image" class="form-input" placeholder="https://..." />
            </div>

            <div class="form-group">
              <label class="form-label">标签</label>
              <div class="tag-selector">
                <label v-for="tag in allTags" :key="tag.id" class="tag-check">
                  <input type="checkbox" :value="tag.id" v-model="form.tag_ids" />
                  <span>{{ tag.name }}</span>
                </label>
              </div>
              <span v-if="!allTags.length" class="form-hint">先去 <RouterLink to="/admin/tags">标签管理</RouterLink> 创建标签</span>
            </div>

            <div class="form-group">
              <label class="form-label">状态</label>
              <select v-model="form.status" class="form-input">
                <option value="draft">草稿</option>
                <option value="published">已发布</option>
              </select>
            </div>

            <div v-if="errorMsg" class="alert alert-error">{{ errorMsg }}</div>

            <div class="panel-actions">
              <button class="btn btn-outline btn-sm" type="button" @click="saveDraft">保存草稿</button>
              <button class="btn btn-primary" type="submit" :disabled="saving">
                {{ saving ? '保存中…' : (isEdit ? '保存修改' : '发布文章') }}
              </button>
            </div>
          </div>
        </aside>
      </div>
    </form>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import MarkdownEditor from '../../components/MarkdownEditor.vue'
import { postsApi } from '../../api/posts.js'
import { tagsApi } from '../../api/tags.js'

const route = useRoute()
const router = useRouter()

const isEdit = computed(() => !!route.params.id)
const form = ref({
  title: '',
  slug: '',
  summary: '',
  content: '',
  cover_image: '',
  status: 'published',
  tag_ids: [],
})
const allTags = ref([])
const saving = ref(false)
const loadingPost = ref(false)
const errorMsg = ref('')

async function load() {
  const [tagsRes] = await Promise.all([tagsApi.list()])
  allTags.value = tagsRes.data

  if (isEdit.value) {
    loadingPost.value = true
    try {
      // 通过文章列表找到 slug，或直接用 ID 找（API 支持 slug，先拿列表）
      const listRes = await postsApi.list({ page: 1, size: 200, status: 'draft' })
      const pubRes = await postsApi.list({ page: 1, size: 200 })
      const all = [...(listRes.data?.items || []), ...(pubRes.data?.items || [])]
      const found = all.find(p => String(p.id) === String(route.params.id))
      if (found) {
        const detailRes = await postsApi.get(found.slug)
        const p = detailRes.data
        form.value = {
          title: p.title,
          slug: p.slug,
          summary: p.summary || '',
          content: p.content,
          cover_image: p.cover_image || '',
          status: p.status,
          tag_ids: p.tags?.map(t => t.id) || [],
        }
      }
    } finally {
      loadingPost.value = false
    }
  }
}

async function handleSubmit() {
  errorMsg.value = ''
  saving.value = true
  try {
    if (isEdit.value) {
      await postsApi.update(route.params.id, {
        title: form.value.title,
        summary: form.value.summary,
        content: form.value.content,
        cover_image: form.value.cover_image || null,
        status: form.value.status,
        tag_ids: form.value.tag_ids,
      })
    } else {
      await postsApi.create(form.value)
    }
    router.push('/admin/posts')
  } catch (e) {
    errorMsg.value = e.response?.data?.message || '保存失败'
  } finally {
    saving.value = false
  }
}

async function saveDraft() {
  form.value.status = 'draft'
  await handleSubmit()
}

onMounted(load)
</script>

<style scoped>
.editor-page { padding-bottom: 3rem; }
.page-header { margin-bottom: 1.5rem; }
.back-link { font-size: .875rem; color: var(--color-text-muted); }
h1 { font-size: 1.5rem; font-weight: 700; margin-top: .25rem; }
.editor-layout { display: grid; grid-template-columns: 1fr 320px; gap: 1.5rem; align-items: start; }
@media (max-width: 900px) { .editor-layout { grid-template-columns: 1fr; } }
.editor-main { display: flex; flex-direction: column; gap: 1rem; }
.panel-section { padding: 1.25rem; }
.panel-title { font-size: 1rem; font-weight: 700; margin-bottom: 1rem; }
.panel-actions { display: flex; gap: .75rem; justify-content: flex-end; margin-top: .5rem; }
.tag-selector { display: flex; flex-wrap: wrap; gap: .5rem; }
.tag-check { display: flex; align-items: center; gap: .3rem; font-size: .875rem; cursor: pointer; }
.form-hint { font-size: .78rem; color: var(--color-text-muted); margin-top: .2rem; display: block; }
</style>
