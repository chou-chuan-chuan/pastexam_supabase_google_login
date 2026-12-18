# 歌曲歌詞 PDF 資料庫

這個專案已從「考古題 PDF 檔案庫」完整改造成 GitHub Pages 相容的歌曲歌詞資料庫。使用者可以上傳有權使用的歌詞 PDF、搜尋歌曲、播放 YouTube 官方嵌入影片，並在獨立閱讀頁依播放時間查看同步歌詞；管理員負責審核、同步歌詞與標籤。

## 功能

- Google OAuth PKCE、session persistence、安全 callback 清理與首頁／管理頁 redirect。
- `pending`、`approved`、`rejected` 審核流程與 RLS 權限邊界。
- 私有 `lyrics-pdfs` bucket、短效 signed URL PDF 預覽與下載。
- 共用 PDF.js 多頁閱讀器，提供頁碼、縮放、整頁／頁寬、旋轉與原檔列印控制。
- 歌曲名稱、歌手、專輯、年份、語言、曲風、備註與多標籤搜尋／篩選。
- YouTube watch、`youtu.be`、embed、shorts URL 正規化，只儲存 11 字元 video ID。
- YouTube IFrame Player API；不自動播放、不下載影音、不使用 Data API key。
- 同步歌詞依 cue 原始時間高亮，支援 seek 與自動捲動。
- 管理員 LRC 匯入、逐行手動打點、metadata 與 tags 管理。
- 34 個 Node 內建 test runner 測試；沒有網站 build step 或大型 framework。

PDF 列印會從閱讀器已取得的原始 PDF bytes 建立暫時 Blob URL，交由瀏覽器的 PDF 列印功能處理全部頁面與原始品質；若瀏覽器阻擋 iframe 內列印，閱讀器會改以新分頁開啟同一份暫時 PDF，讓使用者使用瀏覽器列印。暫時 iframe 與 Object URL 會在重試、關閉閱讀器或延遲清理時釋放。

## 荃方位補寫體

目前版本 **1.051 — 補上「吿」與「❖」**。「吿」保留獨立編碼，顯示時與「告」同形、同寬。「❖」由四枚縮小的手寫菱形組成。[字樣對照](tools/font/proofs/quanfangwei-gao-floret.png)｜[驗證紀錄](tools/font/reports/gao-floret.md)

保留版本 **1.049 — 法語音標**。補上 ɑ、ɲ 與連音符 ‿，四個鼻母音 ɑ̃、ɛ̃、ɔ̃、œ̃ 共用原字型的手寫波浪符。

保留版本 **1.048 — 天文公式符號**。修整根號的水平接點，新增原生下標 ⱼ、ₖ、ₚ 與太陽符號 ☉。

保留版本 **1.047 — 全形中括號修整**。將 `［］` 的原手寫輪廓縮至 82% 並置中，字格與全形小括號同寬，括號左右增加留白。ASCII 中括號與小括號不變。

保留版本 **1.046 — 「憂」多餘斜線修正**。移除 U+6182 輪廓中伸出字格的控制點，保留原有手寫筆畫、字距與垂直原點。[前後樣張](tools/font/proofs/quanfangwei-han-you.png)、[驗證紀錄](tools/font/reports/han-you.md)。

保留版本 **1.045 — 片假名「ヲ」右上接筆修正**：將 `ヲ`（U+30F2）的右側主筆延伸到第一條橫筆右端，形成自然、連續的右上接點，避免在小尺寸看成 `ラ`；下方橫筆、主筆後半曲線與 960-unit advance 保留。[樣張](tools/font/proofs/quanfangwei-katakana-wo-junction.png)、[QA 報告](tools/font/reports/katakana-wo-junction.md)。

保留版本 **1.044 — 補齊倒驚嘆號**：新增 `¡`（U+00A1，INVERTED EXCLAMATION MARK），將字型原有 `!` 旋轉 180° 製成，保留手寫輪廓、字高、字距及點與主筆間距；其餘字形與排版表保留。[樣張](tools/font/proofs/quanfangwei-exclamdown.png)、[QA 報告](tools/font/reports/exclamdown.md)。

保留版本 **1.043 — 補齊 ɥ**：新增 `ɥ`（U+0265，倒置 h），直接旋轉字型原有 `h` 製成，保留手寫筆觸與字距；支援既有組合符號定位，其餘字形保留。[樣張](tools/font/proofs/quanfangwei-turned-h.png)、[QA 報告](tools/font/reports/turned-h.md)。

保留版本 **1.033 — 量子物理數學符號**：P0–P3 全部 **45 個碼位**原生支援；10,467 個既有 glyph 的輪廓 bytes、字寬與垂直 metrics 完全不變。新增 cmap／coverage 稽核、原生字型校準頁與完整回歸比對。[45 字校準圖](tools/font/proofs/quanfangwei-quantum-glyphs.png)、[公式混排](tools/font/proofs/quanfangwei-quantum-context-40.png)、[版本／雜湊／驗證報告](tools/font/reports/quantum-symbols.md)。

保留版本 **1.032 — Sokuon lower-left optical positioning**：`っ` 平移 **(-107,-138)**、`ッ` 平移 **(-155,-88)**，使 final ink anchor 與已審核的 `ゃゅょ／ャュョ` 同為 **(180,-32)**。保留既有尺寸、拓撲、筆壓與 **960-unit advance**；`つ／ツ`、其他所有小假名及全域 bottom alignment 不變。[可見字格校樣](tools/font/proofs/quanfangwei-sokuon-cell-position.png)、[20／32／64／192 px 前後比較](tools/font/proofs/quanfangwei-sokuon-before-after.png)、[量測與驗證報告](tools/font/reports/sokuon-position.md)。

保留版本 **1.031 — French guillemet coverage**：新增原生 `« »`，使 `et pleins d’ennuis, personne ne murmure « je t’aime »` 全句使用荃方位手寫字型。來源字型缺少 `« » ‹ ›`，因此僅由原始 `< >` 輪廓組成 compact 雙角引號；沒有使用外部字型 outline，既有 glyphs 全部不變。[16／20／32／64／192 px 校樣](tools/font/proofs/quanfangwei-french-guillemets.png)、[來源與驗證報告](tools/font/reports/french-guillemets.md)。

保留版本 **1.030 — Subtle `と` reduction and clearer `ど` separation**：standalone `と` 繞水平中心與固定 `yMin=-14` 作 **0.98 等比縮小**；`ど` 內的無 Unicode mapping helper `uni3068.qfwDoBase` 再縮為新版 `と` 的 **0.92**，相對 1.029 原字身的有效比例為 **0.9016**。兩者皆保留 960 advance 與底線；共用 dakuten 設計、anchor 與 `(708,-160)` 位置不變。`ど` 的最短輪廓間距由 `54.800 → 78.800 units`（20 px 約 1.54 px），無 embolden。[量測與驗證報告](tools/font/reports/do-base-clearance.md)、[20／32／64／192 px CURRENT／A／B／C／FINAL 校樣](tools/font/proofs/quanfangwei-do-base-clearance.png)。

Version 1.028 的 scoped `踊` optical-size correction 完整保留：U+8E0A 仍是 1.208475 等比放大、高度 713、bottom −14、advance 826，其他 Han 不變。

下列 1.027 說明記錄目前仍完整保留的假名驗收基準。

Version **1.027** 同時包含局部 `て／で` 濁點間距修正：`て` 專用 anchor offset 由 `+17 → +82`，在既有 anchor scale 後相當於只把它的濁點上移 58 units。最短輪廓間距由 7.81 增至 51.225 units（20 px 約 1 px）；`て` 本體、共用濁點、其他濁音與整體 −56 位移完全不變。預組合 `で` 與分解 `で` 共用相同位置。[量測報告](tools/font/reports/de-dakuten-clearance.md)與[20／32／64／192 px 專用校樣](tools/font/proofs/quanfangwei-de-dakuten-clearance.png)。

已驗收版本 **1.027 — Kana–Han bottom alignment**：保留 Version 1.026 已驗收的大小與全部手寫結構，將假名系統整體向下平移 **56 units**。沿用同一組 59 個 Han 與各 46 個基本假名；Han median ink bottom 為 `−14`，合併假名為 `41.5`，實測差 `−55.5` 取整數 `−56`。比較 `−64／−56／−48` 後選定 `−56`；平假名字底中位數 `44.5 → −11.5`，片假名 `41 → −15`，Han 完全不動。

平假名 scale `0.894078195335`、片假名 scale `0.946843040146` 保持不變。最終 TrueType 座標只加 `(0,−56)`，不再縮放或重新取整；字寬、字高、筆壓、x 座標與 960-unit advance 均不變。小假名、iteration、長音與濁點／半濁點一起移動；六個 yōon 的左下 ink anchor 由 `(180,24)` 隨全體移至 `(180,−32)`，相對位置與兩格結構不變。GPOS 的 base／mark anchors 同步平移，再對 `て` 加入上述局部間距修正，預組合與分解組合位置一致。

[整體位移階段的 32 px 前後 proof](tools/font/proofs/quanfangwei-kana-bottom-alignment.png)、[20 px](tools/font/proofs/quanfangwei-kana-bottom-alignment-small.png)、[64 px](tools/font/proofs/quanfangwei-kana-bottom-alignment-large.png)、[字底輔助線](tools/font/proofs/quanfangwei-kana-bottom-alignment-guides.png)與[完整量測／驗證報告](tools/font/reports/kana-bottom-alignment.md)記錄候選值、頂部位置、small kana、yōon 和 marks 檢查。所有 Han（含 `壁／堅`）、Latin／French／German、全域 ascent／descent／line metrics 不變；沒有 CSS／JS workaround、SQL／migration 或 production DB 修改。

Version 1.025 的[主要 41 字手寫稿](tools/font/references/hiragana-maintainer-master-v2.png)及[補充 na-row 手寫稿](tools/font/references/hiragana-maintainer-master-v2-na-row.png)仍是完整 Master v2 authority，全部 source points、topology、reference hashes 及逐字 optical transforms 不變。[1.026 大小比例報告](tools/font/reports/kana-kanji-scale-balance.md)保留為已驗收的大小基準，[1.025 revision report](tools/font/reports/hiragana-master-v2.md)與[absolute metric report](tools/font/reports/hiragana-standard-metrics.md)保留為歷史紀錄。下列舊版本敘述同樣是歷史紀錄。

網站目前全站使用「荃方位補寫體」（英文 Family Name：`QuanFangwei Supplement Script`），並在 CSS 註冊為 `QuanFangwei Supplement Web`。它是基於[官方辰宇落雁體 repository](https://github.com/Chenyu-otf/chenyuluoyan_thin)，依 SIL Open Font License 1.1 獨立製作的缺字補寫版本，不是原作者官方更新或發布版本，也不代表原作者背書。

原字型的 Reserved Font Name「辰宇落雁」與「Chenyuluoyan」沒有用作衍生字型的 Family、Full、PostScript 或 Typographic Family Name。原作者 copyright、官方來源、credit 與完整 OFL 文件均保留。原始官方檔案未修改，仍位於：

- `assets/fonts/chenyuluoyan/ChenYuluoyan-2.0-Thin.ttf`
- `assets/fonts/chenyuluoyan/license.txt`

衍生版目前支援：

- `¡` U+00A1 / `exclamdown`：以原始 U+0021 `exclam` 繞 advance 與 ink 中心旋轉 180°；不縮放或修改控制點，保留 215-unit advance、402-unit ink height 與 120-unit 點距。
- `«` U+00AB / `guillemotleft`、`»` U+00BB / `guillemotright`：只由原始 `<` / `>` 手寫 components 組成，327-unit advance，無外部字型 outline。

- `¿` U+00BF INVERTED QUESTION MARK：以原始 U+003F `question` 旋轉 180°，再做 +3 x／-12 y 的位置修正及 8 units 的點距微調；來源問號輪廓與 advance 未改。
- `Ç` U+00C7 LATIN CAPITAL LETTER C WITH CEDILLA：由完全未改形的原始 U+0043 `C` 與新增的 U+00B8 `cedilla` 組成；原字型沒有 cedilla，精修版使用原始 U+003B `semicolon` 的下方手寫尾筆，經非等比縮放與 -7° 旋轉後置於 C 的光學中心。
- `ç` U+00E7 LATIN SMALL LETTER C WITH CEDILLA：由完全未改形的原始 U+0063 `c` 與同一精修 U+00B8 `cedilla` 組成；cedilla 位移 `+81 x / +10 y`，保持原始 c 的 advance 與 side bearings。
- `◌̧` U+0327 COMBINING CEDILLA（glyph name：`uni0327`）：identity component 共享 U+00B8 `cedilla` 的精修輪廓，advance width 為 0。保留原始 GPOS/GDEF，並在既有 `mark` feature 附加 MarkBasePos lookup；C/c base anchors 分別為 `<221 91>`／`<176 101>`，mark anchor `<95 91>`，重現預組合 `Ç`／`ç` 的位置與 26-unit gap。因此字型同時原生支援 `Ç`／`Ç` 及 `ç`／`ç`，不需全域 NFC normalization。
- `Œ` U+0152 LATIN CAPITAL LIGATURE OE（glyph name：`OE`）：Version 1.021 新增的衍生補寫字元，只以原始大寫 `O`／`E` identity components 建構。兩者保持原生 cap-height、baseline 與 stroke weight，`E` 依 `O` 實測 ink width 向左重疊 10%；`Œuvre`／`ŒUVRE` 不再依賴 serif/system fallback。
- `œ` U+0153 LATIN SMALL LIGATURE OE（glyph name：`oe`）：同版新增，只以原始小寫 `o`／`e` identity components 建構。兩個來源輪廓維持原生比例與 baseline，`e` 依 `o` 的實測 ink width 向左重疊 10%，advance 由 final ink bounds 與來源 side bearings 決定；針對 `cœur`、`sœur`、`œuvre`、`bœuf`、`vœu` 做光學間距驗收。兩個 OE 連字皆沒有使用外部字型 outline，也沒有 CSS fallback 或 JavaScript 文字替換。
- `き` U+304D HIRAGANA LETTER KI：Version 1.021 依維護者新提供的手寫 PNG 作為 authoritative structural reference，明確替換舊 12-branch source topology，改為兩個 crossing crossbars、一個長下行斜筆與一個分離下方曲橫筆的 4-stroke center-line；混排 QA 後保留 0.96 scale 並光學右移 24 units。Raster 不直接安裝，final outline 仍由既有 variable-width renderer 產生；`ぎ` U+304E 自動繼承新版 `き` + 原有 dakuten，未使用外部日本字型 outline。
- `や` U+3084 HIRAGANA LETTER YA：Version 1.022 以維護者新提供的手寫 PNG 為 authoritative structural reference，將舊 7-branch topology 替換為 compact hooked cross-stroke、分離 upper mark 與長斜下行筆的 3-stroke center-line。`ゃ` U+3083 仍由 normalized `や` 以 0.72 scale 衝生，不維護獨立骨架；已驗證常見 yōon 組合。PNG 不直接安裝，未使用外部日文字型 outline。
- `ゃゅょ`／`ャュョ` yōon small kana：Version 1.023 在現有 0.72-scale 建構完成後，只套用六字專用的 x/y optical translation，使 ink 位於各自 full-width glyph cell 的左下區域。960-unit advance、來源大字 `やゆよ／ヤユヨ` topology 與其他小假名完全不變；沒有 ligature、pair-specific kerning、CSS／JavaScript 位移或外部日文字型 outline。
- `お` U+304A／`ぉ` U+3049：Version 1.023 以維護者新提供的手寫 PNG 為 authoritative structural reference，將 `お` 舊 8-branch source 替換為三筆 clean center-lines：upper cross、tall vertical/open asymmetric lower body、detached upper-right stroke。`ぉ` 由新 `お` 以一般小平假名 0.72 scale 重建，保留 normal small-kana positioning，明確不使用 yōon lower-left offset。圖片只作來源證明，未直接安裝、autotrace 或使用外部日文字型 outline。
- `壁` U+58C1／`堅` U+5805：Version 1.023 保留官方來源 drawing 與原 advance，只建立分別向上 `45`／`35 units` 的 source-identical optical copy，將視覺重心調至 `y=365`／`354.5`。無重畫、無全域 CJK baseline／ascent／descent／line-metric 修改，也無 CSS／JavaScript workaround。
- Version 1.024 focused repair：直接量測維護者黑色手寫外框的比例、筆寬與 medial skeleton，再由既有 variable-width renderer 統一為辰宇落雁體筆壓／圓角／收筆。除重修 `お`、局部調和 `す`、新 `う` 外，同版以新 reference sheets 明確替換 `あ／い／さ／き／と／り`；新版 `き` 明確 supersede Version 1.021。`ぁ／ぃ／ぅ／ぉ` 走一般 0.72-scale 小假名路徑，`ざ／ぎ／ど／ず／ゔ` 繼承新版 base 與既有 dakuten；只有 `ゃゅょ／ャュョ` 使用 yōon lower-left offset。`壁／堅` 的 dy 分別由 `+45／+35 → +97／+55`，兩字 bottom 同為 `-15`。沒有全域平假名字重、CJK baseline 或外部日文字型 outline 變更。

第一版的 `¿` 是未做視覺校正的機械旋轉，第一版 cedilla 則只是將逗號向下移，因此分別有句首高度偏高、點距僵硬，以及 cedilla 偏小、像黏上的逗號等問題。現在的建置腳本把 optical correction 寫成固定 font-unit 參數，可從官方原始 TTF 重現；自動測試會檢查留白、中心、間距、碰撞與裁切，但筆勢是否自然仍需配合多尺寸 proof 人工判斷。

輸出與授權紀錄：

- `assets/fonts/quanfangwei-supplement/QuanFangweiSupplementScript-Regular.ttf`
- `assets/fonts/quanfangwei-supplement/QuanFangweiSupplementScript-Regular.woff2`
- `assets/fonts/quanfangwei-supplement/OFL.txt`
- `assets/fonts/quanfangwei-supplement/MODIFICATIONS.md`

可重複建置與驗證檔案：

- `tools/font/build_supplement_font.py`
- `tools/font/verify_supplement_font.py`
- `tools/font/render_proof.py`
- `tools/font/render_oe_proof.py`
- `tools/font/render_ki_proof.py`
- `tools/font/render_yoon_position_proofs.py`
- `tools/font/verify_yoon_position.py`
- `tools/font/render_o_proof.py`
- `tools/font/verify_hiragana_o.py`
- `tools/font/render_cjk_vertical_alignment_proof.py`
- `tools/font/verify_cjk_vertical_alignment.py`
- `tools/font/analyze_glyphs.py`
- `tools/font/glyph_manifest.json`
- `tools/font/proofs/quanfangwei-supplement-proof.png`
- `tools/font/proofs/quanfangwei-glyph-analysis.png`
- `tools/font/proofs/quanfangwei-glyph-analysis.json`
- `tools/font/proofs/quanfangwei-optical-proof.png`
- `tools/font/proofs/quanfangwei-natural-proof.png`
- `tools/font/proofs/quanfangwei-cedilla-proof.png`
- `tools/font/proofs/quanfangwei-cedilla-proof.txt`
- `tools/font/proofs/quanfangwei-german-proof.png`
- `tools/font/proofs/quanfangwei-german-proof.txt`
- `tools/font/proofs/quanfangwei-sharp-s-proof.png`
- `tools/font/proofs/quanfangwei-oe-proof.png`
- `tools/font/proofs/quanfangwei-ki-proof.png`
- `tools/font/proofs/quanfangwei-kana-master-proof.png`
- `tools/font/proofs/quanfangwei-hiragana-proof.png`
- `tools/font/proofs/quanfangwei-katakana-proof.png`
- `tools/font/proofs/quanfangwei-dakuten-proof.png`
- `tools/font/proofs/quanfangwei-japanese-lyrics-proof.png`
- `tools/font/reports/japanese_coverage.json`／`.md`
- `tools/font/reports/japanese_kanji_missing.json`／`.md`
- `tools/font/README.md`

Windows 建置命令：

```powershell
python -m pip install -r tools/font/requirements.txt
python tools/font/build_supplement_font.py
python tools/font/verify_supplement_font.py
python tools/font/render_proof.py
python tools/font/render_oe_proof.py
python tools/font/render_ki_proof.py
python tools/font/analyze_glyphs.py
python tools/font/audit_japanese_coverage.py
python tools/font/audit_japanese_kanji.py
python tools/font/audit_japanese_weight.py
python tools/font/verify_japanese_weight.py
```

目前驗證環境沒有 FontForge，實際建置使用 fontTools 的 TrueType pen、composite glyph、OpenType layout builder 與 WOFF2 writer，不需 FontForge GUI。建置會核對官方來源 SHA-256、參考圖與 Unicode 身分，失敗時回傳非零狀態；verifier 會檢查兩種格式、cmap、輪廓／component、原始 cmap 與 glyph 順序、name table、OFL metadata、metrics、bounds、advance、GDEF mark class、GPOS anchors，以及補寫字形的 side bearings、光學中心近似值、點距、component identity、碰撞與 clipping；也會確認原始 GPOS lookups 未被覆蓋，並以 uharfbuzz 強制走分解序列，驗證 mark 最終 origin 為 `+126 x / 0 y`。官方字型的 TrueType hint program 超過 FreeType/Pillow function-definition 限制，因此衍生版移除 hint bytecode，但保留輪廓、cmap、glyph 順序與 metrics。

German coverage（Version 1.005）：`Ä Ö Ü`、`ä ö ü`、`ß ẞ`、U+00A8 DIAERESIS 與 U+0308 COMBINING DIAERESIS。官方原字型原本已有六個 Umlaut composite、`uni0308` 與對應 GPOS anchors，當時衍生版完整保留，1.040 後僅調整 Ü／ü 雙點的垂直間距；本版新增 spacing `dieresis`。依最新提供的字母表參考，ß 與 ẞ 改採原字型 U+03B2 `beta` 的連續手寫輪廓語言：小寫保留原生比例，大寫縮短 descender 並調至 capital zone。兩個德文字元仍有獨立 cmap，U+03B2 沒有被修改，也沒有使用外部字型輪廓。預組合與分解 Umlaut 均由字型原生支援，不使用全域 NFC normalization。

### Japanese Phase 1 Support（current font Version 1.026）

同一組 `QuanFangweiSupplementScript-Regular.ttf`／`.woff2` 現在支援現代日文基本平假名、片假名、小假名、濁音、半濁音、U+3099／U+309A combining marks、U+309B／U+309C spacing marks、長音、middle dot、iteration marks 與指定的常用日文標點。預組合與分解序列（例如 `が`／`が`、`ぱ`／`ぱ`、`ガ`／`ガ`、`パ`／`パ`）共用同一 mark contour 與 GPOS anchor delta，不靠 JavaScript NFC normalization。

Version 1.007 針對第一版 proof 中辨識度不足的假名重新設計標準現代字形骨架：`の` 改為有清楚開口與內收尾筆的單筆旋線，`お`、`ぬ`、`ふ`、`み`、`む`、`め`、`も`、`ゆ`、`る`、`ろ`、`を` 重新整理 counter 與交叉關係，並加強 `シ／ツ`、`ソ／ン` 在小字尺寸的方向差異。輪廓仍由 repository 內原創中心線重建，沒有複製外部日本字型。

Version 1.008 以使用者提供的標準手寫五十音表作為字形結構、開口與比例模板，但不 trace 或嵌入圖片輪廓。實測原版本的平假名／片假名 median optical center 比中文字高約 145 font units；本版在 deterministic build 階段將所有假名下移 145 units、中央日文符號下移 120 units，並把 dakuten／handakuten 的 GPOS base anchor y 從 835 同步調為 690。中文、平假名與片假名現在使用同一 baseline 時不需 CSS offset，混排不再出現日文字往上飄。

Version 1.009 重新設計完整現代平假名的原創 center-line source，依使用者提供的手寫五十音表校對辨識骨架與字面比例，但不描摹 raster edge。`さ` 與 `ち` 改用明確分離的下段結構；`の` 改為斜入、左側回環、右側長收筆，不再像英文字母 O 或雙圈螺旋。新增 `tools/font/proofs/quanfangwei-hiragana-redesign-proof.png`，以 120 px 字格與 48 px 歌詞混排逐字驗收。

Version 1.010 以專案維護者本人提供的手寫稿作為實際 SVG 來源：來源圖中的 43 個基本平假名經分格、輪廓清理與固定座標正規化後保存為版本化 SVG。Version 1.011 再將完整 46 個現代基本平假名整理成 per-glyph center-line branches，由既有 variable-width handwriting renderer 產生最終輪廓。

Version 1.014 以穩定版 1.013 的 `USER_HANDWRITING_REFINED` 為不可替換基準，只在外層逐字套用等比例 optical scale／translation；`を` 縮小、`る` 放大，並審查全部 46 字。所有小平假名均由 normalization 後的大字以 0.72 比例衍生，包含 `ゃ←や`，不另換回舊假名骨架。

U+61D0 `懐` 結合辰宇落雁體原生 `懷` 的上／左結構與原生 `衣` 的下部輪廓；`衣` 只作等比例縮放與定位。U+3005 `々` 使用 project-local center-lines 並將右側缺口連起；U+5915 `夕` 完全不改。主要驗收圖為 `tools/font/proofs/quanfangwei-hiragana-optical-before-after-proof.png`、`quanfangwei-small-kana-ya-proof.png`、`quanfangwei-user-japanese-specials-proof.png` 與 `quanfangwei-user-japanese-mixed-proof.png`。

假名輪廓是 repository 內原創、可版本控制的 center-line source，使用與辰宇落雁體約 51 font-unit 筆畫相符的 variable-width renderer 重建；端點、曲率、傾斜、重心與小假名 optical scale 均逐字調整。濁點參考原字型的 quotation-like short strokes、apostrophe、semicolon 與中文點筆；半濁點參考原字型 `。`、`口`、`日` 等手寫圈／框形筆勢。沒有載入、trace、skew 或複製 Noto、Yu Gothic、Meiryo、Hiragino 或任何其他外部日本字型輪廓。

日文漢字目前以 Unicode shared code point 沿用既有辰宇落雁中文字形；Phase 1 不新增大規模 `locl JAN`，以免破壞繁體中文。Japanese-specific glyph variants 是 future work。

Known limitations：Phase 1 不保證所有 Jōyō Kanji 的日本字形變體、vertical Japanese typesetting、ruby annotation typography、complete Ainu katakana extensions、historical kana、half-width katakana 或每一種 Japanese punctuation variant；但一般現代日文歌曲的假名部分應完整顯示。Phase 2 將依本機 TXT／LRC／JSON 歌詞 audit 的頻率補足實際缺少漢字，並評估 regional variants。

`assets/style.css` 讓 WOFF2 優先、TTF 作為 fallback，本次依 scope 保留既有的 `?v=1.024` cache key，並透過 `--font-ui` 套用 header、內文、標題、卡片、表單、按鈕、placeholder、dialog、管理頁、歌曲頁與 footer。全站使用 `font-weight: 400` 與 `font-synthesis: none`；若 webfont 無法載入，才依序 fallback 到 `Noto Serif TC`、系統宋體與通用 serif。

確認瀏覽器沒有 fallback：以本機 server 開啟 `tools/font/browser-proof.html`，在 Network 確認 `QuanFangweiSupplementScript-Regular.woff2?v=1.033` 回覆 200，且 console 沒有 OTS／decode error；再檢查 `Personne ne fait battre mon cœur`、Latin、German、cedilla、平假名、片假名、預組合／分解濁音與日中混排皆由 `QuanFangwei Supplement Web` 覆蓋。`tools/font/japanese-song-fixture.html` 只作歌曲頁 UI 驗收，不會寫入 production data。中文字與假名的同 baseline 混排可另查看 `tools/font/proofs/quanfangwei-cjk-kana-alignment-proof.png`。

## 品牌圖像

三個頁面的 header 使用 `assets/branding/logo-retro.png` 復古唱片／歌詞圖像；browser tab 則使用同圖案的 256×256 緊密裁切版 `assets/branding/favicon.png`，讓小尺寸圖示更清楚。兩個 PNG 均保持透明背景，header CSS 只以等比例縮放和裁切透明留白來適應桌機與手機頁首，不會加上白底或實色底塊；舊的 `LY` 漸層方塊已移除。

## Supabase project 現況

`config.js` 目前仍指向：

```text
https://hxzbuupsbawfeosnboie.supabase.co
```

這個 hostname 先前曾回覆 DNS `NXDOMAIN`，因此不應在未驗證時自行替換 project。2026-08-02 重新檢查的結果是：DNS 已可解析、`/auth/v1/settings` 使用目前的 publishable key 回覆 HTTP 200，且 Google Provider 為 enabled。舊 `exams` REST endpoint 回覆 200，但新 `songs` endpoint 回覆 404，表示這個 project 目前可連線、但尚未套用 lyrics migration。

因此現階段仍不能宣稱真實歌曲資料、PDF Storage、lyrics RLS 或完整 Google 登入已驗收。請先依下方「既有 project」步驟執行 `supabase/lyrics_library_migration.sql`，再完成真實帳號登入、上傳、審核與公開讀取測試。不要混用不同 project 的 URL 與 key。

瀏覽器端只可使用 `sb_publishable_...` 或 legacy anon key。不要把 Database password、`service_role`、`sb_secret_...` 或 Google Client Secret 放進 repository 或對話。

## 資料庫 schema

### `songs`

儲存 `title`、`artist`、`album`、`release_year`、`language`、`genre`、`notes`、正規化後的 `youtube_video_id`、`pdf_path`、原始檔名、`uploader_id`、安全的 `uploader_display_name`、審核狀態及建立／更新／審核時間。display name 由 server-side trigger 從 Google/OAuth `auth.users` metadata 的名稱 claims 解析，沒有名稱時才使用 UUID，且不把 email、token 或其他敏感欄位複製到歌曲列。video ID 有格式 constraint，status 只有三種值，`updated_at` 由 trigger 維護。

### `lyric_cues`

每句歌詞一列，包含 `song_id`、`line_index`、`start_ms`、可選 `end_ms` 與純文字 `text`。歌曲刪除時 cascade；同一首歌的 line index 唯一，時間有非負與 end-after-start constraints。

### `tags` / `song_tags`

Tags 有唯一名稱與 slug；`song_tags` 使用 composite primary key。管理員可 CRUD，使用中的 tag 必須在確認影響歌曲數後透過 `delete_tag` RPC 原子移除關聯。

### Functions 與 RLS

- `is_admin()`：security-definer 管理員檢查，不向前端暴露名單。
- `set_song_tags()`：上傳者只能設定自己 pending song 的既有 tags；管理員可管理全部。
- `replace_song_lyric_cues()`：僅管理員可用；在單一 transaction 中 delete + insert，失敗時整批回滾，避免半套同步資料。
- `delete_tag()`：僅管理員可用；使用中的 tag 需要 `p_confirm_used=true`。
- 公開訪客只能讀 approved songs 及其 cues/tags/PDF。
- 登入者另可讀自己的 pending／rejected songs；只能新增自己的 pending song、修改／刪除自己的 pending song 與其 tag relations。
- 同步歌詞預設只由管理員維護；前端隱藏按鈕不是權限邊界。
- 管理員可管理所有 songs、cues、tags 與審核狀態。

## Storage

新 bucket：

```text
lyrics-pdfs
```

Bucket 是 private，限制 `application/pdf` 與 50 MB（必須和 `MAX_FILE_SIZE_BYTES` 一致）。檔案路徑是：

```text
user-id/unique-file-name.pdf
```

公開 approved PDF 透過 RLS 授權後建立短效 signed URL。使用者只能清理自己 pending song 的 PDF 或尚未建立 row 的 orphan upload；管理員可刪除全部。網站不會把 YouTube 音訊上傳到 Supabase。

## 新 Supabase project 安裝

1. 在 SQL Editor 執行 `supabase/setup.sql`。
2. 設定 Google Provider，並讓預定管理員先登入一次，使帳號出現在 `auth.users`。
3. 如需更換管理員 email，先編輯 `supabase/admin_setup.sql` 最後的 email，再執行該檔案。
4. 確認 SQL 最後查詢回傳管理員 email。
5. 更新 `config.js` 的 Project URL 與匹配的 browser-safe publishable/anon key。
6. 執行本機測試與真實 OAuth／上傳／審核驗收後才 merge 或部署。

`setup.sql` 會建立完整 lyrics schema、indexes、functions、policies、triggers 與 `lyrics-pdfs` bucket。

## 既有舊 project migration

在已經有 `public.exams` 與 `past-exams` bucket 的 project，執行：

1. `supabase/lyrics_library_migration.sql`
2. `supabase/admin_setup.sql`

Migration 是可重複執行且自包含的版本，會在舊 schema 旁新增 lyrics schema。它不會 drop `exams`、刪除 `past-exams`，也不搬移舊 PDF。新版前端只使用 `songs` 與 `lyrics-pdfs`。

確認新版資料與備份無誤後，可日後由 project owner 在維護時段人工評估是否移除舊 table/bucket；repository 不提供自動永久刪除舊資料的 migration。

## Google OAuth 設定

Google Cloud Console 的 Web application OAuth client：

Authorized JavaScript origins（只能是 origin）：

```text
http://localhost:8000
https://chou-chuan-chuan.github.io
```

Authorized redirect URI 必須是實際 Supabase callback，不是 GitHub Pages：

```text
https://ACTUAL_PROJECT_REFERENCE.supabase.co/auth/v1/callback
```

若原 project 恢復，預期 callback 是：

```text
https://hxzbuupsbawfeosnboie.supabase.co/auth/v1/callback
```

Google Client Secret 只貼到 Supabase Dashboard → Authentication → Providers → Google。External consent screen 若在 Testing，必須加入測試帳號。

## Supabase URL Configuration

Site URL：

```text
https://chou-chuan-chuan.github.io/pastexam_supabase_google_login/
```

Redirect URLs：

```text
http://localhost:8000/
http://localhost:8000/admin.html
https://chou-chuan-chuan.github.io/pastexam_supabase_google_login/
https://chou-chuan-chuan.github.io/pastexam_supabase_google_login/admin.html
```

首頁與管理頁分別傳入固定、同 origin 的 return destination；任意外部 return-to 會被拒絕。

## 上傳歌曲

登入後選擇「上傳歌詞」，填入歌曲名稱、歌手、專輯、年份、語言、曲風、YouTube URL、既有標籤、備註與 PDF。YouTube 欄位會即時顯示解析出的 video ID 與安全 thumbnail；不接受 iframe HTML、`javascript:` 或非 YouTube domain。

一般使用者不能建立 tags，也不能送出 `approved` status。上傳永遠建立 pending song。Storage 成功但 row/tag 建立失敗時，前端會嘗試回復 row 與 PDF；若清理失敗會顯示明確訊息。

## 播放與同步閱讀

`song.html?id=SONG_ID` 只為該歌曲建立一個官方 YouTube player。IFrame API 提供事件、目前播放時間與 `seekTo()`；同步輪詢每 250 ms 使用二分搜尋，以 cue 原始時間找出 active cue。點擊歌詞可跳到該時間，並可選擇是否自動捲動。

沒有 cues 時播放器與 PDF 仍正常，歌詞區顯示「此歌曲尚未建立同步歌詞」。若影片是私人、刪除或禁止嵌入，顯示錯誤並保留安全的 YouTube 新分頁連結。

## LRC 匯入

管理員在「編輯與同步」可上傳 `.lrc` 或貼上文字。Parser 支援：

```text
[mm:ss]
[mm:ss.xx]
[mm:ss.xxx]
[offset:500]
[ar:Artist]
[ti:Title]
[al:Album]
```

一行多 timestamp 會展開成多筆 cue；metadata 與空行不會成為歌詞；錯誤行會列出，不會讓編輯器崩潰。系統不會從網路抓 LRC、歌詞或 YouTube captions。

## 手動同步歌詞

1. 貼上逐行歌詞並建立未標記行，或逐行新增。
2. 播放 YouTube，點選一行後按「標記目前時間」。
3. 可直接修改秒數／文字、上移、下移、刪除或按「試聽」seek。
4. 非輸入欄位聚焦時可用 Enter 標記、↑/↓ 選行、Ctrl/Cmd+S 儲存。
5. 修正空文字／負時間；重複時間允許並穩定排序，逆序會提醒並在儲存時排序。
6. 按「儲存」會呼叫原子替換 transaction RPC；任何 constraint 或權限錯誤會整批回滾。

## Tags 管理

管理員可建立、搜尋、改名、修改 slug 及刪除 tags。名稱會產生 Unicode-safe slug 建議；database 以唯一 name、case-insensitive name index 與唯一 slug 防重複。每列顯示使用歌曲數，刪除使用中的 tag 會先要求確認影響數量。

## 本機測試

```bash
python -m http.server 8000
```

開啟：

```text
http://localhost:8000/
http://localhost:8000/song.html?id=VALID_SONG_UUID
http://localhost:8000/admin.html
```

自動化與語法檢查：

```bash
npm test
node --check assets/auth.js
node --check assets/app.js
node --check assets/admin.js
node --check assets/song.js
node --check assets/youtube.js
node --check assets/youtube-player.js
node --check assets/lyrics-sync.js
node --check assets/lrc.js
node --check assets/catalog.js
git diff --check
```

PowerShell 若阻擋 `npm.ps1`，使用 `npm.cmd test`。

## GitHub Pages 部署

在有效 Supabase project 完成真實首頁／管理頁 OAuth、上傳、signed PDF、審核、RLS、YouTube 播放與同步測試後，才將 feature branch merge。然後在 GitHub Settings → Pages 選擇 `main` 與 `/(root)`。不要從未驗證的 feature branch 部署。

## 版權與內容限制

> 僅上傳你擁有權利、取得授權，或依法可使用的歌詞 PDF 與同步歌詞內容。

本網站不下載 YouTube 影片／音訊、不抓取 captions、不爬第三方歌詞網站、不規避地區／廣告／嵌入限制、不接受任意 iframe HTML，也不宣稱 YouTube 內容由本站託管。

### Version 1.013 stable-release scope

- `USER_HANDWRITING_REFINED` 保存完整 46 個已接受的現代平假名手寫結構。
- `懐`、`々`、`夕` 在 1.013 使用穩定來源字形；`気`／`付` 的既有混排對齊保留。

### Version 1.014 optical and Japanese-special refinement

- 全部 46 個平假名只做拓撲保持的 optical scale／translation；所有小平假名由 normalization 後的大字縮小。
- `懐` 使用原生 `懷` 上／左結構加原生 `衣` 下部；`々` 使用已連接缺口的專用中心線；`夕` 不變。

### Version 1.015 Japanese glyph optical alignment

- U+3059 `す` 只在既有 outer optical layer 增加水平字面寬度並重新置中；`USER_HANDWRITING_REFINED` 的筆畫與 point topology 不變。
- U+604B `恋`、U+54C0 `哀`、U+5967 `奧`、U+512A `優`、U+5BC4 `寄` 使用保留 source drawing 的 derived copies，逐字縮放與置中；原始 glyph 仍保留且 advance 不變。U+5965 `奥` 在 Version 1.015 尚未修改，Version 1.020 採用以瀏覽器 WOFF2 驗收的獨立 non-uniform optical derived copy。
- 目前沒有 `locl JAN`，上述 Han codepoint 在中文與日文共用 cmap；本版不擴張為大規模 regional-variant 系統。

### Version 1.016 け／う optical adjustment

- U+3051 `け` 只在 outer optical layer 調整為 `scale_x=1.06／scale_y=1.00` 並平移 `+28 x / -26 y`，權威手寫拓撲不變。
- U+3046 `う` 只以既有 optical center 調至 `scale_x=1.12／scale_y=1.08` 並向下平移 `20 units`，不重畫或替換 center-line。
- U+3053 `こ` 只在 outer optical layer 向右平移 `28 units`，尺寸與權威手寫拓撲不變。
- U+5909 `変` 沿用 shared-Han derived optical copy，保留原生 drawing 與 advance，等比縮小至 `0.80`、`dx +19.25`、`dy +35`，並在 derived outline 上以 `8 units` boundary embolden 補償縮小後的筆重。
- U+308F `わ` 依維護者本次提供的結構參考重寫為兩筆 project-local center-line，最終輪廓仍由現有 QuanFangwei variable-width handwriting engine 產生；不嵌入或描摹 raster 邊緣。小字 `ゎ` 由新版 `わ` 以 0.72 比例衍生後，再額外平移 `+14 x / -14 y`（視覺向右下）。
- 其餘 42 個大平假名與已驗收的 `す／恋／哀／奧／優／寄／懐／々` 均不修改。

### Version 1.017 Japanese stroke-weight harmonization

- 使用 16／20／24／32／48／72／96 px、4× supersampling 與固定 alpha threshold 比對官方辰宇落雁 Han reference 的 horizontal／vertical effective stroke weight 與 ink density。
- 新增 pressure-only normalization layer，只比例調整 `width`、`start_width`、`end_width`；大平假名 ×1.10、小平假名繼承 ×1.10、片假名 ×1.14、dakuten ×1.10、handakuten ×1.20、長音 `ー` ×1.10。
- 46 個 `USER_HANDWRITING_REFINED` points、stroke count、topology hash，以及現有 per-glyph optical scale/dx/dy 全部保持不變。`ゝ ゞ ヽ ヾ`、`々`、`・`、`〆` 與 source-derived Han 不加粗。
- Deterministic audit／verifier：`tools/font/audit_japanese_weight.py`、`tools/font/verify_japanese_weight.py`。人工 proof：`tools/font/proofs/quanfangwei-japanese-weight-before-after-proof.png`。

### Version 1.018 容 optical alignment

- U+5BB9 `容` 保留官方辰宇落雁來源 drawing，shared code point 只改映射到獨立 derived copy。
- Derived copy 使用 `scale_x=1.00`、`scale_y=1.00`、`dx=+19.45`、`dy=+35`；advance 872 不變。因 outline 平移，LSB／RSB 由來源的 85／126 改為 104／107。
- 不修改其他 Han，也不修改 `USER_HANDWRITING_REFINED` 46 平假名 topology。
- Proof：`tools/font/proofs/quanfangwei-yong-alignment-proof.png`；verifier：`python tools/font/verify_yong_alignment.py`。

### Version 1.020 奥 optical alignment

- U+5965 `奥` 保留官方辰宇落雁 source drawing，shared code point 映射到獨立 derived optical copy；原始 `uni5965` drawing 與 glyph-order prefix 不變。
- U+5967 `奧` 是主要視覺 reference：bounds `(122,-53,668,761)`、ink `546×814`、center `(395,354)`、advance 790、LSB／RSB 122／122。其他 Han sample 只作 secondary context。
- Derived copy 使用 non-uniform `scale_x=0.921976`、`scale_y=0.855348`、`dx=+9`、`dy=+34.5`，再套用 4-unit boundary embolden；advance 790。Final bounds 約 `(122.75,-53,668,760.75)`、ink `545.25×813.75`、center `(395.375,353.875)`，LSB／RSB 122／122，與 authoritative `奧` 的 `546×814`、center `(395,354)`、LSB／RSB 122／122 僅剩 TrueType rounding 差異。
- 不修改其他 Han、平假名、片假名或 stroke-weight layer。瀏覽器正式 WOFF2 proof `tools/font/oku-browser-proof.html` 是視覺驗收依據；Pillow PNG 僅作診斷。Verifier：`python tools/font/verify_oku_optical_alignment.py`。

### Version 1.023 focused Japanese/CJK refinements

- `ゃゅょ`／`ャュョ` 保留原有 0.72 scale 與筆畫 topology，只在 scale 後套用六字專用 translation，將 ink 移向各自 960-unit cell 的左下光學位置。
- `やゆよ`／`ヤユヨ` 的來源輪廓不變；非 yōon 小假名 `ぁぃぅぇぉっゎゕゖ／ァィゥェォッヮヵヶ` 的大小、位置、metrics 與 outline 不變。
- 這是字型輪廓在自身 glyph cell 內的定位，不是 ligature、negative advance、pair-specific kerning 或 CSS／JavaScript workaround；未使用外部日文字型 outline。
- Proof：`tools/font/proofs/quanfangwei-yoon-position-proof.png`、`quanfangwei-yoon-cell-diagnostic.png`、`quanfangwei-yoon-before-after-proof.png`；verifier：`python tools/font/verify_yoon_position.py`。
- 同版另有獨立授權的 `お` source-topology revision：維護者手寫 reference 取代舊 8-branch source，`ぉ` 由新 source 以普通小假名路徑重建，不進入 `YOON_SMALL_KANA_OFFSETS`。Proof：`tools/font/proofs/quanfangwei-hiragana-o-proof.png`；verifier：`python tools/font/verify_hiragana_o.py`。
- `壁`、`堅` 另各自使用 scale 1.00、dx 0 的 source-preserving optical copy；Version 1.024 再把 dy 調至 +97／+55，只修正混合 CJK 行文字中過低的位置。source glyph 仍完整保留，未改輪廓 topology、advance、全域 baseline 或 line metrics。Proof：`tools/font/proofs/quanfangwei-cjk-vertical-alignment-proof.png`；verifier：`python tools/font/verify_cjk_vertical_alignment.py`。

### Version 1.024 focused repair

- `お／あ／い／う／さ／き／と／り` 以 `maintainer_photo_sources.py` 保存原圖座標的人工筆畫採樣，單一等比例縮放到字格，保留原字比例、間距、交叉與彎折。八字均採 identity optical transform，最終 outline 經既有筆觸 renderer 生成。
- `ぉ` 從新版 normalized `お` 以 0.72 scale／shared `(0,-12)` 重建，仍不使用 yōon offset。
- `す` 保留既有兩筆 points 與 optical transform，只將 crossbar end `27 → 32`、main tail `22 → 33`，避免局部過細又不使全字過粗；大平假名共同 ×1.10 weight layer 未改。`ず` 共用新版 `す` 與原 dakuten component placement。
- `う` 採 `[4,15]` 兩筆 source，保留原圖窄長比例，取消舊 x/y 不同比例光學拉伸；`ぅ` 走一般 0.72 scale／shared `(0,-12)`；`ゔ` 共用新版 base 與原 `uni3099`，bounds-derived dakuten x=618、y=-125。
- `あ／い／さ／き／と／り` 直接以新維護者 reference sheets 的黑色外框作幾何依據，量測外框後建立乾淨 center-lines，再由 renderer 套用專案筆觸。`あ／い／さ／き／と／り` 分別為 3／2／3／4／2／2 strokes，皆使用 identity optical transform；新版 `き` 明確取代 Version 1.021。`ぁ／ぃ` 是普通小假名衍生，`ざ／ぎ／ど` 共用原 dakuten，`きゃ／きゅ／きょ`、`ぎゃ／ぎゅ／ぎょ`、`りゃ／りゅ／りょ` 保留兩個獨立 full-width Unicode cells。
- `壁／堅` 保留原 drawing、advance 與 x placement，只將 dy `+45／+35 → +97／+55`；final bounds `(90,-15,796,849)`／`(84,-15,742,764)`，bottom 對齊。沒有全域 CJK baseline／line metrics 變更。
- 原圖忠實度 proof：`tools/font/proofs/quanfangwei-handwriting-fidelity-proof.png` 並排原圖、前次 PR、新 TTF 與疊圖，僅使用等比例對齊。Ink overlap 是輪廓診斷而非主觀相似度；`verify_handwriting_fidelity.py` 比較八個 base／八個衍生字以外的所有 outlines 和 metrics。
- 其他 proof：`quanfangwei-hiragana-o-proof.png`、`quanfangwei-hiragana-su-proof.png`、`quanfangwei-hiragana-u-proof.png`、`quanfangwei-hiragana-maintainer-batch-proof.png`、`quanfangwei-cjk-vertical-alignment-proof.png`，位於 `tools/font/proofs/`。
