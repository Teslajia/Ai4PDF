## Ai4PDF v1.1.5 · PDF_AI助手

修复“翻译未完整保留公式”的一类误报：相邻公式的占位符连在一起时，旧版即使收到完整的公式占位符，也会判定失败。

现在使用完整的占位符编号进行校验，支持相邻公式、两位数编号、紧贴正文的公式，以及模型添加的 Markdown 下划线转义和公式／代码包装。真正遗漏、重复或改动公式编号时仍明确报错，不保存不完整结果。修复采用通用协议规则，不包含针对特定论文的例外。

### 更新和数据兼容

在「设置 → 软件更新」升级，或退出旧版后运行 `Ai4PDF-1.1.5-windows-x64-setup.exe` 覆盖安装。沿用现有文档库、浏览器和访问地址，无需卸载或重新导入。

原始 PDF、保存的译文、批注、手动切分及已保存的设置保留。本次不修改识别规则、段落编号或翻译缓存；升级后只需点击失败段落的「翻译此段」，无需重译整篇文章，也无需因这个误报更换模型。未勾选记住的 API Key 重启后需重新输入。

提供安装包、便携版、SHA256 清单、对应应用及 PyMuPDF/MuPDF 源码和第三方许可，沿用 AGPL-3.0。安装包尚未代码签名。

## What's new in v1.1.5

- **Fix false formula-validation failures:** adjacent inline formulas, formulas touching prose and two-digit formula IDs now restore correctly, even when their placeholders are joined together.
- **Handle model formatting:** accept Markdown-escaped underscores and math/code wrappers around placeholders, while still rejecting missing, duplicated or altered formula IDs.
- **Preserve existing data:** PDF recognition, paragraph IDs, saved translations, annotations and manual layouts are unchanged. After updating, retry only the failed paragraphs; no full-document retranslation or model switch is needed for this false alarm.

Update through Settings → Software update or install over your existing version. See the [v1.1.5 release](https://github.com/Teslajia/Ai4PDF/releases/tag/v1.1.5).

## v1.1.5 更新

- **修復公式檢查誤報：** 相鄰行內公式、緊貼文字的公式及兩位數公式編號皆可正確還原，不再因佔位符相連而誤報公式未完整保留。
- **相容模型格式：** 支援佔位符中的 Markdown 底線跳脫及公式／程式碼包裝；真正遺漏、重複或變更公式編號時，仍拒絕儲存不完整譯文。
- **保留既有資料：** 不變更 PDF 識別、段落編號、已存譯文、註解與手動切分。更新後僅需重試先前失敗的段落，無需重譯全文，也無需因這個誤報更換模型。

從設定檢查更新，或覆蓋安裝。詳見 [v1.1.5 Release](https://github.com/Teslajia/Ai4PDF/releases/tag/v1.1.5)。

## v1.1.5 の更新

- **数式検証の誤判定を修正：** 隣接するインライン数式、本文と接する数式、2 桁の数式 ID を正しく復元します。プレースホルダーが連続していても、数式の欠落と誤判定しません。
- **モデルの書式に対応：** プレースホルダー内の Markdown エスケープや数式・コードの囲みに対応します。数式 ID の欠落・重複・変更は引き続き検出し、不完全な翻訳の保存を防ぎます。
- **既存データを保持：** PDF 認識、段落 ID、保存済み翻訳、注釈、手動レイアウトは変更しません。更新後は失敗した段落だけを再翻訳してください。この誤判定のために全文を再翻訳したり、モデルを変えたりする必要はありません。

設定のソフトウェア更新、または上書きインストールで更新できます。[v1.1.5 Release](https://github.com/Teslajia/Ai4PDF/releases/tag/v1.1.5) を参照してください。

## v1.1.5 업데이트

- **수식 검증의 잘못된 오류 수정:** 서로 붙어 있는 인라인 수식, 본문과 맞닿은 수식, 두 자리 수식 ID를 올바르게 복원합니다. 자리표시자가 연속되어도 수식 누락으로 잘못 판단하지 않습니다.
- **모델의 서식 처리:** 자리표시자의 Markdown 밑줄 이스케이프와 수식·코드 감싸기를 지원합니다. 실제 수식 ID의 누락·중복·변경은 계속 검출하여 불완전한 번역이 저장되지 않도록 합니다.
- **기존 자료 유지:** PDF 인식, 문단 ID, 저장된 번역, 주석, 수동 분할은 변경하지 않습니다. 업데이트 후 실패한 문단만 다시 번역하면 됩니다. 이 오류 때문에 전체 문서를 재번역하거나 모델을 바꿀 필요는 없습니다.

설정에서 소프트웨어 업데이트를 실행하거나 기존 버전에 덮어 설치하세요. [v1.1.5 Release](https://github.com/Teslajia/Ai4PDF/releases/tag/v1.1.5)를 참고하세요.
