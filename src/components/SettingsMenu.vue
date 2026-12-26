<script setup lang="ts">
import { ref } from 'vue'
import { useThemeStore } from '@/stores/theme'

const themeStore = useThemeStore()
const open = ref(false)

function onFocusOut(event: FocusEvent) {
  const menu = event.currentTarget as HTMLElement
  if (!menu.contains(event.relatedTarget as Node | null)) open.value = false
}
</script>

<template>
  <div
    class="settings"
    @mouseenter="open = true"
    @mouseleave="open = false"
    @focusout="onFocusOut"
    @keydown.esc="open = false"
  >
    <!-- click 是給觸控裝置與鍵盤用 -->
    <button
      type="button"
      class="hamburger"
      aria-label="設定"
      :aria-expanded="open"
      @click="open = true"
    >
      <span /><span /><span />
    </button>

    <div v-if="open" class="dropdown">
      <div class="menu">
        <button type="button" @click="themeStore.toggle()">
          {{ themeStore.theme === 'dark' ? '切換為白底黑字' : '切換為黑底白字' }}
        </button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.settings {
  position: relative;
}

button {
  font: inherit;
  color: var(--color-text);
  background: transparent;
  border: 0;
  cursor: pointer;
}

.hamburger {
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: 5px;
  width: 40px;
  height: 40px;
  padding: 0 9px;
}

.hamburger span {
  height: 2px;
  background: currentColor;
}

/* padding 讓滑鼠從按鈕移到選單時不會中斷 hover */
.dropdown {
  position: absolute;
  top: 100%;
  right: 0;
  padding-top: 4px;
  z-index: 10;
}

.menu {
  min-width: 11rem;
  padding: 0.25rem;
  background: var(--color-background);
  border: 1px solid var(--color-border);
  border-radius: 8px;
}

.menu button {
  width: 100%;
  padding: 0.5rem 0.75rem;
  text-align: left;
  white-space: nowrap;
  border-radius: 4px;
}

.menu button:hover {
  background: var(--color-hover);
}
</style>
