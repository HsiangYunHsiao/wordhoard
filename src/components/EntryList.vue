<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { useMediaQuery } from '@/composables/useMediaQuery'
import { useVirtualList } from '@/composables/useVirtualList'
import type { WordEntry } from '@/types/word'
import { filterWords } from '@/utils/filterWords'

const props = defineProps<{
  entries: WordEntry[]
  /** 介面上的名稱，例如「單字」 */
  noun: string
}>()

const text = ref('')
const results = computed(() => filterWords(props.entries, { text: text.value }))

const narrow = useMediaQuery('(max-width: 640px)')
const rowHeight = computed(() => (narrow.value ? 64 : 44))
const { container, visible, totalHeight, offset, onScroll, scrollToTop } = useVirtualList(
  results,
  rowHeight,
)

watch(text, scrollToTop)
</script>

<template>
  <section class="words">
    <input v-model="text" type="search" :placeholder="`搜尋${noun}`" :aria-label="`搜尋${noun}`" />
    <p class="count">{{ results.length.toLocaleString() }} 個{{ noun }}</p>

    <div ref="container" class="list" @scroll.passive="onScroll">
      <p v-if="!results.length" class="empty">找不到符合的{{ noun }}</p>
      <div v-else :style="{ height: `${totalHeight}px` }">
        <ul :style="{ transform: `translateY(${offset}px)` }">
          <li v-for="entry in visible" :key="entry.word" :style="{ height: `${rowHeight}px` }">
            <span class="word">
              {{ entry.word }}
              <span v-for="sound in entry.kk" :key="sound" class="kk">[{{ sound }}]</span>
            </span>
            <span class="tags">
              <!-- 之後做篩選時，讓標籤可點擊即可 -->
              <span v-for="tag in entry.tags" :key="tag" class="tag">{{ tag }}</span>
            </span>
          </li>
        </ul>
      </div>
    </div>
  </section>
</template>

<style scoped>
.words {
  display: flex;
  flex-direction: column;
  min-height: 0;
  flex: 1;
}

input {
  font: inherit;
  width: 100%;
  padding: 0.6rem 0.9rem;
  color: var(--color-text);
  background: var(--color-background);
  border: 1px solid var(--color-border);
  border-radius: 8px;
}

.count,
.empty {
  color: var(--color-muted);
  font-size: 0.85rem;
  padding: 0.5rem 0;
}

.list {
  flex: 1;
  overscroll-behavior: contain;
  min-height: 0;
  overflow-y: auto;
  padding-right: 1rem;
}

ul {
  list-style: none;
}

li {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  border-bottom: 1px solid var(--color-border);
  overflow: hidden;
}

/* 太長的片語或音標可左右滑動，列高維持固定 */
.word {
  min-width: 0;
  max-width: 100%;
  font-size: 1.05rem;
  white-space: nowrap;
  overflow-x: auto;
  scrollbar-width: none;
}

.kk {
  margin-left: 0.4rem;
}

.tags {
  display: flex;
  gap: 0.25rem;
}

.tag {
  padding: 0 0.4rem;
  font-size: 0.7rem;
  color: var(--color-muted);
  border: 1px solid var(--color-border);
  border-radius: 4px;
  white-space: nowrap;
}

/* 捲到底時，最後一筆不被 iPhone 底部橫條擋住 */
ul {
  padding-bottom: env(safe-area-inset-bottom);
}

@media (max-width: 640px) {
  li {
    flex-direction: column;
    align-items: flex-start;
    justify-content: center;
    gap: 0.25rem;
  }
}
</style>
