<script setup lang="ts">
import { computed, reactive, ref, watch } from 'vue'
import { useMediaQuery } from '@/composables/useMediaQuery'
import { useVirtualList } from '@/composables/useVirtualList'
import { useCheckedStore } from '@/stores/checked'
import { SUB_TAGS, type WordEntry, type WordSubTag, type WordTag } from '@/types/word'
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
const selectedSubTags = ref<WordSubTag[]>([])
const letter = ref('')
const LETTERS = [...'abcdefghijklmnopqrstuvwxyz']

// 只有選了母分類，才提供它的子分類
const subTagOptions = computed(() => selectedTags.value.flatMap((tag) => SUB_TAGS[tag] ?? []))

// 取消母分類時一併取消子分類，避免下次勾選時沿用看不見的條件
watch(subTagOptions, (options) => {
  if (selectedSubTags.value.some((sub) => !options.includes(sub))) {
    selectedSubTags.value = selectedSubTags.value.filter((sub) => options.includes(sub))
  }
})

/** 已選母分類底下、這個項目所屬的子分類；顯示在所有母分類左側 */
function subTagsOf(entry: WordEntry): WordSubTag[] {
  return subTagOptions.value.filter((sub) => entry.subtags?.includes(sub))
}

const results = computed(() =>
  filterWords(props.entries, {
    text: text.value,
    tags: selectedTags.value,
    subtags: selectedSubTags.value,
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
  selectedSubTags.value = []
  letter.value = ''
}

const narrow = useMediaQuery('(max-width: 640px)')
const rowHeight = computed(() => (narrow.value ? 64 : 44))
// 收折區：每個音標一行
const SOUND_HEIGHT = 28
const DETAIL_PADDING = 8
const expanded = reactive(new Set<string>())

function toggleExpanded(entry: WordEntry) {
  if (!entry.kk) return
  if (!expanded.delete(entry.word)) expanded.add(entry.word)
}

const extraHeight = computed(() => {
  // 在這裡讀 size，展開狀態改變時才會重新計算
  const any = expanded.size > 0
  return (entry: WordEntry) =>
    any && entry.kk && expanded.has(entry.word)
      ? entry.kk.length * SOUND_HEIGHT + DETAIL_PADDING
      : 0
})

const { container, visible, totalHeight, offset, onScroll, scrollToTop } = useVirtualList(
  results,
  rowHeight,
  extraHeight,
)

// 勾選本身不應讓清單跳回頂端，所以只看篩選條件
watch([text, checkedOnly, selectedTags, selectedSubTags, letter], scrollToTop)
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

    <div v-if="subTagOptions.length" class="filters" role="group" aria-label="子分類">
      <label v-for="item in subTagOptions" :key="item" class="chip">
        <input v-model="selectedSubTags" type="checkbox" :value="item" />
        {{ item }}
      </label>
    </div>

    <p class="count">{{ results.length.toLocaleString() }} 個{{ noun }}</p>

    <div ref="container" class="list" @scroll.passive="onScroll">
      <p v-if="!results.length" class="empty">找不到符合的{{ noun }}</p>
      <div v-else :style="{ height: `${totalHeight}px` }">
        <ul :style="{ transform: `translateY(${offset}px)` }">
          <li v-for="entry in visible" :key="entry.word">
            <div class="row" :style="{ height: `${rowHeight}px` }">
              <span class="word">
                <input
                  type="checkbox"
                  :aria-label="`勾選 ${entry.word}`"
                  :checked="checkedStore.of(noun).has(entry.word)"
                  @change="checkedStore.toggle(noun, entry.word)"
                />
                <!-- 只有有音標的項目可以展開 -->
                <button
                  v-if="entry.kk"
                  type="button"
                  class="toggle"
                  :aria-expanded="expanded.has(entry.word)"
                  @click="toggleExpanded(entry)"
                >
                  {{ entry.word }}
                </button>
                <template v-else>{{ entry.word }}</template>
              </span>
              <span class="tags">
                <span v-for="item in subTagsOf(entry)" :key="item" class="tag sub" :data-sub="item">{{ item }}</span>
                <span v-for="tag in entry.tags" :key="tag" class="tag">{{ tag }}</span>
              </span>
            </div>
            <ul
              v-if="entry.kk && expanded.has(entry.word)"
              class="details"
              :style="{ height: `${extraHeight(entry)}px` }"
            >
              <li v-for="sound in entry.kk" :key="sound" :style="{ height: `${SOUND_HEIGHT}px` }">
                [{{ sound }}]
              </li>
            </ul>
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

.row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  overflow: hidden;
}

ul > li {
  border-bottom: 1px solid var(--color-border);
}

.details {
  padding-left: 1.7rem;
  overflow: hidden;
}

.details > li {
  border: 0;
  white-space: nowrap;
}

.toggle {
  font: inherit;
  color: inherit;
  background: none;
  border: 0;
  cursor: pointer;
}

/* 小箭頭提示可以展開 */
.toggle::after {
  content: '▾';
  display: inline-block;
  margin-left: 0.4rem;
  color: var(--color-muted);
}

.toggle[aria-expanded='true']::after {
  transform: rotate(180deg);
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

.tags {
  display: flex;
  gap: 0.25rem;
  max-width: 100%;
  overflow-x: auto;
  scrollbar-width: none;
}

.tag {
  padding: 0 0.4rem;
  font-size: 0.7rem;
  color: var(--color-muted);
  border: 1px solid var(--color-border);
  border-radius: 4px;
  white-space: nowrap;
}

.tag.sub {
  border-color: currentColor;
}

.tag.sub[data-sub='紅寶書'] {
  color: var(--color-subtag-red);
}

.tag.sub[data-sub='聖經'] {
  color: var(--color-subtag-blue);
}

/* 捲到底時，最後一筆不被 iPhone 底部橫條擋住 */
ul:not(.details) {
  padding-bottom: env(safe-area-inset-bottom);
}

@media (max-width: 640px) {
  select {
    font-size: 16px;
  }

  .row {
    flex-direction: column;
    align-items: flex-start;
    justify-content: center;
    gap: 0.25rem;
  }
}
</style>
