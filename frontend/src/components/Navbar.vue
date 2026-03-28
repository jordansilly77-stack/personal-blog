<template>
  <header class="navbar">
    <div class="container nav-inner">
      <!-- Brand -->
      <RouterLink to="/" class="brand">
        <span class="brand-label">我的</span>
        <span class="brand-main">博客</span>
        <span class="brand-label">空间</span>
      </RouterLink>

      <!-- 主导航 -->
      <nav class="nav-links">
        <RouterLink to="/">首页</RouterLink>
        <RouterLink to="/tags">标签</RouterLink>
        <RouterLink to="/about">关于</RouterLink>
      </nav>

      <!-- 搜索框 -->
      <form class="search-form" @submit.prevent="doSearch">
        <input v-model="q" class="search-input" placeholder="搜索文章…" />
      </form>

      <!-- 用户菜单 -->
      <div class="user-area">
        <template v-if="auth.isLoggedIn">
          <div class="user-menu" @click.stop="menuOpen = !menuOpen">
            <span class="avatar">{{ auth.user?.username?.[0]?.toUpperCase() }}</span>
            <span class="caret">▾</span>
          </div>
          <div v-if="menuOpen" class="dropdown" @click="menuOpen = false">
            <RouterLink v-if="auth.isAdmin" to="/admin" class="dropdown-item">
              <span class="di-icon">⚡</span> 管理后台
            </RouterLink>
            <RouterLink to="/admin/posts/new" class="dropdown-item">
              <span class="di-icon">✍️</span> 写文章
            </RouterLink>
            <RouterLink to="/profile" class="dropdown-item">
              <span class="di-icon">👤</span> 个人设置
            </RouterLink>
            <div class="dropdown-divider" />
            <button class="dropdown-item danger" @click="handleLogout">
              <span class="di-icon">⏻</span> 退出登录
            </button>
          </div>
        </template>
        <template v-else>
          <RouterLink to="/login" class="btn btn-outline btn-sm">登录</RouterLink>
          <RouterLink to="/register" class="btn btn-primary btn-sm">注册</RouterLink>
        </template>
      </div>
    </div>
  </header>

  <div v-if="menuOpen" class="menu-mask" @click="menuOpen = false" />
</template>

<script setup>
import { ref } from 'vue'
import { RouterLink, useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth.js'

const auth = useAuthStore()
const router = useRouter()
const q = ref('')
const menuOpen = ref(false)

function doSearch() {
  if (q.value.trim()) {
    router.push({ name: 'Search', query: { q: q.value.trim() } })
    q.value = ''
  }
}

function handleLogout() {
  auth.logout()
  router.push('/')
}
</script>

<style scoped>
.navbar {
  position: sticky; top: 0; z-index: 100;
  background: rgba(15,23,36,.96);
  backdrop-filter: blur(12px);
  border-bottom: 1px solid var(--color-border);
  height: 60px;
}
.nav-inner { display: flex; align-items: center; gap: 1.5rem; height: 100%; }

.brand { display: flex; align-items: baseline; gap: .35rem; text-decoration: none; white-space: nowrap; }
.brand-label { font-size: .6rem; font-weight: 700; color: var(--color-text-muted); letter-spacing: .18em; text-transform: uppercase; }
.brand-main { font-family: var(--font-heading); font-size: 1.15rem; font-weight: 800; color: var(--color-primary); letter-spacing: .06em; font-style: italic; }

.nav-links { display: flex; gap: 1.5rem; }
.nav-links a { font-size: .75rem; font-weight: 600; letter-spacing: .1em; text-transform: uppercase; color: var(--color-text-muted); transition: color .2s; }
.nav-links a:hover, .nav-links a.router-link-active { color: var(--color-text); }
.nav-links a.router-link-exact-active { color: var(--color-primary); }

.search-form { flex: 1; max-width: 200px; }
.search-input {
  width: 100%; padding: .38rem .75rem;
  background: var(--color-surface);
  border: 1px solid var(--color-border); border-radius: 4px;
  font-size: .8rem; color: var(--color-text);
  transition: border-color .2s;
}
.search-input:focus { outline: none; border-color: var(--color-primary); }
.search-input::placeholder { color: var(--color-text-muted); }

.user-area { position: relative; display: flex; align-items: center; gap: .75rem; }
.user-menu { display: flex; align-items: center; gap: .3rem; cursor: pointer; padding: .3rem .5rem; border-radius: var(--radius); transition: background .15s; }
.user-menu:hover { background: var(--color-surface); }
.avatar {
  width: 2rem; height: 2rem; border-radius: 50%;
  background: var(--color-primary); color: #0F1724;
  display: flex; align-items: center; justify-content: center;
  font-size: .8rem; font-weight: 700;
}
.caret { font-size: .65rem; color: var(--color-text-muted); }

.dropdown {
  position: absolute; top: calc(100% + .5rem); right: 0;
  min-width: 190px;
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius); box-shadow: var(--shadow-md);
  overflow: hidden; z-index: 200;
}
.dropdown-item {
  display: flex; align-items: center; gap: .6rem; width: 100%;
  padding: .65rem 1rem; font-size: .85rem;
  color: var(--color-text); text-decoration: none;
  background: none; border: none; cursor: pointer; transition: background .12s;
}
.dropdown-item:hover { background: var(--color-surface-2); color: var(--color-text); }
.dropdown-item.danger { color: var(--color-danger); }
.di-icon { width: 1.1rem; font-size: .85rem; }
.dropdown-divider { border: none; border-top: 1px solid var(--color-border); margin: .25rem 0; }

.menu-mask { position: fixed; inset: 0; z-index: 99; }
</style>
