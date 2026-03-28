<template>
  <div class="auth-wrap">
    <!-- 左侧品牌面板 -->
    <div class="auth-brand">
      <div class="brand-inner">
        <div class="brand-logo">
          <span class="bl-sub">我的</span>
          <span class="bl-main">博客空间</span>
        </div>
        <blockquote class="brand-quote">
          "写作是思考的方式，写得清晰即是思考清晰。"
          <cite>— 大卫·麦卡洛</cite>
        </blockquote>
        <div class="brand-dots">
          <span class="dot active" />
          <span class="dot" />
          <span class="dot" />
        </div>
      </div>
    </div>

    <!-- 右侧表单 -->
    <div class="auth-form-side">
      <div class="auth-card">
        <h1 class="auth-title">欢迎回来</h1>
        <p class="auth-sub">登录你的博客账号</p>

        <div v-if="errorMsg" class="alert alert-error">{{ errorMsg }}</div>

        <form @submit.prevent="handleSubmit">
          <div class="form-group">
            <label class="form-label" for="email">邮箱</label>
            <input id="email" v-model="form.email" class="form-input" type="email" placeholder="you@example.com" required />
          </div>
          <div class="form-group">
            <label class="form-label" for="password">密码</label>
            <input id="password" v-model="form.password" class="form-input" type="password" placeholder="••••••••" required />
          </div>
          <button class="btn btn-primary submit-btn" :disabled="loading" type="submit">
            {{ loading ? '登录中…' : '登录' }}
          </button>
        </form>

        <p class="switch-link">还没有账号？<RouterLink to="/register">立即注册</RouterLink></p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { RouterLink, useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '../stores/auth.js'

const auth = useAuthStore()
const router = useRouter()
const route = useRoute()

const form = ref({ email: '', password: '' })
const loading = ref(false)
const errorMsg = ref('')

async function handleSubmit() {
  errorMsg.value = ''
  loading.value = true
  try {
    await auth.login(form.value.email, form.value.password)
    const redirect = route.query.redirect || '/'
    router.push(redirect)
  } catch (e) {
    errorMsg.value = e.response?.data?.message || '邮箱或密码错误'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.auth-wrap {
  display: flex; min-height: calc(100vh - 60px);
  margin: -1.5rem -1.25rem -3rem;
}

.auth-brand {
  flex: 0 0 42%;
  background: linear-gradient(145deg, #0D1B2A 0%, #1A2847 50%, #0F1724 100%);
  border-right: 1px solid var(--color-border);
  display: flex; align-items: center; justify-content: center;
  position: relative; overflow: hidden;
}
.auth-brand::before {
  content: '';
  position: absolute; inset: 0;
  background: radial-gradient(ellipse at 30% 50%, rgba(16,184,145,.08) 0%, transparent 60%),
              radial-gradient(ellipse at 70% 20%, rgba(99,102,241,.06) 0%, transparent 50%);
}
.brand-inner { position: relative; z-index: 1; padding: 3rem; max-width: 360px; }
.brand-logo { margin-bottom: 2.5rem; }
.bl-sub { display: block; font-size: .75rem; font-weight: 700; color: var(--color-text-muted); letter-spacing: .18em; }
.bl-main {
  display: block; font-family: var(--font-heading); font-size: 2.25rem;
  font-weight: 800; font-style: italic; color: var(--color-primary);
  line-height: 1.2; letter-spacing: .02em; margin-top: .15rem;
}
.brand-quote {
  font-style: italic; font-size: .95rem; color: var(--color-text-muted);
  line-height: 1.7; border-left: 2px solid var(--color-primary);
  padding-left: 1rem; margin-bottom: 2rem;
}
.brand-quote cite { display: block; margin-top: .5rem; font-size: .8rem; font-style: normal; opacity: .7; }
.brand-dots { display: flex; gap: .4rem; }
.dot { width: 6px; height: 6px; border-radius: 50%; background: var(--color-border); }
.dot.active { background: var(--color-primary); }

.auth-form-side {
  flex: 1; display: flex; align-items: center; justify-content: center;
  padding: 2rem; background: var(--color-bg);
}
.auth-card { width: 100%; max-width: 400px; }
.auth-title { font-family: var(--font-heading); font-size: 2rem; font-weight: 700; margin-bottom: .35rem; }
.auth-sub { color: var(--color-text-muted); font-size: .9rem; margin-bottom: 2rem; }
.submit-btn { width: 100%; justify-content: center; padding: .7rem; font-size: .95rem; margin-top: .25rem; }
.switch-link { text-align: center; font-size: .875rem; color: var(--color-text-muted); margin-top: 1.5rem; }
.switch-link a { color: var(--color-primary); }

@media (max-width: 700px) {
  .auth-wrap { flex-direction: column; }
  .auth-brand { flex: 0 0 200px; }
  .bl-main { font-size: 1.75rem; }
}
</style>
