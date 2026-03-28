<template>
  <div class="empty-state">
    <div class="icon">{{ icon }}</div>
    <h3>{{ title }}</h3>
    <p v-if="desc" class="desc">{{ desc }}</p>
    <slot />
  </div>
</template>

<script setup>
defineProps({
  icon: { type: String, default: '📭' },
  title: { type: String, default: '暂无内容' },
  desc: { type: String, default: '' },
})
</script>

<style scoped>
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 4rem 1rem;
  color: var(--color-text-muted);
  text-align: center;
}
.icon { font-size: 3rem; margin-bottom: 1rem; }
h3 { font-size: 1.1rem; font-weight: 600; color: var(--color-text); margin-bottom: .5rem; }
.desc { font-size: .9rem; max-width: 320px; }
</style>
