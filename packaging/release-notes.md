## Ai4PDF v2.0.0 · PDF_AI助手

- 导入后先打开原文。后台分析期间可翻页、选字、批注和导出批注 PDF。全文搜索、AI 问答和翻译会在分析完成后启用。
- 阅读区底部显示分析阶段和当前页码。点击「取消分析」保留原文和批注，需要时点「重新分析」。分析在本机运行，不调用翻译 API。
- 复杂矢量图按路径提取边界，图片、公式和段落排版共用页面数据，减少重复解析和内存占用。
- 退出时停止后台分析。异常退出后重新打开未完成的文档会重新分析。已有有效缓存、译文、手动切分和批注继续沿用。

可从「设置 → 软件更新」升级，v1.2.1 用户也可右键点击托盘图标，选择「检查更新」。手动升级请退出旧版，运行 Ai4PDF-2.0.0-windows-x64-setup.exe 覆盖安装。无需卸载或重新导入 PDF。

提供 Windows x64 安装包、便携版、SHA256 清单、应用和 PyMuPDF/MuPDF 源码及第三方许可。安装包尚未代码签名。

## What's new in v2.0.0

- Start reading, selecting text, annotating and exporting marked PDFs while analysis runs in the background. Full-text search, AI chat and translation become available when it finishes.
- The bar below the reader shows the current step and page. Choose **Cancel analysis** to keep reading or **Restart analysis** to try again. Analysis stays local and does not call the translation API.
- Figures, equations and paragraphs share page data. Processing vector bounds as they arrive reduces repeated work and memory use on complex drawings.
- Exiting stops the worker. After an unexpected shutdown, reopening the unfinished PDF starts analysis again. Valid caches, translations, manual splits and annotations are preserved.

## v2.0.0 更新

- 匯入後先開啟原文。背景分析期間可翻頁、選字、註解及匯出含註解的 PDF。完成後即可使用全文搜尋、AI 問答與翻譯。
- 閱讀區下方顯示分析階段及目前頁碼。按「取消分析」可保留原文與註解，日後可按「重新分析」。分析在本機執行，不會呼叫翻譯 API。
- 逐一擷取向量路徑邊界，讓圖片、公式與段落排版共用頁面資料，減少重複處理與記憶體用量。
- 結束程式時停止背景分析。若程式意外關閉，重新開啟未完成的文件時會重新分析。有效快取、譯文、手動分段與註解均會保留。

## v2.0.0 の更新

- 読み込み後すぐに原文を開けます。バックグラウンド解析中もページ移動、文字選択、注釈の追加と PDF 出力が可能です。解析後に全文検索、AI チャット、翻訳が使えます。
- 閲覧画面の下部に処理内容とページ番号を表示します。「解析をキャンセル」しても原文と注釈は残ります。「再解析」でやり直せます。解析は端末上で行い、翻訳 API は使用しません。
- ベクター図のパスごとに境界を取得し、図、数式、段落の処理でページ情報を共有してメモリ使用量を抑えます。
- 終了時に解析を停止します。異常終了後は未処理の文書を開くと再解析します。有効なキャッシュ、訳文、手動で調整した段落、注釈は保持されます。

## v2.0.0 업데이트

- 가져온 원문을 바로 열 수 있습니다. 백그라운드 분석 중에도 페이지 이동, 텍스트 선택, 주석 작성 및 PDF 내보내기가 가능합니다. 분석이 끝나면 본문 검색, AI 채팅과 번역을 사용할 수 있습니다.
- 읽기 화면 하단에 현재 단계와 페이지를 표시합니다. ‘분석 취소’를 눌러도 원문과 주석은 유지됩니다. ‘다시 분석’을 눌러 재시작할 수 있습니다. 분석은 기기에서만 실행되며 번역 API를 호출하지 않습니다.
- 벡터 경로의 경계를 순차적으로 추출합니다. 그림, 수식, 문단 처리에 페이지 데이터를 공유해 중복 작업과 메모리 사용량을 줄였습니다.
- 앱을 종료하면 분석도 중단됩니다. 비정상 종료 후 미완료 문서를 다시 열면 분석이 재시작됩니다. 유효한 캐시, 번역, 수동 문단 구분 및 주석은 유지됩니다.
