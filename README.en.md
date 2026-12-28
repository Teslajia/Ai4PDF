<div align="center">

<img src="static/favicon.svg" width="80" alt="Ai4PDF logo">

# Ai4PDF

**A local workspace for reading, translating and discussing research PDFs.**

[![Release](https://img.shields.io/github/v/release/Teslajia/Ai4PDF?color=256b59)](https://github.com/Teslajia/Ai4PDF/releases/latest)
[![License](https://img.shields.io/badge/License-AGPL--3.0-blue)](LICENSE)

[简体中文](README.md) · [繁體中文](README.zh-TW.md) · English · [日本語](README.ja.md) · [한국어](README.ko.md)

[**Download for Windows**](https://github.com/Teslajia/Ai4PDF/releases/latest) · [Report an issue](https://github.com/Teslajia/Ai4PDF/issues)

</div>

Ai4PDF places the original PDF or paragraph-by-paragraph bilingual view on the left and your own AI assistant on the right. Select a passage to ask a question, highlight a finding, add a note, and keep your documents and reading history on your computer.

The interface runs in your browser, served by a local application. No Ai4PDF account is required. AI features use an API endpoint and model that you configure; no API credits, shared credentials or large language model are bundled.

![Original PDF and assistant](docs/assets/workspace.png)

*Screenshots use the bundled sample document and demonstration responses/translations. No private papers or API keys are shown.*

## Features

- **Original PDFs:** preserve figures, equations and page layout, with selectable text, outline, search, reference links, a back action and saved positions within pages.
- **Bilingual / translation-only reading:** alternate original paragraphs with translations or read translations alone; choose a page range, pause/resume, retry or collapse paragraphs. Switching views follows your reading position.
- **Annotations:** highlight, underline and comment on original or translated text; click to edit an annotation and drag the note window aside.
- **Annotated PDF export:** export highlights, underlines and notes on the original text as native PDF annotations in a separate file, preserving the original PDF.
- **Your AI:** configure endpoint, model ID, display name and reasoning effort. Ask about selected text, attach images and follow page references. Mathematics renders with KaTeX.
- **Manual segmentation:** split/merge blocks, edit text sent for translation, or exclude figures and equations.
- **Local library:** folders, tags, bulk actions, recycle bin and verified migration.
- **Windows installer:** bundled runtime, desktop shortcut and tray controls; choose your library folder during installation.

Interface and translation targets support **Simplified Chinese, Traditional Chinese, English, Japanese and Korean** independently.

![Bilingual view](docs/assets/bilingual.png)

Original regions have an overlaid PDF text layer for selection and copying. The bilingual view preserves original PDF content and inserts web text translations; it does not create a newly typeset bilingual PDF.

## What's new in v1.2.2

- Text inside framed examples and labels stays with the figure. Headings, surrounding paragraphs and captions remain available for translation. The translation-only view keeps figures close to their captions.
- Improved detection of borderless tables, adjacent tables and grids that share a caption reduces the chance of treating nearby prose as table cells.
- Reopening a document refreshes its layout locally and keeps annotations and manual adjustments. Use **Translate** on flagged paragraphs to replace outdated translations. Analysis does not call the translation API.

**Updating from v2.0.0**　v1.2.2 is a later release and retains background analysis. Because its version number is lower, quit from the system tray and run the new installer over your existing installation once. No uninstall or PDF reimport is needed.

## What's new in v2.0.0

- Start reading, selecting text, annotating and exporting marked PDFs while analysis runs in the background. Full-text search, AI chat and translation become available when it finishes.
- The bar below the reader shows the current step and page. Choose **Cancel analysis** to keep reading or **Restart analysis** to try again. Analysis stays local and does not call the translation API.
- Figures, equations and paragraphs share page data. Processing vector bounds as they arrive reduces repeated work and memory use on complex drawings.
- Exiting stops the worker. After an unexpected shutdown, reopening the unfinished PDF starts analysis again. Valid caches, translations, manual splits and annotations are preserved.

## What's new in v1.2.1

- Click a mark in the original or translated text, then choose **Edit → Annotation color** to recolor a highlight, underline, or note. Saving preserves the selection and note. Annotations on the original keep their updated colors in exported PDFs.
- The palette now uses color swatches so pink displays correctly on Windows even when emoji support is limited.
- Select **+** at the bottom of the palette and use the color picker or enter a six-digit hex code. Custom colors are saved in this browser for both new and existing annotations.

## What's new in v1.2.0

- The reader reloads when the updated service is ready. If an older tab stays on the update screen, Ai4PDF opens a new page after about 12 seconds. You can close the old tab.
- Right-click the Windows tray icon and choose **Check for updates**. Download and installation still require confirmation.
- In **Settings → Font size**, adjust translations, original text in text mode, the reading assistant, the sidebar and notes, and menus and toolbars independently. Changes are saved in this browser and can be reset together. Use zoom for the original PDF.
- The close button stays in the upper right as you scroll through settings.

## What's new in v1.1.9

- A single long abstract and a multi-paragraph introduction now keep their own columns in bilingual view. Translation-only view reads the left column first. Titles, figures and tables that span the page stay full width.
- Vertical arXiv identifiers remain visible in the PDF without a separate translation. Citations in the body remain translatable.

Update through Settings → Software update and reopen the document. Existing body translations and annotations are preserved. Manually adjusted pages keep their layout until you restore automatic splitting.

## What's new in v1.1.8

- **Indexed sets stay together:** tightly adjacent inline math fragments now use glyph and baseline evidence to avoid splits caused by a column boundary inferred from a table elsewhere on the page.
- **Complete scripts and paragraphs:** superscripts and subscripts on the same symbol are grouped separately, preventing interleaved or duplicated exponents. Original prose paragraph boundaries and formula explanations introduced by `i.e.` / `e.g.` are retained. Unsupported glyphs keep the existing equation fallback.
- **Existing data preserved:** compared against 10 papers using general rules, without paper-name or page-number exceptions. Reopening refreshes recognition caches while retaining PDFs, saved translations, annotations and manual layouts. Only paragraphs with changed recognition or grouping need retranslation.

Update through Settings → Software update or install over the existing version. Restore automatic layout on manually edited pages only when you want the new recognition there. See the [v1.1.8 release](https://github.com/Teslajia/Ai4PDF/releases/tag/v1.1.8).

## What's new in v1.1.7

- **Radicals and inline math:** font encodings, radical rules and text baselines keep `1/√2`, wrapped radicals, chained fractions and large brackets with their prose. Nested scripts in fractions are preserved; display matrices and cases no longer create fragmentary translation blocks.
- **Complete reading flow:** image regions respect actual PDF clipping, preserving captions previously covered by invisible image areas. Long table captions stay associated with their tables, and repeated appendix headers are excluded.
- **Existing data preserved:** general rules contain no paper-name or page-number exceptions. Reopening refreshes recognition caches while retaining original PDFs, translations, annotations and manual layouts. Only paragraphs with changed content recognition or grouping need retranslation.

Update through Settings → Software update or install over the existing version. Manually edited pages keep their settings; restore automatic layout to apply new recognition there. See the [v1.1.7 release](https://github.com/Teslajia/Ai4PDF/releases/tag/v1.1.7).

## What's new in v1.1.6

- **Fix paragraph splits at fractional exponents:** full-width prose lines now associate small inline symbols using their own bounds and baseline. A denominator in `V^{-1/2}` no longer gets assigned to another column and splits the paragraph. Actual neighboring columns and paragraphs remain separate.
- **Preserve existing data:** reopening a document refreshes recognition caches while retaining original PDFs, saved translations, annotations and manual layouts. Only paragraphs whose grouping changed need retranslation; other translations remain reusable.

Update through Settings → Software update or install over your existing version. The fix uses general geometry rules, without paper-name or page-number exceptions. See the [v1.1.6 release](https://github.com/Teslajia/Ai4PDF/releases/tag/v1.1.6).

## What's new in v1.1.5

- **Fix false formula-validation failures:** adjacent inline formulas, formulas touching prose and two-digit formula IDs now restore correctly, even when their placeholders are joined together.
- **Handle model formatting:** accept Markdown-escaped underscores and math/code wrappers around placeholders, while still rejecting missing, duplicated or altered formula IDs.
- **Preserve existing data:** PDF recognition, paragraph IDs, saved translations, annotations and manual layouts are unchanged. After updating, retry only the failed paragraphs; no full-document retranslation or model switch is needed for this false alarm.

Update through Settings → Software update or install over your existing version. See the [v1.1.5 release](https://github.com/Teslajia/Ai4PDF/releases/tag/v1.1.5).

## What's new in v1.1.4

- **General formula recognition:** compare text baselines to distinguish inline symbols from display equations. Oversized font bounds no longer turn equation brackets and scripts into garbled or empty translation cards. Detached math-operator labels require nearby equation evidence; font choice alone does not exclude ordinary prose.
- **Translation-only formulas:** use actual glyph bounds to reduce adjacent prose in equation crops, and keep multiline equations with their numbers.
- **Existing data:** retain original PDFs, saved translations, annotations and manual layouts while refreshing derived recognition/display caches. Unchanged prose translations are reused; retry only paragraphs explicitly marked for retranslation.

Update through Settings → Software update, then reopen the document. The fix uses general font and geometry rules, without paper-name, page-number or paragraph-ID exceptions. See the [v1.1.4 release](https://github.com/Teslajia/Ai4PDF/releases/tag/v1.1.4).

## What's new in v1.1.3

- **Complex inline math:** use glyph positions and fraction bars to reunite detached numerators, denominators, compound scripts and accents with their body text. Expressions such as `M ∈ R^{H/s × W/s × C}` stay in one paragraph.
- **Headings and prose:** separate section headings from body text, retain wrapped headings, and show heading hierarchy in translations without crossing body columns.
- **Protected formulas:** restored formulas are replaced with placeholders during translation and reinstated afterward. Missing or duplicated formulas cause an explicit error instead of saving an incomplete translation. Italic `et al.` and detached display-equation accents no longer become spurious math/prose.

Reopen the document after updating. **Paragraphs whose segmentation changes need translating again** and display a notice; unchanged translations are reused. Original PDFs, saved translations, annotations and manual layouts remain stored. Notes on older translations remain available in the annotation list. Manually edited pages keep their layout; restore automatic segmentation in the layout editor to apply the new recognition. See the [v1.1.3 release](https://github.com/Teslajia/Ai4PDF/releases/tag/v1.1.3).

## What's new in v1.1.2

- **Translation math formatting:** recover unambiguous inline subscripts and superscripts using PDF font and baseline geometry. Fixes flattened expressions such as `m²` → `m2` and invalid Unicode LaTeX escapes. Bilingual, translation-only and Markdown views share the correction; existing translations improve on reopening without translating the whole paper again.
- **Full version badge:** the header shows `V1.1.2`, automatically matching the application version.

The library, saved translations, annotations and manual edits are preserved. Upgrade through Settings → Software update. Ambiguous expressions remain unchanged. See the [v1.1.2 release](https://github.com/Teslajia/Ai4PDF/releases/tag/v1.1.2).

## What's new in v1.1.1

- **Two-column segmentation fix:** long labels inside wide figures no longer shift the body-column divider or merge separate columns into one large block. Figures stay intact and translations follow individual paragraphs.
- **More reliable startup:** fixes Windows script MIME settings that could leave the page visible but its buttons unresponsive. Uses the compatible PDF.js build and removes a dependency on newer browser syntax.
- **Startup diagnostics:** unsupported browsers and initialization failures show an explanation and copyable diagnostics. Local logs contain only error categories, browser versions and missing features, never API keys or document content.

Upgrade through Settings → Software update, or quit the old app and install in place. Reopening documents refreshes layout caches while preserving the library, translations, annotations and manual segmentation. To apply automatic layout to a manually edited page, restore automatic segmentation in its layout editor and save. Keep the same browser and address to retain saved browser settings. See the [v1.1.1 release](https://github.com/Teslajia/Ai4PDF/releases/tag/v1.1.1).

## v1.1 features

- **Translation with figures and tables:** choose “Translation only” beside the bilingual tab to read translations alongside detected original figures, tables and display equations. Captions use the saved translations. Where a PDF text layer exists, select, copy and annotate text inside figures and tables, or open a larger preview.
- **Improved recognition:** use captions, panels, axes and labels to identify complete figures; keep table captions associated with tables and ignore vector paths hidden by PDF clipping. Small images retain a sensible size, and tall images fit the viewport proportionally.
- **References and reading positions:** follow native PDF links and recognized numbered citations such as `[1]`, `[2, 3]` and `[4–6]`, then return to your place. Switching between the original, bilingual and translation-only views follows the reading position.
- **Settings improvements:** reasoning levels reflect model and endpoint capabilities, unsupported saved choices fall back to the default, and settings dialog corners are consistent.

Views share saved translations and annotations; switching does not trigger extra translation API calls. Reopening an existing document refreshes recognition caches while retaining the library, manual segmentation and saved settings. Artwork text remains in its original language. Markdown exports can contain bilingual text or translations only, but do not embed artwork. See the [changelog](CHANGELOG.md).

![Translation-only reading](docs/assets/translation-only.png)

## Installation

### Windows 10 / 11, x64

1. Open the [latest Release](https://github.com/Teslajia/Ai4PDF/releases/latest).
2. Download and run `Ai4PDF-1.2.2-windows-x64-setup.exe`.
3. Choose application and library folders. Select an empty folder or an existing Ai4PDF library.
4. Start Ai4PDF. Your browser opens `http://127.0.0.1:8765/`.

**No separate Python or Node.js installation is required.** Alternatively, extract the entire portable ZIP and run `Ai4PDF.exe`. Both editions use the current user's library, rather than storing documents beside the executable.

Closing the browser leaves the local service running; use **Quit** in the tray menu to stop it. Updates preserve an existing library. Uninstall retains documents and library settings. To move existing documents, use Settings > Library migration.

**Updates:** Starting with v1.0.1, use **Settings → Software updates → Check for updates**. The installed edition can download a stable GitHub Release, verify its SHA-256 hash, and **Install update and restart**. It keeps the installation folder, library, annotations, translations, saved settings and local port. Active saving, translation, chat or migration blocks installation. API keys not set to be remembered must be entered again after restarting. Source and portable editions link to the release page for manual updates.

v1.0.0 users can upgrade directly to v1.1.2 without an intermediate version: quit the old app and run the new installer over the existing installation. No uninstall or document reimport is needed.

The installer is unsigned, so Windows may show an unknown-publisher warning. Download from this repository and verify files using `SHA256SUMS.txt`. Source archives and third-party notices accompany the binaries; ordinary users do not need to download them.

### Run from source

Requires Python 3.11+ and Node.js 22+. On Windows:

```powershell
git clone https://github.com/Teslajia/Ai4PDF.git
cd Ai4PDF
powershell -ExecutionPolicy Bypass -File setup.ps1
.\start.cmd
```

Keep the service window open; close it or press `Ctrl+C` to stop. Desktop installers and full desktop validation for macOS/Linux are not currently provided.

## Connect a model

In Settings, enter your API endpoint, actual model ID and API key. You may give the connection an independent display name. Test the connection and save. The button beside image attachments opens quick model/reasoning settings.

Ai4PDF uses **OpenAI-compatible Chat Completions**. Cloud, gateway and local services offering that interface can be configured. Model discovery, image input and reasoning levels depend on the provider/model; unsupported features are not guaranteed. A key may be left blank for a local service without authentication.

## Data and privacy

| Data | Default installed location |
| --- | --- |
| PDFs, annotations, translations, messages, folders, tags and attachments | `%LOCALAPPDATA%\Ai4PDF\data`, or your selected folder |
| Library-location setting | `%LOCALAPPDATA%\Ai4PDF\library-location.json` |
| Startup logs | `%LOCALAPPDATA%\Ai4PDF\logs` |
| API configuration and interface preferences | Current browser; keys stay in page memory unless explicitly remembered in localStorage |

The service binds only to `127.0.0.1`. PDF rendering assets are local. Translation sends source paragraphs to your configured API; chat sends relevant document context, the question, recent conversation and attached images. Connection tests and model discovery also contact that provider. API keys are used for authentication but are not stored in the document library. Update checks and installer downloads contact GitHub without sending documents or AI credentials.

Back up the **entire library directory** after stopping the service. Migration copies and verifies files before switching, and retains the original directory as a backup.

## Current limitations

- **No OCR:** image-only scans require an external text layer for selection and translation. Password-protected PDFs must be unlocked first.
- **No bilingual PDF export:** export an annotated original PDF or bilingual Markdown. Translation annotations are recorded as text rather than placed on a nonexistent translated PDF page.
- **Heuristic segmentation:** complex tables, fonts or columns may need manual correction. Figures and standalone equations are preserved and excluded from translation where detected.
- **Verify AI output:** formula correctness depends on model output. Long documents use selected passages rather than unlimited full-text context.
- **Local, single-user application:** not configured as a public multi-user server; prefer one editing tab per document.

## Development and license

Built with Flask, PyMuPDF, PDF.js, KaTeX, Marked and DOMPurify; packaged with Waitress, PyInstaller and Inno Setup.

See [CONTRIBUTING.md](CONTRIBUTING.md), [build/release instructions](RELEASE.md), [Chinese usage guide](docs/USAGE.zh-CN.md) and [CHANGELOG.md](CHANGELOG.md).

Licensed under **[GNU AGPL-3.0](LICENSE)**. Dependencies retain their own licenses. Source and notices accompany Releases; `_internal/legal` also contains Ai4PDF source and licenses.

The project page structure was inspired by [PDFMathTranslate](https://github.com/PDFMathTranslate/PDFMathTranslate). Ai4PDF does not currently integrate its translation engine.
