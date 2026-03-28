<template>
  <div class="container profile-page">
    <h1>个人设置</h1>

    <div class="tabs">
      <button :class="['tab', { active: tab === 'info' }]" @click="tab = 'info'">基本信息</button>
      <button :class="['tab', { active: tab === 'password' }]" @click="tab = 'password'">修改密码</button>
    </div>

    <!-- 基本信息（只读展示，后端 /users/me PUT 未实现时占位） -->
    <div v-if="tab === 'info'" class="card panel">
      <div class="form-group">
        <label class="form-label">用户名</label>
        <input class="form-input" :value="auth.user?.username" disabled />
      </div>
      <div class="form-group">
        <label class="form-label">邮箱</label>
        <input class="form-input" :value="auth.user?.email" disabled />
      </div>
      <div class="form-group">
        <label class="form-label">角色</label>
        <input class="form-input" :value="auth.isAdmin ? '管理员' : '普通用户'" disabled />
      </div>
      <p class="hint">如需修改基本信息，请联系管理员。</p>
    </div>

    <!-- 修改密码（前端预留，实际调用 API 需后端支持） -->
    <div v-else class="card panel">
      <div v-if="successMsg" class="alert alert-success">{{ successMsg }}</div>
      <div v-if="errorMsg" class="alert alert-error">{{ errorMsg }}</div>
      <div class="form-group">
        <label class="form-label">当前密码</label>
        <input v-model="pwForm.current" class="form-input" type="password" />
      </div>
      <div class="form-group">
        <label class="form-label">新密码</label>
        <input v-model="pwForm.newPw" class="form-input" type="password" />
      </div>
      <div class="form-group">
        <label class="form-label">确认新密码</label>
        <input v-model="pwForm.confirm" class="form-input" type="password" />
      </div>
      <button class="btn btn-primary" :disabled="saving" @click="changePassword">
        {{ saving ? '保存中…' : '保存密码' }}
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useAuthStore } from '../stores/auth.js'

const auth = useAuthStore()
const tab = ref('info')
const pwForm = ref({ current: '', newPw: '', confirm: '' })
const saving = ref(false)
const successMsg = ref('')
const errorMsg = ref('')

async function changePassword() {
  errorMsg.value = ''
  successMsg.value = ''
  if (pwForm.value.newPw !== pwForm.value.confirm) {
    errorMsg.value = '两次输入的密码不一致'
    return
  }
  if (pwForm.value.newPw.length < 8) {
    errorMsg.value = '新密码至少 8 个字符'
    return
  }
  // TODO：后端 PUT /api/auth/me/password 实现后接入
  successMsg.value = '密码修改成功（功能开发中）'
  pwForm.value = { current: '', newPw: '', confirm: '' }
}
</script>

<style scoped>
.profile-page { max-width: 560px; }
h1 { font-size: 1.5rem; font-weight: 700; margin-bottom: 1rem; }
.tabs { display: flex; border-bottom: 1px solid var(--color-border); margin-bottom: 1.5rem; }
.tab { padding: .6rem 1.25rem; border: none; background: none; cursor: pointer; font-size: .9rem; color: var(--color-text-muted); border-bottom: 2px solid transparent; margin-bottom: -1px; }
.tab.active { color: var(--color-primary); border-bottom-color: var(--color-primary); font-weight: 500; }
.panel { padding: 1.5rem; }
.hint { font-size: .8rem; color: var(--color-text-muted); margin-top: .5rem; }
</style>
