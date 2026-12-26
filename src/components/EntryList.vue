<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { useMediaQuery } from '@/composables/useMediaQuery'
import { useVirtualList } from '@/composables/useVirtualList'
import { useCheckedStore } from '@/stores/checked'
import type { WordEntry, WordTag } from '@/types/word'
import { filterWords } from '@/utils/filterWords'

const props = defineProps<{
  entries: WordEntry[]
  /** 介面上的名稱，例如「單字」 */
  noun: string
  /** 可以篩選的標籤 */
  tagOptions: WordTag[]
}>()

const text = ref('')
const checkedStore = useCheckedStore()
const checkedOnly = ref(false)
const selectedTags = ref<WordTag[]>([])
const letter = ref('')
const LETTERS = [...'abcdefghijklmnopqrstuvwxyz']

const results = computed(() =>
  filterWords(props.entries, {
    text: text.value,
    tags: selectedTags.value,
    letter: letter.value,
    only: checkedOnly.value ? checkedStore.of(props.noun) : undefined,
  }),
)
const filtering = computed(
  () => checkedOnly.value || selectedTags.value.length > 0 || letter.value !== '',
)

function clearFilters() {
  checkedOnly.value = false
  selectedTags.value = []
  letter.value = ''
}

const narrow = useMediaQuery('(max-width: 640px)')
const rowHeight = computed(() => (narrow.value ? 64 : 44))
const { container, visible, totalHeight, offset, onScroll, scrollToTop } = useVirtualList(
  results,
  rowHeight,
)

// 勾選本身不應讓清單跳回頂端，所以只看篩選條件
watch([text, checkedOnly, selectedTags, letter], scrollToTop)
</script>

<template>
  <section class="words">
    <input v-model="text" type="search" :placeholder="`搜尋${noun}`" :aria-label="`搜尋${noun}`" />

    <div class="filters">
      <label class="chip">
        <input v-model="checkedOnly" type="checkbox" />
        已勾選
      </label>
      <label v-for="tag in tagOptions" :key="tag" class="chip">
        <input v-model="selectedTags" type="checkbox" :value="tag" />
        {{ tag }}
      </label>
      <select v-model="letter" aria-label="開頭字母">
        <option value="">全部字母</option>
        <option v-for="item in LETTERS" :key="item" :value="item">
          {{ item.toUpperCase() }} 開頭
        </option>
      </select>
      <button v-if="filtering" type="button" class="clear" @click="clearFilters">清除篩選</button>
    </div>

    <p class="count">{{ results.length.toLocaleString() }} 個{{ noun }}</p>

    <div ref="container" class="list" @scroll.passive="onScroll">
      <p v-if="!results.length" class="empty">找不到符合的{{ noun }}</p>
      <div v-else :style="{ height: `${totalHeight}px` }">
        <ul :style="{ transform: `translateY(${offset}px)` }">
          <li v-for="entry in visible" :key="entry.word" :style="{ height: `${rowHeight}px` }">
            <label class="word">
              <input
                type="checkbox"
                :checked="checkedStore.of(noun).has(entry.word)"
                @change="checkedStore.toggle(noun, entry.word)"
              />
              {{ entry.word }}
              <span v-for="sound in entry.kk" :key="sound" class="kk">[{{ sound }}]</span>
            </label>
            <span class="tags">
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

input[type='search'] {
  font: inherit;
  width: 100%;
  padding: 0.6rem 0.9rem;
  color: var(--color-text);
  background: var(--color-background);
  border: 1px solid var(--color-border);
  border-radius: 8px;
}

.filters {
  display: flex;
  flex-wrap: wrap;
  gap: 0.4rem;
  padding-top: 0.6rem;
  font-size: 0.85rem;
}

/* 標籤按鈕：checkbox 視覺上隱藏，保留鍵盤操作 */
.chip {
  position: relative;
  padding: 0.3rem 0.7rem;
  border: 1px solid var(--color-border);
  border-radius: 999px;
  cursor: pointer;
  user-select: none;
}

.chip input {
  position: absolute;
  opacity: 0;
  pointer-events: none;
}

.chip:has(input:checked) {
  color: var(--color-background);
  background: var(--color-text);
  border-color: var(--color-text);
}

.chip:has(input:focus-visible) {
  outline: 2px solid var(--color-text);
  outline-offset: 2px;
}

select,
.clear {
  font: inherit;
  padding: 0.3rem 0.7rem;
  color: var(--color-text);
  background: var(--color-background);
  border: 1px solid var(--color-border);
  border-radius: 999px;
  cursor: pointer;
}

.clear {
  border-color: transparent;
  text-decoration: underline;
}

.word input {
  width: 1.1rem;
  height: 1.1rem;
  margin-right: 0.6rem;
  vertical-align: -0.15rem;
  accent-color: var(--color-text);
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
  select {
    font-size: 16px;
  }

  li {
    flex-direction: column;
    align-items: flex-start;
    justify-content: center;
    gap: 0.25rem;
  }
}
</style>
