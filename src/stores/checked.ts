import { reactive } from 'vue'
import { defineStore } from 'pinia'

/** 勾選的項目：只存在記憶體，重新整理就清空；切換頁籤會保留 */
export const useCheckedStore = defineStore('checked', () => {
  // 各清單分開記，單字與片語同名時互不影響
  const lists = reactive(new Map<string, Set<string>>())
  const empty: ReadonlySet<string> = new Set()

  function of(list: string): ReadonlySet<string> {
    return lists.get(list) ?? empty
  }

  function toggle(list: string, word: string) {
    if (!lists.has(list)) lists.set(list, new Set())
    const words = lists.get(list)!
    if (!words.delete(word)) words.add(word)
  }

  return { lists, of, toggle }
})
