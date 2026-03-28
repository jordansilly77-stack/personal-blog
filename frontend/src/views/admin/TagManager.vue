<template>
  <div class="container admin-page">
    <h1>标签管理</h1>

    <!-- 新增表单 -->
    <div class="create-form card">
      <h2 class="form-title">新建标签</h2>
      <div class="form-row">
        <div class="form-group">
          <label class="form-label">名称 *</label>
          <input v-model="form.name" class="form-input" placeholder="Python" />
        </div>
        <div class="form-group">
          <label class="form-label">Slug *</label>
          <input v-model="form.slug" class="form-input" placeholder="python" />
        </div>
        <div class="form-group">
          <label class="form-label">颜色</label>
          <div class="color-row">
            <input v-model="form.color" class="form-input" placeholder="#6366f1" style="width:130px" />
            <input type="color" v-model="form.color" class="color-picker" />
          </div>
        </div>
        <button class="btn btn-primary self-end" :disabled="creating" @click="createTag">
          {{ creating ? '创建中…' : '创建' }}
        </button>
      </div>
      <div v-if="createError" class="alert alert-error mt-1">{{ createError }}</div>
    </div>

    <!-- 标签列表 -->
    <div v-if="tags.length" class="tag-list card">
      <table class="simple-table">
        <thead><tr><th>标签</th><th>Slug</th><th>文章数</th><th>操作</th></tr></thead>
        <tbody>
          <tr v-for="tag in tags" :key="tag.id">
            <td>
              <span class="tag-preview" :style="{ background: `${tag.color}20`, color: tag.color }">{{ tag.name }}</span>
            </td>
            <td class="slug-cell">{{ tag.slug }}</td>
            <td>{{ tag.post_count }}</td>
            <td><button class="link-sm danger" @click="confirmDel(tag)">删除</button></td>
          </tr>
        </tbody>
      </table>
    </div>
    <EmptyState v-else-if="!loading" title="暂无标签" />

    <ConfirmDialog
      v-model="showDelete"
      :title="`删除标签「${deleteTarget?.name}」`"
      message="删除标签不会删除文章，只会解除绑定关系。"
      confirm-text="确认删除"
      :loading="deleting"
      @confirm="doDelete"
    />
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import EmptyState from '../../components/EmptyState.vue'
import ConfirmDialog from '../../components/ConfirmDialog.vue'
import { tagsApi } from '../../api/tags.js'

const tags = ref([])
const loading = ref(true)
const form = ref({ name: '', slug: '', color: '#6366f1' })
const creating = ref(false)
const createError = ref('')
const showDelete = ref(false)
const deleteTarget = ref(null)
const deleting = ref(false)

async function load() {
  loading.value = true
  const res = await tagsApi.list()
  tags.value = res.data
  loading.value = false
}

async function createTag() {
  createError.value = ''
  if (!form.value.name || !form.value.slug) { createError.value = '名称和 slug 不能为空'; return }
  creating.value = true
  try {
    await tagsApi.create(form.value)
    form.value = { name: '', slug: '', color: '#6366f1' }
    await load()
  } catch (e) {
    createError.value = e.response?.data?.message || '创建失败'
  } finally {
    creating.value = false
  }
}

function confirmDel(tag) { deleteTarget.value = tag; showDelete.value = true }

async function doDelete() {
  deleting.value = true
  try {
    await tagsApi.delete(deleteTarget.value.id)
    showDelete.value = false
    await load()
  } finally {
    deleting.value = false
  }
}

onMounted(load)
</script>

<style scoped>
.admin-page { padding-bottom: 3rem; }
h1 { font-size: 1.5rem; font-weight: 700; margin-bottom: 1.25rem; }
.create-form { padding: 1.25rem; margin-bottom: 1.25rem; }
.form-title { font-size: 1rem; font-weight: 600; margin-bottom: 1rem; }
.form-row { display: flex; gap: 1rem; align-items: flex-end; flex-wrap: wrap; }
.form-row .form-group { flex: 1; min-width: 140px; margin-bottom: 0; }
.color-row { display: flex; gap: .5rem; align-items: center; }
.color-picker { width: 2.5rem; height: 2.25rem; padding: 2px; border: 1px solid var(--color-border); border-radius: var(--radius); cursor: pointer; }
.self-end { align-self: flex-end; }
.mt-1 { margin-top: .5rem; }
.tag-list { overflow: hidden; }
.simple-table { width: 100%; border-collapse: collapse; font-size: .875rem; }
.simple-table th,.simple-table td { padding: .75rem 1rem; border-bottom: 1px solid var(--color-border); text-align: left; }
.simple-table th { font-weight: 600; color: var(--color-text-muted); font-size: .78rem; background: #f8fafc; }
.tag-preview { display: inline-block; padding: .15rem .6rem; border-radius: 999px; font-size: .8rem; font-weight: 500; }
.slug-cell { font-family: monospace; color: var(--color-text-muted); font-size: .8rem; }
.link-sm { font-size: .8rem; color: var(--color-danger); background: none; border: none; cursor: pointer; padding: 0; }
</style>
