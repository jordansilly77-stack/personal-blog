<template>
  <header class="navbar">
    <div class="container nav-inner">
      <!-- Logo -->
      <RouterLink to="/" class="logo">✍️ 我的博客</RouterLink>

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
            <span class="name">{{ auth.user?.username }}</span>
            <span class="caret">▾</span>
          </div>
          <div v-if="menuOpen" class="dropdown" @click="menuOpen = false">
            <RouterLink v-if="auth.isAdmin" to="/admin" class="dropdown-item">管理后台</RouterLink>
            <RouterLink to="/profile" class="dropdown-item">个人设置</RouterLink>
            <button class="dropdown-item danger" @click="handleLogout">退出登录</button>
          </div>
        </template>
        <template v-else>
          <RouterLink to="/login" class="btn btn-outline btn-sm">登录</RouterLink>
          <RouterLink to="/register" class="btn btn-primary btn-sm">注册</RouterLink>
        </template>
      </div>
    </div>
  </header>

  <!-- 遮罩关闭菜单 -->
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
  background: rgba(255,255,255,.92);
  backdrop-filter: blur(8px);
  border-bottom: 1px solid var(--color-border);
  height: 64px;
}
.nav-inner {
  display: flex; align-items: center; gap: 1.25rem;
  height: 100%;
}
.logo { font-size: 1.1rem; font-weight: 700; color: var(--color-text); text-decoration: none; white-space: nowrap; }
.nav-links { display: flex; gap: 1.25rem; }
.nav-links a { font-size: .9rem; color: var(--color-text-muted); text-decoration: none; }
.nav-links a:hover, .nav-links a.router-link-active { color: var(--color-primary); }
.search-form { flex: 1; max-width: 240px; }
.search-input {
  width: 100%; padding: .4rem .75rem;
  border: 1px solid var(--color-border); border-radius: 999px;
  font-size: .875rem; background: #f8fafc;
}
.search-input:focus { outline: none; border-color: var(--color-primary); background: #fff; }
.user-area { position: relative; display: flex; align-items: center; gap: .75rem; }
.user-menu {
  display: flex; align-items: center; gap: .4rem;
  cursor: pointer; padding: .3rem .6rem;
  border-radius: var(--radius); transition: background .15s;
}
.user-menu:hover { background: #f1f5f9; }
.avatar {
  width: 2rem; height: 2rem;
  border-radius: 50%;
  background: var(--color-primary);
  color: #fff;
  display: flex; align-items: center; justify-content: center;
  font-size: .875rem; font-weight: 700;
}
.name { font-size: .875rem; font-weight: 500; }
.caret { font-size: .7rem; color: var(--color-text-muted); }
.dropdown {
  position: absolute; top: calc(100% + .5rem); right: 0;
  min-width: 160px;
  background: #fff;
  border: 1px solid var(--color-border);
  border-radius: var(--radius);
  box-shadow: var(--shadow-md);
  overflow: hidden;
  z-index: 200;
}
.dropdown-item {
  display: block; width: 100%;
  padding: .6rem 1rem;
  font-size: .875rem; text-align: left;
  color: var(--color-text); text-decoration: none;
  background: none; border: none; cursor: pointer;
  transition: background .12s;
}
.dropdown-item:hover { background: #f8fafc; }
.dropdown-item.danger { color: var(--color-danger); }
.menu-mask { position: fixed; inset: 0; z-index: 99; }
</style>
