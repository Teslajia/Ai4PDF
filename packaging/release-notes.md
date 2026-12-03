## Ai4PDF v1.1.4 · PDF_AI助手

改善异常字体边界下的公式识别，重点避免独立公式括号、上下标及运算符碎片变成乱码或空白译文块。公式在纯译文中按实际字形范围裁剪，多行公式与编号一起显示。

修复采用通用基线和字形边界规则，不包含文章名称、固定页码或段落编号的例外。除生成用例外，还使用此前反馈问题的多篇论文验证了单栏、双栏、复杂分式、页眉及已保存数据的兼容性。

### 更新和数据兼容

在「设置 → 软件更新」升级，或退出旧版后运行 `Ai4PDF-1.1.4-windows-x64-setup.exe` 覆盖安装。沿用现有文档库、浏览器和访问地址，无需卸载或重新导入。

重新打开文章会刷新派生识别和显示缓存；原 PDF、保存的译文、批注和手动切分保留。未改变的正文译文继续复用；如果某段提示重译，只需处理该段。手动改写文字和明确设置的“不翻译”仍优先保留。未勾选记住的 API Key 重启后需重新输入。

复杂 PDF 仍可能需要手动调整。安装包尚未代码签名，提供 SHA256 清单、对应应用及 PyMuPDF/MuPDF 源码和第三方许可，沿用 AGPL-3.0。

## What's new in v1.1.4

- **General formula recognition:** compare text baselines to distinguish inline symbols from display equations. Oversized font bounds no longer turn equation brackets and scripts into garbled or empty translation cards. Detached math-operator labels require nearby equation evidence; font choice alone does not exclude ordinary prose.
- **Translation-only formulas:** use actual glyph bounds to reduce adjacent prose in equation crops, and keep multiline equations with their numbers.
- **Existing data:** retain original PDFs, saved translations, annotations and manual layouts while refreshing derived recognition/display caches. Unchanged prose translations are reused; retry only paragraphs explicitly marked for retranslation.

Update through Settings → Software update, then reopen the document. The fix uses general font and geometry rules, without paper-name, page-number or paragraph-ID exceptions. See the [v1.1.4 release](https://github.com/Teslajia/Ai4PDF/releases/tag/v1.1.4).

## v1.1.4 更新

- **通用公式識別修復：** 以文字基線區分行內符號與獨立公式，避免異常偏大的字型邊界將公式括號、上下標誤作鄰近正文，產生亂碼或空白譯文區塊。運算符碎片還需符合鄰近公式的條件，不僅憑字型排除普通文字。
- **純譯文公式顯示：** 按實際字形邊界裁剪公式，減少夾入相鄰正文；多行公式與編號維持在同一區域。
- **相容既有資料：** 保留原始 PDF、舊譯文、註解與手動切分，只刷新衍生識別及顯示快取。未改變的正文譯文繼續使用；若某段提示需重譯，只需處理該段。

從設定檢查更新後，重新開啟文章即可套用。修復採用通用字型及幾何規則，沒有文章名稱、頁碼或特定段落編號的例外。詳見 [v1.1.4 Release](https://github.com/Teslajia/Ai4PDF/releases/tag/v1.1.4)。

## v1.1.4 の更新

- **汎用的な数式認識の修正：** 文字のベースラインから本文内の記号と独立数式を区別します。フォントの境界が過大な場合に括弧や添字を隣の本文と誤認し、文字化けや空の翻訳カードが生じる問題を修正しました。演算子の断片も近くの数式による裏付けが必要で、フォントだけで本文を除外しません。
- **翻訳のみ表示：** 実際の字形範囲で数式を切り出し、隣の本文の混入を抑えます。複数行の数式と番号を同じ領域に保ちます。
- **既存データとの互換性：** 元 PDF、翻訳、注釈、手動レイアウトを保持し、認識・表示用キャッシュを更新します。変わらない本文の翻訳は再利用し、再翻訳の案内が出た段落だけを処理してください。

設定から更新した後、文書を開き直してください。論文名・ページ番号・特定の段落 ID に依存しない汎用ルールです。[v1.1.4 Release](https://github.com/Teslajia/Ai4PDF/releases/tag/v1.1.4) を参照してください。

## v1.1.4 업데이트

- **일반적인 수식 인식 개선:** 문자 기준선으로 인라인 기호와 독립 수식을 구분합니다. 글꼴 경계가 지나치게 클 때 괄호·첨자가 주변 본문으로 잘못 분류되어 깨진 문자나 빈 번역 카드가 생기는 문제를 수정했습니다. 연산자 조각도 인접한 수식의 근거가 필요하며, 글꼴만으로 일반 본문을 제외하지 않습니다.
- **번역만 보기의 수식:** 실제 글자 경계로 수식을 잘라 인접 본문이 섞이는 현상을 줄이고, 여러 줄 수식과 번호를 같은 영역에 표시합니다.
- **기존 자료와의 호환성:** 원본 PDF, 번역, 주석, 수동 분할을 유지하고 인식·표시 캐시를 갱신합니다. 바뀌지 않은 본문 번역은 재사용하며, 재번역 안내가 표시된 문단만 다시 번역하세요.

설정에서 업데이트한 뒤 문서를 다시 여세요. 특정 논문명·페이지·문단 ID에 의존하지 않는 일반적인 규칙입니다. [v1.1.4 Release](https://github.com/Teslajia/Ai4PDF/releases/tag/v1.1.4)를 참고하세요.
