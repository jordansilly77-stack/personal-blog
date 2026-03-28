<template>
  <Teleport to="body">
    <div v-if="modelValue" class="overlay" @click.self="emit('update:modelValue', false)">
      <div class="dialog card">
        <h4 class="title">{{ title }}</h4>
        <p class="body">{{ message }}</p>
        <div class="actions">
          <button class="btn btn-outline btn-sm" @click="emit('update:modelValue', false)">取消</button>
          <button class="btn btn-danger btn-sm" :disabled="loading" @click="emit('confirm')">
            {{ loading ? '处理中…' : confirmText }}
          </button>
        </div>
      </div>
    </div>
  </Teleport>
</template>

<script setup>
defineProps({
  modelValue: Boolean,
  title: { type: String, default: '确认操作' },
  message: { type: String, default: '此操作不可撤销，确定继续？' },
  confirmText: { type: String, default: '确认删除' },
  loading: Boolean,
})
const emit = defineEmits(['update:modelValue', 'confirm'])
</script>

<style scoped>
.overlay {
  position: fixed; inset: 0;
  background: rgba(0,0,0,.45);
  display: flex; align-items: center; justify-content: center;
  z-index: 9999;
}
.dialog {
  width: 100%; max-width: 400px;
  padding: 1.5rem;
  margin: 1rem;
}
.title { font-size: 1.1rem; font-weight: 600; margin-bottom: .5rem; }
.body { font-size: .9rem; color: var(--color-text-muted); margin-bottom: 1.25rem; }
.actions { display: flex; justify-content: flex-end; gap: .75rem; }
</style>
