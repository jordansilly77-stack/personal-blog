<template>
  <div class="auth-page">
    <div class="auth-card card">
      <h1 class="auth-title">创建账号</h1>
      <p class="auth-sub">开始你的博客之旅</p>

      <div v-if="errorMsg" class="alert alert-error">{{ errorMsg }}</div>

      <form @submit.prevent="handleSubmit">
        <div class="form-group">
          <label class="form-label" for="username">用户名</label>
          <input id="username" v-model="form.username" class="form-input" type="text" placeholder="至少 3 个字符" required minlength="3" />
        </div>
        <div class="form-group">
          <label class="form-label" for="email">邮箱</label>
          <input id="email" v-model="form.email" class="form-input" type="email" placeholder="you@example.com" required />
        </div>
        <div class="form-group">
          <label class="form-label" for="password">密码</label>
          <input id="password" v-model="form.password" class="form-input" type="password" placeholder="至少 8 个字符" required minlength="8" />
        </div>
        <button class="btn btn-primary submit-btn" :disabled="loading" type="submit">
          {{ loading ? '注册中…' : '注册' }}
        </button>
      </form>

      <p class="switch-link">已有账号？<RouterLink to="/login">立即登录</RouterLink></p>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { RouterLink, useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth.js'

const auth = useAuthStore()
const router = useRouter()

const form = ref({ username: '', email: '', password: '' })
const loading = ref(false)
const errorMsg = ref('')

async function handleSubmit() {
  errorMsg.value = ''
  loading.value = true
  try {
    await auth.register(form.value.username, form.value.email, form.value.password)
    router.push('/')
  } catch (e) {
    errorMsg.value = e.response?.data?.message || '注册失败，请检查输入'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.auth-page { display: flex; justify-content: center; padding: 3rem 1rem; }
.auth-card { width: 100%; max-width: 420px; padding: 2.5rem; }
.auth-title { font-size: 1.75rem; font-weight: 700; margin-bottom: .25rem; }
.auth-sub { color: var(--color-text-muted); font-size: .9rem; margin-bottom: 1.75rem; }
.submit-btn { width: 100%; justify-content: center; padding: .65rem; font-size: 1rem; margin-top: .5rem; }
.switch-link { text-align: center; font-size: .875rem; color: var(--color-text-muted); margin-top: 1.25rem; }
</style>
