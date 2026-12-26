import { ref, watchEffect } from 'vue'
import { defineStore } from 'pinia'

export type Theme = 'dark' | 'light'

const STORAGE_KEY = 'wordhoard-theme'

export const useThemeStore = defineStore('theme', () => {
  // 預設黑底白字
  const theme = ref<Theme>(localStorage.getItem(STORAGE_KEY) === 'light' ? 'light' : 'dark')

  watchEffect(() => {
    document.documentElement.dataset.theme = theme.value
    localStorage.setItem(STORAGE_KEY, theme.value)
    document
      .querySelector('meta[name="theme-color"]')
      ?.setAttribute('content', theme.value === 'dark' ? '#000000' : '#ffffff')
  })

  function toggle() {
    theme.value = theme.value === 'dark' ? 'light' : 'dark'
  }

  return { theme, toggle }
})
