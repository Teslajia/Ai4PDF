## Ai4PDF v2.0.1 · PDF_AI助手

**版本更正**　图文混排改进此前误标为 v1.2.2，正式版本为 v2.0.1。已安装 v2.0.0 或 v1.2.2 的用户可直接在「设置 → 软件更新」中检查更新，保留原文档库与设置。

- 改进正文环绕图表时的识别。带边线的文字示例、选项和图内标签随原图保留，章节标题、相邻正文和图注分别参与翻译。纯译文中，插图会尽量紧邻图注。
- 改进无边框表格、左右并排的表格和共用表题的子表识别，减少正文被误当作单元格的情况。
- 重新打开旧文档时会在本机更新版面分析，保留手动调整和批注。若旧译文混入了图表内容，只需对提示的段落点「翻译此段」。分析不会自动调用翻译 API。

Windows x64 请下载 `Ai4PDF-2.0.1-windows-x64-setup.exe`。安装包尚未代码签名。

另附便携版、SHA-256 校验清单、应用和 PyMuPDF/MuPDF 源码及第三方许可。

## What's new in v2.0.1

- Text inside framed examples and labels stays with the figure. Headings, surrounding paragraphs and captions remain available for translation. The translation-only view keeps figures close to their captions.
- Improved detection of borderless tables, adjacent tables and grids that share a caption reduces the chance of treating nearby prose as table cells.
- Reopening a document refreshes its layout locally and keeps annotations and manual adjustments. Use **Translate** on flagged paragraphs to replace outdated translations. Analysis does not call the translation API.

**Version correction**　The layout improvements were initially labeled v1.2.2 in error. The correct release is v2.0.1. Windows users on v2.0.0 or v1.2.2 can check for updates in Settings and keep their libraries and preferences.

## v2.0.1 更新

- 改善文繞圖排版的辨識。框線內的範例、選項及標籤會保留在圖中，標題、內文及圖說仍可翻譯。純譯文會盡量將圖片放在圖說旁。
- 改善無框線表格、並排表格及共用標題的子表辨識，減少將內文誤判為儲存格的情況。
- 重新開啟舊文件時會在本機更新版面分析，保留手動調整與註解。只需重新翻譯有提示的段落。分析不會自動呼叫翻譯 API。

**版本更正**　圖文混排改善先前誤標為 v1.2.2，正式版本為 v2.0.1。已安裝 v2.0.0 或 v1.2.2 的使用者可直接在設定中檢查更新，保留原有文件庫及設定。

## v2.0.1 の更新

- 本文が図表を回り込むページの認識を改善しました。罫線で囲まれた設問や選択肢、図中のラベルは図に残し、見出しや本文、キャプションは翻訳できます。訳文のみの表示では図とキャプションを近くに配置します。
- 罫線のない表、横並びの表、表題を共有する複数の表で、隣の本文がセルに混入しにくくなりました。
- 既存の文書は開いたときに端末上でレイアウトを再解析します。手動調整と注釈は保持されます。再翻訳の案内がある段落のみ翻訳してください。解析時に翻訳 API は呼び出されません。

**バージョン表記の訂正**　図表のレイアウト改善を含む版を誤って v1.2.2 として公開しました。正しいバージョンは v2.0.1 です。v2.0.0 または v1.2.2 の Windows インストール版では、設定から更新を確認できます。ライブラリと設定は引き継がれます。

## v2.0.1 업데이트

- 본문이 그림이나 표를 감싸는 페이지의 인식 방식을 개선했습니다. 테두리 안의 예시와 선택지, 그림 속 레이블은 원본에 남고 제목, 본문, 그림 설명은 번역할 수 있습니다. 번역문 보기에서 그림을 설명 가까이에 배치합니다.
- 테두리 없는 표, 나란히 놓인 표, 제목을 공유하는 여러 표에서 주변 본문을 셀로 잘못 인식하는 경우를 줄였습니다.
- 기존 문서를 다시 열면 기기에서 레이아웃을 다시 분석하고 수동 조정과 주석은 유지합니다. 안내가 표시된 문단만 다시 번역하세요. 분석 중에는 번역 API를 호출하지 않습니다.

**버전 번호 정정**　그림과 표의 배치를 개선한 버전이 v1.2.2로 잘못 표기되었습니다. 올바른 버전은 v2.0.1입니다. Windows 설치 버전 v2.0.0과 v1.2.2 모두 설정에서 업데이트를 확인할 수 있습니다. 기존 문서 라이브러리와 설정은 유지됩니다.
