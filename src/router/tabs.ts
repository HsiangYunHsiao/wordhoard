import type { RouteRecordRaw } from 'vue-router'

export interface Tab {
  label: string
  route: RouteRecordRaw & { name: string }
}

/** 新增頁籤（例如片語）時，只要在這裡加一筆 */
export const tabs: Tab[] = [
  {
    label: '單字',
    route: { path: '/', name: 'words', component: () => import('@/views/WordsView.vue') },
  },
  {
    label: '片語',
    route: {
      path: '/phrases',
      name: 'phrases',
      component: () => import('@/views/PhrasesView.vue'),
    },
  },
]
