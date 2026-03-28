<template>
  <div class="md-editor">
    <div class="toolbar">
      <button type="button" @click="insert('**', '**', '粗体')">B</button>
      <button type="button" @click="insert('*', '*', '斜体')"><em>I</em></button>
      <button type="button" @click="insert('# ', '', '标题')">H1</button>
      <button type="button" @click="insert('## ', '', '标题')">H2</button>
      <button type="button" @click="insert('`', '`', '代码')">Code</button>
      <button type="button" @click="insert('```\n', '\n```', '代码块')">Block</button>
      <button type="button" @click="insert('> ', '', '引用')">❝</button>
      <button type="button" @click="insert('- ', '', '列表项')">•</button>
      <button type="button" @click="insert('[链接文字](', ')', 'https://...')">🔗</button>
    </div>
    <div class="panels">
      <textarea
        ref="textarea"
        class="editor-pane"
        :value="modelValue"
        placeholder="用 Markdown 写作…"
        @input="emit('update:modelValue', $event.target.value)"
      />
      <div class="preview-pane markdown-body" v-html="rendered" />
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { marked } from 'marked'
import hljs from 'highlight.js'
import 'highlight.js/styles/github-dark.css'

// 配置 marked 使用 highlight.js 高亮
marked.setOptions({
  highlight(code, lang) {
    if (lang && hljs.getLanguage(lang)) {
      return hljs.highlight(code, { language: lang }).value
    }
    return hljs.highlightAuto(code).value
  },
  breaks: true,
  gfm: true,
})

const props = defineProps({ modelValue: { type: String, default: '' } })
const emit = defineEmits(['update:modelValue'])
const textarea = ref(null)

const rendered = computed(() => marked(props.modelValue || ''))

function insert(before, after, placeholder) {
  const el = textarea.value
  if (!el) return
  const start = el.selectionStart
  const end = el.selectionEnd
  const selected = el.value.slice(start, end) || placeholder
  const newVal = el.value.slice(0, start) + before + selected + after + el.value.slice(end)
  emit('update:modelValue', newVal)
  // 恢复光标位置
  setTimeout(() => {
    el.focus()
    el.setSelectionRange(start + before.length, start + before.length + selected.length)
  }, 0)
}
</script>

<style scoped>
.md-editor { display: flex; flex-direction: column; height: 100%; border: 1px solid var(--color-border); border-radius: var(--radius); overflow: hidden; }
.toolbar {
  display: flex; flex-wrap: wrap; gap: .25rem;
  padding: .5rem .75rem;
  border-bottom: 1px solid var(--color-border);
  background: #f8fafc;
}
.toolbar button {
  padding: .2rem .5rem;
  border: 1px solid var(--color-border);
  border-radius: 4px;
  background: #fff;
  font-size: .8rem; font-weight: 600;
  cursor: pointer;
}
.toolbar button:hover { background: #e0e7ff; border-color: var(--color-primary); }
.panels { display: flex; flex: 1; min-height: 400px; }
.editor-pane, .preview-pane {
  flex: 1; padding: 1rem; overflow-y: auto;
  font-size: .9375rem;
}
.editor-pane {
  border: none; outline: none; resize: none;
  border-right: 1px solid var(--color-border);
  font-family: 'SFMono-Regular', Consolas, monospace;
  line-height: 1.7;
  background: #fff;
}
</style>
