# 法語音標 · 1.049

基準為主分支 1.048（`865c36a`），TTF SHA-256 為 `29dec8c0c7249fba13ba48ef8f1ffe4321ab0b1d4ad282ea834add80f250e64e`。逐一檢查 TTF、WOFF2 的 Unicode cmap format 4 和 12。下表列出教學與字典廣式轉寫的檢查範圍。[Le Robert 法語拼寫與語音](https://dictionnaire.lerobert.com/guide/graphies-et-sons-du-francais)

| 範圍 | 檢查字元 | 1.048 缺項 |
|---|---|---|
| 口母音 | i y u e ø o ə ɛ œ ɔ a ɑ | ɑ |
| 鼻母音 | ɑ̃ ɛ̃ ɔ̃ œ̃ | ɑ；四組均缺專用上方定位 |
| 子音及半母音 | p b t d k ɡ f v s z ʃ ʒ m n ɲ ŋ l ʁ j ɥ w | ɲ |
| 標記 | ‿ . ː / [ ] | ‿ |

1.049 補上表內三個碼位。ɑ 採用字型的 o 字腹，加上直筆與收筆；ɲ 接合 n 和 j 的左下鉤，與右側下伸的 ŋ 可對照。‿ 沿用手寫短音符的弧線。四個鼻母音使用既有 U+0303，加上限定這四個基字的 GPOS 定位。波浪符在各自字面上方 44 個字型單位，水平置中，advance 為零。

`python tools/font/verify_french_ipa.py` 核對兩種發行格式的新增映射、舊有 glyph ID／輪廓／水平及垂直字距、HarfBuzz 鼻化定位與例詞。Chrome 158 使用下載字型顯示四個副詞、montagne 和 les amis；已檢視網頁及單頁 PDF。[瀏覽器樣張](../proofs/quanfangwei-french-ipa.png) · [可列印測試頁](../french-ipa-proof.html)

## 先前 93 碼位清單的複查

以 1.049 對照原始 [93 筆檢查資料](german-ipa-baseline.json)，70 個有字，23 個仍缺。所有基礎德語項目都有字。下列項目屬於原清單的擴充範圍；◌ 表示組合位置。

| 原清單分類 | 仍缺 |
|---|---|
| R 變體、細式音標及附加標記（16） | ʀ ɾ ʰ ɱ ɣ ʝ ɦ ʋ ɹ ◌̥ ◌̬ ◌̚ ◌̰ ˑ ◌͡◌ ◌͜◌ |
| 外來語原音（7） | æ ʌ ð ɒ ɜ ɚ ɝ |
