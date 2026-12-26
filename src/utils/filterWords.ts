import type { WordEntry, WordTag } from '@/types/word'

export interface WordQuery {
  text: string
  /** 預留給標籤篩選：目前介面不會傳入 */
  tags?: WordTag[]
}

/** 部分比對（不分大小寫）；完全相符與開頭相符的排在前面 */
export function filterWords(words: WordEntry[], { text, tags = [] }: WordQuery): WordEntry[] {
  const keyword = text.trim().toLowerCase()
  const tagged = tags.length
    ? words.filter((entry) => tags.some((tag) => entry.tags.includes(tag)))
    : words
  if (!keyword) return tagged

  const exact: WordEntry[] = []
  const prefix: WordEntry[] = []
  const partial: WordEntry[] = []
  for (const entry of tagged) {
    const index = entry.word.toLowerCase().indexOf(keyword)
    if (index < 0) continue
    if (index > 0) partial.push(entry)
    else if (entry.word.length === keyword.length) exact.push(entry)
    else prefix.push(entry)
  }
  return [...exact, ...prefix, ...partial]
}
