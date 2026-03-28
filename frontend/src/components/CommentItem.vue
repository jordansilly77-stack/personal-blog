<template>
  <div class="comment-item" :class="{ reply: isReply }">
    <div class="header">
      <span class="username">{{ comment.author?.username }}</span>
      <span v-if="comment.author?.is_admin" class="admin-badge">博主</span>
      <span class="date">{{ formatDate(comment.created_at) }}</span>
    </div>
    <p class="content">{{ comment.content }}</p>
    <div class="actions">
      <button v-if="!isReply && canReply" class="reply-btn" @click="emit('reply', comment)">回复</button>
      <button v-if="canDeleteComment" class="delete-btn" @click="emit('delete', comment.id)">删除</button>
    </div>
    <!-- 子回复列表（递归，不再传 canReply，二级不可再回复） -->
    <div v-if="comment.replies?.length" class="replies">
      <CommentItem
        v-for="r in comment.replies"
        :key="r.id"
        :comment="r"
        :is-reply="true"
        :current-user="currentUser"
        @delete="emit('delete', $event)"
      />
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  comment: { type: Object, required: true },
  isReply: { type: Boolean, default: false },
  currentUser: { type: Object, default: null },
  canReply: { type: Boolean, default: true },
})
const emit = defineEmits(['reply', 'delete'])

// 当前用户是评论作者或管理员时可删除
const canDeleteComment = computed(() =>
  props.currentUser &&
  (props.currentUser.id === props.comment.author?.id || props.currentUser.is_admin)
)

function formatDate(iso) {
  if (!iso) return ''
  return new Date(iso).toLocaleDateString('zh-CN', { year: 'numeric', month: '2-digit', day: '2-digit' })
}
</script>

<!-- 递归组件需显式声明 name -->
<script>
export default { name: 'CommentItem' }
</script>

<style scoped>
.comment-item { padding: 1rem 0; border-bottom: 1px solid var(--color-border); }
.comment-item.reply { border-bottom: none; margin-top: .5rem; border-left: 2px solid var(--color-border); padding-left: 1rem; }
.header { display: flex; align-items: center; gap: .5rem; margin-bottom: .35rem; }
.username { font-weight: 600; font-size: .875rem; }
.admin-badge { background: var(--color-primary); color: #fff; font-size: .7rem; padding: .1rem .4rem; border-radius: 999px; }
.date { font-size: .78rem; color: var(--color-text-muted); margin-left: auto; }
.content { font-size: .9375rem; line-height: 1.6; white-space: pre-wrap; }
.actions { display: flex; gap: .75rem; margin-top: .35rem; }
.reply-btn,.delete-btn { background: none; border: none; font-size: .8rem; cursor: pointer; padding: 0; }
.reply-btn { color: var(--color-primary); }
.delete-btn { color: var(--color-danger); }
.replies { margin-top: .5rem; }
</style>
