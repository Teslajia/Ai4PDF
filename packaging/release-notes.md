## Ai4PDF v1.1.6 · PDF_AI助手

修复正文在分数上标（例如 `V^{-1/2}`）处被错误拆成两段的问题。此前，页内的短文本可能触发分栏推断，导致横跨整行的正文与其小字号分母被分配到不同栏。

现在按横跨栏间的正文行自身范围和基线归入行内小字号符号，同时保留真正的双栏及相邻段落边界。采用通用几何规则，不包含针对特定论文、页码或段落编号的例外。已覆盖不同字号、行外符号、双栏隔离及旧缓存和手动调整兼容性验证，并对比九篇历史文档。

### 更新和数据兼容

在「设置 → 软件更新」升级，或退出旧版后运行 `Ai4PDF-1.1.6-windows-x64-setup.exe` 覆盖安装。沿用现有文档库、浏览器和访问地址，无需卸载或重新导入。

重新打开文章会刷新派生识别缓存；原始 PDF、旧译文、批注、手动调整和已保存的设置保留。**只有切分改变的段落需要重新翻译**，其他译文继续复用。旧译文记录不删除，也不会将两段不完整译文拼接为新译文。手动编辑过的页面保持原设置；若希望应用自动切分，可在「调整切分」中恢复自动并保存。未勾选记住的 API Key 重启后需重新输入。

提供安装包、便携版、SHA256 清单、对应应用及 PyMuPDF/MuPDF 源码和第三方许可，沿用 AGPL-3.0。安装包尚未代码签名。

## What's new in v1.1.6

- **Fix paragraph splits at fractional exponents:** full-width prose lines now associate small inline symbols using their own bounds and baseline. A denominator in `V^{-1/2}` no longer gets assigned to another column and splits the paragraph. Actual neighboring columns and paragraphs remain separate.
- **Preserve existing data:** reopening a document refreshes recognition caches while retaining original PDFs, saved translations, annotations and manual layouts. Only paragraphs whose grouping changed need retranslation; other translations remain reusable.

Update through Settings → Software update or install over your existing version. The fix uses general geometry rules, without paper-name or page-number exceptions. See the [v1.1.6 release](https://github.com/Teslajia/Ai4PDF/releases/tag/v1.1.6).

## v1.1.6 更新

- **修復分數上標處的錯誤切分：** 橫跨欄間的正文行按自身範圍與基線歸入行內小字號符號，避免 `V^{-1/2}` 的分母被當作另一欄，將完整段落拆成兩段。真正的左右欄與相鄰段落繼續保持獨立。
- **保留既有資料：** 重新開啟文章會刷新識別快取，保留原始 PDF、舊譯文、註解及手動調整。只有切分改變的段落需要重譯，其餘譯文繼續使用。

從設定檢查更新，或覆蓋安裝。修復採用通用幾何規則，沒有針對論文名稱或頁碼的例外。詳見 [v1.1.6 Release](https://github.com/Teslajia/Ai4PDF/releases/tag/v1.1.6)。

## v1.1.6 の更新

- **分数指数による段落分割を修正：** 段組みをまたぐ本文行では、その行の範囲とベースラインから小さな数式文字の所属を判定します。`V^{-1/2}` の分母が別の段に割り当てられ、本文が分断される問題を修正しました。実際に異なる段や隣接する段落は分けたままにします。
- **既存データを保持：** 文書を開き直すと認識キャッシュが更新されます。元 PDF、保存済み翻訳、注釈、手動レイアウトは保持します。分割が変わった段落だけを再翻訳し、その他の翻訳はそのまま利用できます。

設定から更新するか、上書きインストールしてください。論文名やページ番号に依存しない汎用的な幾何ルールです。[v1.1.6 Release](https://github.com/Teslajia/Ai4PDF/releases/tag/v1.1.6) を参照してください。

## v1.1.6 업데이트

- **분수 지수에서 문단이 나뉘는 문제 수정:** 단 사이를 가로지르는 본문 행은 자체 범위와 기준선을 이용해 작은 인라인 수식 문자를 연결합니다. `V^{-1/2}`의 분모가 다른 단으로 분류되어 문단이 둘로 나뉘던 문제를 수정했습니다. 실제로 다른 단이나 인접 문단은 계속 분리됩니다.
- **기존 자료 유지:** 문서를 다시 열면 인식 캐시가 갱신되며 원본 PDF, 저장된 번역, 주석, 수동 분할은 유지됩니다. 구성이 바뀐 문단만 다시 번역하면 되며, 나머지 번역은 그대로 사용할 수 있습니다.

설정에서 업데이트하거나 기존 버전에 덮어 설치하세요. 특정 논문명이나 페이지 번호에 의존하지 않는 일반적인 기하 규칙을 사용합니다. [v1.1.6 Release](https://github.com/Teslajia/Ai4PDF/releases/tag/v1.1.6)를 참고하세요.
