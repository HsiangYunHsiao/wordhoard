# Wordhoard

英文學習用的單字一覽表。Vue 3、TypeScript、Vite、Vue Router、Pinia。回覆使用繁體中文。

## 工作方式

- 使用者要求「先確認需求、不要開工」時，只討論，等使用者明確說開始才動手。

## 指令

- `npm run dev`：開發伺服器
- `npm run build`：型別檢查與打包
- `npm run lint`、`npm run format`

## 結構

- `src/router/tabs.ts`：頁籤清單。目前有「單字」、「片語」
- `src/components/EntryList.vue`：單字與片語共用的清單（虛擬捲動、部分比對搜尋）
- `src/utils/filterWords.ts`：搜尋與篩選邏輯（已勾選、標籤與子分類、開頭字母）
- `src/stores/checked.ts`：勾選狀態，刻意只存記憶體，重新整理就清空
- `src/components/SettingsMenu.vue`：右上角漢堡選單，hover 展開
- `src/stores/theme.ts`：主題，預設黑底白字，可切換白底黑字
- `src/data/words.ts`：單字資料，寫死在前端
- `src/data/phrases.ts`：片語資料（同樣的 `{ word, tags }` 格式），手動維護

## 片語資料

目前只收迪克遜片語（Dixson《Essential Idioms in English》的標題與 also 同義說法，不收解釋與例句），標籤只有 `迪克遜`。

## 單字資料

`words.ts` 由 `scripts/build_words.py` 產生，直接手改會在重跑時被蓋掉，所以要改腳本。

```sh
python3 scripts/build_words.py <來源資料夾>   # 需要 pypdf
```

格式是 `{ word: string, kk?: string[], tags: WordTag[] }`，日後可能擴充欄位。不需要中文解釋。

KK 音標由 `scripts/kk.py` 從 CMUdict 轉換。查不到、也無法由原形照規則推出的字就不放，不要猜。一字多音全部列出。音標放在單字下方的收折區（點單字展開，沒有音標的點了沒反應），用 `[]` 包住，顏色與單字一致。只有點勾選框本身才會勾選。片語不加音標。

### 收字規則

- 以 https://github.com/dwyl/english-words 的 `words.txt` 為底做剔除，丟掉實際用不到的字
- 先依使用頻率補到 70,000 筆（腳本的 `TARGET_TOTAL`），再剔除單純複數，剔除後不回補
- 沒有額外詞義的複數名詞不收（`abdomens`）；複數有自己意思的保留（`glasses`、`goods`）。規則在 `scripts/plurals.py`
- 只收 a–z 開頭；數字或符號開頭的忽略
- 美式英文為主，英式專用拼法不收
- 常用變形各自獨立一筆（-ed、-ing、-ment、-tion、un-、dis-、in-、im- 等），考試和生活都不會出現的不收
- 考試不考但生活會用的字（含髒話、俚語）要收；少用但值得學的也收

### 標籤規則

- 標籤只有考試分類：`GEPT`（不分級）、`SAT`、`TOEIC`、`TOEFL`、`GMAT`、`GRE`，可複選
- 唯一例外是 `美式`：美式拼法或美式用詞
- 基礎字（如 `come`）掛上全部考試標籤
- 不屬於任何考試的字 `tags: []`，不另設「生活」標籤
- GMAT 沒有完整字表，目前多半是推估
- `scripts/toefl_words.txt` 是從公開托福／TPO 字表收集的字（含專有名詞與學科詞彙），一律掛 `TOEFL`。更新方式見 `scripts/add_toefl.py`。不使用外洩考題
- 子分類放在 `subtags` 欄位，母子關係定義在 `src/types/word.ts` 的 `SUB_TAGS`，字表檔名定義在 `scripts/sublists.py`。子分類字表的字一律收錄並掛 `TOEFL`，不受英式拼法與複數規則剔除
  - `紅寶書`（紅色）：`scripts/toefl_book_words.txt`，紙本《TOEFL iBT 字彙紅寶書》索引的 3,598 字
  - `聖經`（藍色）：`scripts/toefl_bible_words.txt`，使用者手打提供
- 使用者給新字時：加進對應字表，再跑 `python3 scripts/add_toefl.py - <參考資料夾>`（需要 `words.txt`、`varcon.txt`、`cmudict.dict`、`wordnet.zip`）
- 介面上只有勾選母分類時，才出現子分類篩選按鈕與列上的子分類標籤（排在所有母分類的最左側）
