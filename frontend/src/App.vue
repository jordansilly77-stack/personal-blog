<template>
  <div id="app-root">
    <Navbar />
    <main class="main-content">
      <RouterView />
    </main>
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import { RouterView } from 'vue-router'
import Navbar from './components/Navbar.vue'
import { useAuthStore } from './stores/auth.js'

const auth = useAuthStore()
onMounted(() => {
  // 页面加载时刷新用户信息（含 email），确保 Profile 页展示完整
  if (auth.isLoggedIn) auth.fetchMe()
})
</script>

<style>
.main-content {
  min-height: calc(100vh - 64px);
  padding-top: 1.5rem;
  padding-bottom: 3rem;
}
</style>
