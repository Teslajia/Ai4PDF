## Ai4PDF v1.1.8 · PDF_AI助手

- **集合公式切分：** 修复行内集合、求值范围和多层上下标被拆成多个译文块的问题。同一行中紧邻的数学片段按字形和基线重新归并，避免页内表格产生的分栏判断截断上方正文。
- **上下标与段落完整性：** 同一符号的上、下标分别聚合，避免交错读取和重复上标；保留训练、测试等正文段落边界，以及以 `i.e.` / `e.g.` 引出的公式说明。未知数学字形继续使用原有公式显示方式。
- **兼容已有资料：** 已对比 10 篇论文，不按论文名称或页码设置例外。重新打开文章刷新识别缓存，原始 PDF、旧译文、批注和手动调整保留。仅识别内容或切分改变的段落需要重译。

从「设置 → 软件更新」升级，或覆盖安装。手动调整过的页面保留原设置，需要采用新识别时可恢复自动切分。详见 [v1.1.8 Release](https://github.com/Teslajia/Ai4PDF/releases/tag/v1.1.8)。

### 更新和数据兼容

在「设置 → 软件更新」升级，或退出旧版后运行 `Ai4PDF-1.1.8-windows-x64-setup.exe` 覆盖安装。沿用现有文档库、浏览器和访问地址，无需卸载或重新导入。

重新打开文章刷新派生识别缓存；原始 PDF、旧译文、批注、手动调整和已保存设置保留。**只有识别内容或切分改变的段落需要重新翻译**，其他译文继续复用。旧译文记录不删除，也不会将不完整的旧译文直接拼接为新译文。手动编辑页面保持原设置，若希望应用新规则，可在「调整切分」中恢复自动并保存。未勾选记住的 API Key 重启后需重新输入。

提供安装包、便携版、SHA256 清单、对应应用及 PyMuPDF/MuPDF 源码和第三方许可，沿用 AGPL-3.0。安装包尚未代码签名。

## What's new in v1.1.8

- **Indexed sets stay together:** tightly adjacent inline math fragments now use glyph and baseline evidence to avoid splits caused by a column boundary inferred from a table elsewhere on the page.
- **Complete scripts and paragraphs:** superscripts and subscripts on the same symbol are grouped separately, preventing interleaved or duplicated exponents. Original prose paragraph boundaries and formula explanations introduced by `i.e.` / `e.g.` are retained. Unsupported glyphs keep the existing equation fallback.
- **Existing data preserved:** compared against 10 papers using general rules, without paper-name or page-number exceptions. Reopening refreshes recognition caches while retaining PDFs, saved translations, annotations and manual layouts. Only paragraphs with changed recognition or grouping need retranslation.

Update through Settings → Software update or install over the existing version. Restore automatic layout on manually edited pages only when you want the new recognition there. See the [v1.1.8 release](https://github.com/Teslajia/Ai4PDF/releases/tag/v1.1.8).

## v1.1.8 更新

- **集合公式切分：** 修復行內集合與多層上下標被拆成多個譯文區塊的問題。緊鄰的數學片段依字形與基線重新歸併，避免頁內表格造成的分欄判斷截斷正文。
- **上下標與段落完整性：** 同一符號的上、下標分別聚合，避免交錯讀取與重複上標；保留正文段落邊界及 `i.e.` / `e.g.` 引出的公式說明。未知數學字形沿用原有公式顯示方式。
- **相容既有資料：** 已比對 10 篇論文，沒有論文名稱或頁碼特例。重新開啟文章會刷新識別快取，保留 PDF、舊譯文、註解與手動調整。只有識別內容或切分改變的段落需要重譯。

從設定檢查更新或覆蓋安裝。手動調整的頁面維持原設定，需要新識別時可恢復自動切分。詳見 [v1.1.8 Release](https://github.com/Teslajia/Ai4PDF/releases/tag/v1.1.8)。

## v1.1.8 の更新

- **集合の数式を分断しない：** 隣接する行内数式を字形とベースラインから結合し、同じページにある表から推定した段組み境界によって本文中の集合が分割される問題を修正しました。
- **添字と段落を保持：** 同じ記号の上付き・下付き文字を別々にまとめ、文字の交錯や指数の重複を防ぎます。本文の段落境界と `i.e.` / `e.g.` に続く数式説明も保持します。未対応の字形では従来の数式表示を使用します。
- **既存データとの互換性：** 論文名やページ番号に依存しないルールを 10 本の論文で比較しました。文書を開き直すと認識キャッシュが更新され、PDF、保存済み翻訳、注釈、手動レイアウトは保持されます。認識や分割が変わった段落だけ再翻訳してください。

設定から更新するか上書きインストールしてください。手動調整したページに新しい認識を適用する場合は自動分割に戻してください。[v1.1.8 Release](https://github.com/Teslajia/Ai4PDF/releases/tag/v1.1.8) を参照してください。

## v1.1.8 업데이트

- **집합 수식 분할 수정:** 인접한 인라인 수식을 글리프와 기준선으로 연결하여 같은 페이지의 표에서 추정한 단 경계가 본문의 집합 수식을 나누는 문제를 수정했습니다.
- **첨자와 문단 보존:** 같은 기호의 위첨자와 아래첨자를 각각 묶어 글자가 섞이거나 지수가 중복되는 문제를 방지합니다. 본문 문단 경계와 `i.e.` / `e.g.` 뒤의 수식 설명을 보존하며, 지원하지 않는 글리프는 기존 수식 표시 방식을 유지합니다.
- **기존 자료 호환:** 특정 논문명이나 페이지 번호에 의존하지 않는 규칙을 10편의 논문과 비교했습니다. 문서를 다시 열면 인식 캐시가 갱신되며 PDF, 번역, 주석, 수동 분할은 유지됩니다. 인식 내용이나 구성이 바뀐 문단만 다시 번역하세요.

설정에서 업데이트하거나 덮어 설치하세요. 수동 조정한 페이지에 새 인식을 적용하려면 자동 분할로 복원하세요. [v1.1.8 Release](https://github.com/Teslajia/Ai4PDF/releases/tag/v1.1.8)를 참고하세요.
