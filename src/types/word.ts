export type WordTag = 'GEPT' | 'SAT' | 'TOEIC' | 'TOEFL' | 'GMAT' | 'GRE' | '美式' | '迪克遜'

export type WordSubTag = '紅寶書' | '聖經'

/** 母分類底下的子分類 */
export const SUB_TAGS: Partial<Record<WordTag, WordSubTag[]>> = {
  TOEFL: ['紅寶書', '聖經'],
}

export interface WordEntry {
  word: string
  /** KK 音標（不含中括號）；一字多音有多筆，查不到就不放 */
  kk?: string[]
  tags: WordTag[]
  /** 子分類，母分類見 SUB_TAGS */
  subtags?: WordSubTag[]
}
