import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth.js'

const routes = [
  // ── 公开页面 ──
  { path: '/',            name: 'Home',       component: () => import('../views/Home.vue') },
  { path: '/posts/:slug', name: 'PostDetail', component: () => import('../views/PostDetail.vue') },
  { path: '/tags',        name: 'TagList',    component: () => import('../views/TagList.vue') },
  { path: '/tags/:slug',  name: 'TagPosts',   component: () => import('../views/TagPosts.vue') },
  { path: '/search',      name: 'Search',     component: () => import('../views/Search.vue') },
  { path: '/about',       name: 'About',      component: () => import('../views/About.vue') },

  // ── 认证页（已登录则跳首页） ──
  { path: '/login',    name: 'Login',    component: () => import('../views/Login.vue'),    meta: { guestOnly: true } },
  { path: '/register', name: 'Register', component: () => import('../views/Register.vue'), meta: { guestOnly: true } },

  // ── 需登录 ──
  { path: '/profile', name: 'Profile', component: () => import('../views/Profile.vue'), meta: { requiresAuth: true } },

  // ── 管理后台（需 admin） ──
  { path: '/admin',                    name: 'AdminDashboard',  component: () => import('../views/admin/Dashboard.vue'),   meta: { requiresAdmin: true } },
  { path: '/admin/posts',              name: 'AdminPostList',   component: () => import('../views/admin/PostList.vue'),    meta: { requiresAdmin: true } },
  { path: '/admin/posts/new',          name: 'AdminPostNew',    component: () => import('../views/admin/PostEditor.vue'),  meta: { requiresAdmin: true } },
  { path: '/admin/posts/:id/edit',     name: 'AdminPostEdit',   component: () => import('../views/admin/PostEditor.vue'),  meta: { requiresAdmin: true } },
  { path: '/admin/comments',           name: 'AdminComments',   component: () => import('../views/admin/CommentList.vue'), meta: { requiresAdmin: true } },
  { path: '/admin/tags',               name: 'AdminTags',       component: () => import('../views/admin/TagManager.vue'),  meta: { requiresAdmin: true } },

  // ── 404 ──
  { path: '/:pathMatch(.*)*', name: 'NotFound', component: () => import('../views/NotFound.vue') },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior(to, from, savedPosition) {
    if (savedPosition) return savedPosition
    return { top: 0, behavior: 'smooth' }
  },
})

router.beforeEach((to) => {
  const auth = useAuthStore()

  if (to.meta.guestOnly && auth.isLoggedIn) return { name: 'Home' }
  if (to.meta.requiresAuth && !auth.isLoggedIn) return { name: 'Login', query: { redirect: to.fullPath } }
  if (to.meta.requiresAdmin && !auth.isAdmin) return { name: 'Home' }
})

export default router
