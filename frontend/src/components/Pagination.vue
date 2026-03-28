<template>
  <div v-if="pages > 1" class="pagination">
    <button class="page-btn" :disabled="current <= 1" @click="emit('change', current - 1)">‹</button>
    <template v-for="p in visiblePages" :key="p">
      <span v-if="p === '...'" class="ellipsis">…</span>
      <button
        v-else
        class="page-btn"
        :class="{ active: p === current }"
        @click="emit('change', p)"
      >{{ p }}</button>
    </template>
    <button class="page-btn" :disabled="current >= pages" @click="emit('change', current + 1)">›</button>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  current: { type: Number, required: true },
  pages: { type: Number, required: true },
})
const emit = defineEmits(['change'])

const visiblePages = computed(() => {
  const { current, pages } = props
  if (pages <= 7) return Array.from({ length: pages }, (_, i) => i + 1)
  const result = []
  if (current > 3) { result.push(1); if (current > 4) result.push('...') }
  for (let p = Math.max(1, current - 2); p <= Math.min(pages, current + 2); p++) result.push(p)
  if (current < pages - 2) { if (current < pages - 3) result.push('...'); result.push(pages) }
  return result
})
</script>

<style scoped>
.pagination { display: flex; align-items: center; gap: .35rem; justify-content: center; margin-top: 2rem; }
.page-btn {
  min-width: 2rem;
  height: 2rem;
  padding: 0 .5rem;
  border: 1px solid var(--color-border);
  border-radius: var(--radius);
  background: #fff;
  font-size: .875rem;
  color: var(--color-text);
  transition: all .15s;
}
.page-btn:hover:not(:disabled) { border-color: var(--color-primary); color: var(--color-primary); }
.page-btn.active { background: var(--color-primary); color: #fff; border-color: var(--color-primary); }
.page-btn:disabled { opacity: .4; cursor: default; }
.ellipsis { padding: 0 .25rem; color: var(--color-text-muted); }
</style>
