export type WordTag = 'GEPT' | 'SAT' | 'TOEIC' | 'TOEFL' | 'GMAT' | 'GRE' | '美式' | '迪克遜'

export interface WordEntry {
  word: string
  /** KK 音標（不含中括號）；一字多音有多筆，查不到就不放 */
  kk?: string[]
  tags: WordTag[]
}
