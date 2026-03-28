<template>
  <RouterLink
    v-if="linkable"
    :to="{ name: 'TagPosts', params: { slug: tag.slug } }"
    class="tag-badge"
    :style="badgeStyle"
  >{{ tag.name }}</RouterLink>
  <span v-else class="tag-badge" :style="badgeStyle">{{ tag.name }}</span>
</template>

<script setup>
import { computed } from 'vue'
import { RouterLink } from 'vue-router'

const props = defineProps({
  tag: { type: Object, required: true },
  linkable: { type: Boolean, default: true },
})

function hexToRgb(hex) {
  const m = /^#([0-9a-f]{6})$/i.exec(hex)
  if (!m) return null
  return {
    r: parseInt(m[1].slice(0, 2), 16),
    g: parseInt(m[1].slice(2, 4), 16),
    b: parseInt(m[1].slice(4, 6), 16),
  }
}

const badgeStyle = computed(() => {
  const rgb = hexToRgb(props.tag.color || '#6366f1')
  if (!rgb) return {}
  return {
    backgroundColor: `rgba(${rgb.r},${rgb.g},${rgb.b},.12)`,
    color: props.tag.color,
  }
})
</script>

<style scoped>
.tag-badge {
  display: inline-block;
  padding: .15rem .6rem;
  border-radius: 999px;
  font-size: .78rem;
  font-weight: 500;
  text-decoration: none;
  white-space: nowrap;
  transition: opacity .15s;
}
.tag-badge:hover { opacity: .8; text-decoration: none; }
</style>
