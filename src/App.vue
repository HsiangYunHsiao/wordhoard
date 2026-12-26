<script setup lang="ts">
import { RouterView } from 'vue-router'
import AppTabs from '@/components/AppTabs.vue'
import SettingsMenu from '@/components/SettingsMenu.vue'
import { useThemeStore } from '@/stores/theme'

// 一開始就套用儲存的主題
useThemeStore()
</script>

<template>
  <header>
    <AppTabs />
    <SettingsMenu />
  </header>

  <main>
    <RouterView />
  </main>
</template>

<style scoped>
header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: max(0.5rem, env(safe-area-inset-top)) max(1rem, env(safe-area-inset-right)) 0.5rem
    max(1rem, env(safe-area-inset-left));
  border-bottom: 1px solid var(--color-border);
}

main {
  display: flex;
  flex-direction: column;
  flex: 1;
  min-height: 0;
  width: 100%;
  max-width: 2000px;
  margin: 0 auto;
  padding: 1rem max(1rem, env(safe-area-inset-right)) 0 max(1rem, env(safe-area-inset-left));
}
</style>
