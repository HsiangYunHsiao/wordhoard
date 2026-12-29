import { SUB_TAGS, type WordEntry, type WordSubTag, type WordTag } from '@/types/word'

export interface WordQuery {
  text: string
  /** 符合任一標籤即列出；空陣列代表不篩選 */
  tags?: WordTag[]
  /** 只縮小所屬母分類的範圍，不影響其他選取的標籤 */
  subtags?: WordSubTag[]
  /** 開頭字母（小寫）；空字串代表不篩選 */
  letter?: string
  /** 有給就只列出集合內的項目 */
  only?: ReadonlySet<string>
}

/** 部分比對（不分大小寫）；完全相符與開頭相符的排在前面 */
export function filterWords(
  words: WordEntry[],
  { text, tags = [], subtags = [], letter = '', only }: WordQuery,
): WordEntry[] {
  const groups = tags.map((tag) => ({
    tag,
    subs: (SUB_TAGS[tag] ?? []).filter((sub) => subtags.includes(sub)),
  }))
  const keyword = text.trim().toLowerCase()
  const tagged =
    tags.length || letter || only
      ? words.filter(
          (entry) =>
            (!only || only.has(entry.word)) &&
            (!letter || entry.word.charAt(0).toLowerCase() === letter) &&
            (!groups.length ||
              groups.some(
                ({ tag, subs }) =>
                  entry.tags.includes(tag) &&
                  (!subs.length || subs.some((sub) => entry.subtags?.includes(sub))),
              )),
        )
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
