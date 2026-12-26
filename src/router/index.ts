import { createRouter, createWebHistory } from 'vue-router'
import { tabs } from './tabs'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [...tabs.map((tab) => tab.route), { path: '/:pathMatch(.*)*', redirect: '/' }],
})

export default router
