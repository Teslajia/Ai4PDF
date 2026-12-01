## Ai4PDF v1.1.2 · PDF_AI助手

### 修复内容

- 改善译文中的行内公式：根据 PDF 字体、字号及基线位置恢复可确定的上下标，避免 `m²`、`G_b` 变成 `m2`、`Gb`。
- 修正无效的 Unicode LaTeX 转义，保留原文的三角/梯度符号和下标。已有的正确公式、代码和价格保持原样；无法解析的表达式以原始文字显示。
- 双语对照、纯译文和 Markdown 导出采用相同的公式修正。重新打开文章即可改善这些已有译文的显示，无需重新调用翻译 API；保留段落编号、已有译文和批注。仅在同段原文提供明确证据时修正，手动改写文字优先保留。
- 左上角版本号完整显示为 **V1.1.2**，从程序版本自动生成。
- 同步简体中文、繁體中文、English、日本語、한국어 README。

### 安装升级

在「设置 → 软件更新」检查并安装，或从托盘退出旧版后运行 `Ai4PDF-1.1.2-windows-x64-setup.exe` 覆盖安装。沿用原安装目录、文档库、浏览器和访问地址，保留已有文档、译文、批注及已保存设置，无需卸载或重新导入。未勾选记住的 API Key 重启后需要重新输入。

安装包尚未代码签名；可使用本 Release 的 `SHA256SUMS.txt` 校验。安装版、便携版、对应应用及 PyMuPDF/MuPDF 源码、第三方许可一并提供，沿用 AGPL-3.0。

### English

Recover unambiguous inline superscripts and subscripts from PDF geometry, fix invalid Unicode LaTeX escapes, and show the full **V1.1.2** badge. Existing translations benefit in bilingual, translation-only and Markdown output without another API call. Paragraph IDs, stored translations, annotations and manual edits are preserved. Upgrade from Settings or quit the app and install in place, keeping the existing library and browser profile.

### 繁體中文

根據 PDF 字型及基線恢復可確定的行內上下標，修正無效的 Unicode LaTeX 轉義，並完整顯示 **V1.1.2**。雙語、純譯文及 Markdown 匯出共用修正，既有譯文無須重譯。保留文件庫、譯文、註解及手動調整；可從設定更新或退出舊版後覆蓋安裝。

### 日本語

PDF の位置情報から確実に判定できる上付き・下付き文字を復元し、不正な Unicode LaTeX エスケープを修正。バージョンを **V1.1.2** と完全に表示します。対訳、翻訳のみ、Markdown 出力に適用し、既存の翻訳を再翻訳する必要はありません。翻訳・注釈・手動編集を保持して更新できます。

### 한국어

PDF 위치 정보로 확실히 판별할 수 있는 위·아래 첨자를 복원하고 잘못된 Unicode LaTeX 이스케이프를 수정했습니다. 버전은 **V1.1.2**로 표시합니다. 대조 보기, 번역만 보기와 Markdown 내보내기에 적용하며 기존 번역을 다시 요청할 필요가 없습니다. 번역·주석·수동 편집을 유지하며 설정에서 업데이트하거나 덮어 설치할 수 있습니다.
