## Ai4PDF v1.1.3 · PDF_AI助手

### 修复内容

- 重建被 PDF 文字层拆散的行内分式、连续上下标及帽符号。例如 `M ∈ R^{H/s × W/s × C}` 保持在完整正文段落内，避免分别翻译 `H`、`s × W` 等碎片。
- 分开章节标题与正文，保留跨行标题和标题层级；双栏文字保持各自的阅读顺序。
- 重建公式使用占位符保护，翻译后原样还原。遗漏、重复公式时提示重试，不覆盖已保存的译文。
- 修复斜体 `et al.` 的公式误判，以及独立公式帽符号被单独翻译的问题。
- 同步五种语言 README，左上角显示完整版本号 **V1.1.3**。

### 安装升级与已有文章

在「设置 → 软件更新」检查更新，或退出旧版后运行 `Ai4PDF-1.1.3-windows-x64-setup.exe` 覆盖安装，无需卸载。继续使用原文档库、浏览器与访问地址，可保留文档、译文、批注及已保存设置。

**重新打开文章后，切分改变的段落需要重新翻译，页面会显示提示。** 未改变的译文继续复用；旧译文不删除，旧译文批注可在批注列表查看。手动编辑过的页面保持原设置；如需采用新识别，请在「调整切分」中恢复自动并保存。未勾选记住的 API Key 重启后需重新输入。

识别基于 PDF 文字层和几何信息，不保证处理所有复杂公式；仍可手动修正。安装包尚未代码签名，提供 SHA256 校验、应用及对应 PyMuPDF/MuPDF 源码和第三方许可，沿用 AGPL-3.0。

## What's new in v1.1.3

- **Complex inline math:** use glyph positions and fraction bars to reunite detached numerators, denominators, compound scripts and accents with their body text. Expressions such as `M ∈ R^{H/s × W/s × C}` stay in one paragraph.
- **Headings and prose:** separate section headings from body text, retain wrapped headings, and show heading hierarchy in translations without crossing body columns.
- **Protected formulas:** restored formulas are replaced with placeholders during translation and reinstated afterward. Missing or duplicated formulas cause an explicit error instead of saving an incomplete translation. Italic `et al.` and detached display-equation accents no longer become spurious math/prose.

Reopen the document after updating. **Paragraphs whose segmentation changes need translating again** and display a notice; unchanged translations are reused. Original PDFs, saved translations, annotations and manual layouts remain stored. Notes on older translations remain available in the annotation list. Manually edited pages keep their layout; restore automatic segmentation in the layout editor to apply the new recognition. See the [v1.1.3 release](https://github.com/Teslajia/Ai4PDF/releases/tag/v1.1.3).

## v1.1.3 更新

- **複雜行內公式：** 結合字元位置與分數線，將分散的分子、分母、連續上下標及帽符號歸回所屬正文行，例如 `M ∈ R^{H/s × W/s × C}` 不再拆成多個待譯段落。
- **標題與正文：** 分開混在同一文字區塊的章節標題與正文，保留跨行標題，並在譯文呈現標題層級；雙欄正文維持各自順序。
- **公式保護：** 翻譯時以占位符保護重建公式，完成後還原；模型遺漏或重複公式時明確提示，不儲存殘缺結果。避免將斜體 `et al.` 或獨立公式的帽符號誤作待譯文字。

更新後重新開啟文章即可刷新識別。**切分改變的段落需要重新翻譯**，頁面會顯示提示；未改變的譯文繼續使用。原始 PDF、舊譯文、註解與手動切分保留，舊譯文註解仍可在註解清單查看。手動編輯過的頁面維持原設定；如需套用新識別，可在切分編輯器恢復自動並儲存。詳見 [v1.1.3 Release](https://github.com/Teslajia/Ai4PDF/releases/tag/v1.1.3)。

## v1.1.3 の更新

- **複雑なインライン数式：** 文字位置と分数線から、分離した分子・分母・連続する添字・アクセントを本文の行に戻します。`M ∈ R^{H/s × W/s × C}` のような式が複数の翻訳段落に分かれる問題を改善しました。
- **見出しと本文：** 同じテキストブロック内の節見出しを本文から分離し、折り返された見出しと見出しの階層を保持します。段組みの本文を混ぜません。
- **数式の保護：** 復元した数式は翻訳中にプレースホルダーで保護し、完了後に元へ戻します。欠落や重複があればエラーを表示し、不完全な翻訳を保存しません。斜体の `et al.` や独立数式のアクセントの誤認識も修正しました。

更新後に文書を開き直してください。**分割が変わった段落には再翻訳が必要**で、画面に案内を表示します。変更のない翻訳は再利用します。元 PDF、既存の翻訳・注釈・手動レイアウトは保持し、旧訳文の注釈は注釈一覧で確認できます。手動編集したページに新しい認識を適用するには、分割編集画面で自動分割に戻して保存してください。[v1.1.3 Release](https://github.com/Teslajia/Ai4PDF/releases/tag/v1.1.3) を参照してください。

## v1.1.3 업데이트

- **복잡한 인라인 수식:** 문자 위치와 분수선을 이용해 분리된 분자·분모·연속 첨자·악센트를 원래 본문 줄로 복원합니다. `M ∈ R^{H/s × W/s × C}` 같은 수식이 여러 번역 문단으로 나뉘는 문제를 개선했습니다.
- **제목과 본문:** 같은 텍스트 블록에 섞인 절 제목을 본문에서 분리하고, 여러 줄 제목과 제목 계층을 유지합니다. 서로 다른 단의 본문은 섞지 않습니다.
- **수식 보호:** 복원한 수식은 번역 중 자리표시자로 보호하고 번역 후 되돌립니다. 모델이 수식을 누락하거나 중복하면 오류를 알리고 불완전한 결과를 저장하지 않습니다. 기울임꼴 `et al.`과 독립 수식 악센트의 오인식도 수정했습니다.

업데이트 후 문서를 다시 여세요. **분할이 바뀐 문단은 다시 번역해야 하며** 화면에 안내가 표시됩니다. 바뀌지 않은 번역은 재사용합니다. 원본 PDF, 기존 번역·주석·수동 레이아웃은 유지하고, 이전 번역의 주석은 주석 목록에서 확인할 수 있습니다. 수동 편집 페이지에 새 인식을 적용하려면 분할 편집 화면에서 자동 분할로 복원한 뒤 저장하세요. [v1.1.3 Release](https://github.com/Teslajia/Ai4PDF/releases/tag/v1.1.3)를 참고하세요.
