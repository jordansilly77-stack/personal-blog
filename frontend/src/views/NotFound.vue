<template>
  <div class="container">
    <EmptyState icon="🔍" title="404 - 页面不存在" desc="你访问的页面不存在或已被移除">
      <RouterLink to="/" class="btn btn-primary" style="margin-top:1.25rem">回到首页</RouterLink>
    </EmptyState>
  </div>
</template>

<script setup>
import { RouterLink } from 'vue-router'
import EmptyState from '../components/EmptyState.vue'
</script>
