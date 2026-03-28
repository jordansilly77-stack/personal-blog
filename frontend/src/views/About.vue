<template>
  <div class="container about-page">
    <div class="about-card card">
      <div class="avatar-area">
        <div class="big-avatar">✍️</div>
        <h1 class="name">我的博客</h1>
        <p class="bio">记录技术思考与生活感悟，用文字留住每一个值得记录的瞬间。</p>
      </div>
      <div class="divider" />
      <div class="content markdown-body">
        <h2>关于这里</h2>
        <p>这是一个用 <strong>FastAPI + Vue 3</strong> 构建的个人博客系统，用于分享技术文章和思考。</p>
        <h2>技术栈</h2>
        <ul>
          <li>后端：Python 3.12 + FastAPI + SQLAlchemy + SQLite</li>
          <li>前端：Vue 3 + Vite + Pinia + Vue Router</li>
          <li>认证：JWT（python-jose + passlib）</li>
          <li>Markdown 渲染：marked + highlight.js</li>
        </ul>
        <h2>联系方式</h2>
        <p>欢迎通过评论区留言，或发送邮件联系我。</p>
      </div>
    </div>
  </div>
</template>

<style scoped>
.about-page { max-width: 700px; }
.about-card { padding: 2.5rem; }
.avatar-area { text-align: center; margin-bottom: 1.5rem; }
.big-avatar { font-size: 4rem; margin-bottom: .75rem; }
.name { font-size: 1.75rem; font-weight: 700; margin-bottom: .5rem; }
.bio { color: var(--color-text-muted); font-size: .95rem; }
.divider { border-top: 1px solid var(--color-border); margin: 1.5rem 0; }
</style>
