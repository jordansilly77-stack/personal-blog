<template>
  <div id="app-root">
    <Navbar />
    <main class="main-content">
      <RouterView />
    </main>
  </div>
</template>

<script setup>
import { RouterView } from 'vue-router'
import Navbar from './components/Navbar.vue'
</script>

<style>
.main-content {
  min-height: calc(100vh - 64px);
  padding-top: 1.5rem;
  padding-bottom: 3rem;
}
</style>
