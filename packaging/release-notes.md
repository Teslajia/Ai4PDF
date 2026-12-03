## Ai4PDF v1.1.7 · PDF_AI助手

- **根号和复杂行内公式：** 结合字体编码、根号横线和正文基线，修复 `1/√2`、跨行根号、连续分式和大型括号附近的错误切分，保留分式中的嵌套上下标。独立矩阵、分段公式及其符号不再产生零碎译文块。
- **整篇阅读完整性：** 图片识别遵循 PDF 的实际裁剪范围，避免图片隐藏区域覆盖图注；长表格标题与表格保持关联，附录的重复页眉也正确排除。
- **兼容已有资料：** 通用规则不依赖论文名称或页码。重新打开文章刷新识别缓存；原始 PDF、旧译文、批注和手动调整保留。只有识别内容或切分改变的段落需要重译。

从「设置 → 软件更新」升级，或覆盖安装。手动调整过的页面继续保留原设置，需要采用新识别时可恢复自动切分。详见 [v1.1.7 Release](https://github.com/Teslajia/Ai4PDF/releases/tag/v1.1.7)。

逐页检查了 Deep Complex Networks 的 19 页，并对照另外八篇不同排版论文验证；代码不包含特定论文、页码或段落编号例外。

### 更新和数据兼容

运行 `Ai4PDF-1.1.7-windows-x64-setup.exe` 覆盖安装，或使用设置中的软件更新。沿用现有文档库和设置，无需卸载或重新导入。识别缓存会自动刷新；只有识别内容或切分改变的段落需要重新翻译。旧译文记录不会删除，也不会错误套用到新段落。手动编辑过的页面保持原设置，需要新识别时，在「调整切分」中恢复自动并保存。未勾选记住的 API Key 重启后需重新输入。

提供安装包、便携版、SHA256 清单、对应应用及 PyMuPDF/MuPDF 源码和第三方许可，沿用 AGPL-3.0。安装包尚未代码签名。

## What's new in v1.1.7

- **Radicals and inline math:** font encodings, radical rules and text baselines keep `1/√2`, wrapped radicals, chained fractions and large brackets with their prose. Nested scripts in fractions are preserved; display matrices and cases no longer create fragmentary translation blocks.
- **Complete reading flow:** image regions respect actual PDF clipping, preserving captions previously covered by invisible image areas. Long table captions stay associated with their tables, and repeated appendix headers are excluded.
- **Existing data preserved:** general rules contain no paper-name or page-number exceptions. Reopening refreshes recognition caches while retaining original PDFs, translations, annotations and manual layouts. Only paragraphs with changed content recognition or grouping need retranslation.

Update through Settings → Software update or install over the existing version. Manually edited pages keep their settings; restore automatic layout to apply new recognition there. See the [v1.1.7 release](https://github.com/Teslajia/Ai4PDF/releases/tag/v1.1.7).

## v1.1.7 更新

- **根號與複雜行內公式：** 結合字型編碼、根號橫線和正文基線，修復 `1/√2`、跨行根號、連續分式及大型括號附近的錯誤切分，保留分式中的巢狀上下標。獨立矩陣與分段公式不再產生零碎譯文區塊。
- **整篇閱讀完整性：** 圖片識別遵循 PDF 的實際裁切範圍，避免隱藏區域遮蓋圖說；長表格標題與表格保持關聯，附錄重複頁首也正確排除。
- **相容既有資料：** 通用規則不依賴論文名稱或頁碼。重新開啟文章會刷新識別快取，保留原始 PDF、舊譯文、註解與手動調整。只有識別內容或切分改變的段落需要重譯。

從設定檢查更新或覆蓋安裝。手動調整的頁面仍保留原設定，需要新識別時可恢復自動切分。詳見 [v1.1.7 Release](https://github.com/Teslajia/Ai4PDF/releases/tag/v1.1.7)。

## v1.1.7 の更新

- **根号と複雑な行内数式：** フォントの符号化、根号の横線、本文のベースラインを利用し、`1/√2`、改行された根号、連続する分数、大きな括弧による誤分割を修正しました。分数内の添字も保持し、独立した行列や場合分けが翻訳断片になることを防ぎます。
- **本文と図表の保持：** PDF の実際のクリッピングを反映し、画像の非表示領域に重なる図の説明を保持します。長い表の説明と表を関連付け、付録の繰り返しヘッダーも除外します。
- **既存データとの互換性：** 論文名やページ番号に依存しない共通ルールです。文書を開き直すと認識キャッシュが更新され、元 PDF、保存済み翻訳、注釈、手動レイアウトは保持されます。認識内容や分割が変わった段落だけ再翻訳してください。

設定から更新するか上書きインストールしてください。手動調整したページで新しい認識を使う場合は自動分割に戻してください。[v1.1.7 Release](https://github.com/Teslajia/Ai4PDF/releases/tag/v1.1.7) を参照してください。

## v1.1.7 업데이트

- **근호와 복잡한 인라인 수식:** 글꼴 인코딩, 근호의 가로선, 본문 기준선을 이용해 `1/√2`, 줄이 바뀐 근호, 연속 분수, 큰 괄호 주변의 잘못된 분할을 수정했습니다. 분수 안의 중첩 첨자를 유지하며 독립 행렬과 경우별 수식이 번역 조각으로 나뉘지 않도록 개선했습니다.
- **본문과 그림 설명 보존:** PDF의 실제 클리핑 범위를 반영해 이미지의 숨겨진 영역 때문에 그림 설명이 누락되는 문제를 수정했습니다. 긴 표 설명을 표와 연결하고 부록의 반복 머리글을 제외합니다.
- **기존 자료 호환:** 논문명이나 페이지 번호에 의존하지 않는 공통 규칙입니다. 문서를 다시 열면 인식 캐시가 갱신되며 원본 PDF, 번역, 주석, 수동 분할은 보존됩니다. 인식 내용이나 구성이 바뀐 문단만 다시 번역하면 됩니다.

설정에서 업데이트하거나 덮어 설치하세요. 수동 조정한 페이지에 새 인식을 적용하려면 자동 분할로 복원하세요. [v1.1.7 Release](https://github.com/Teslajia/Ai4PDF/releases/tag/v1.1.7)를 참고하세요.
