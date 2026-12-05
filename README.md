[![Python Version](https://img.shields.io/python/required-version-toml?tomlFilePath=https%3A%2F%2Fraw.githubusercontent.com%2Fbilinguator%2Fbilinguator_aligner%2Fmain%2Fpyproject.toml)](https://github.com/bilinguator/bilinguator_aligner/blob/main/pyproject.toml)
[![License](https://img.shields.io/github/license/bilinguator/bilinguator_aligner)](https://github.com/bilinguator/bilinguator_aligner/blob/main/LICENSE)
[![Commit Activity](https://img.shields.io/github/commit-activity/m/bilinguator/bilinguator_aligner)](https://github.com/bilinguator/bilinguator_aligner/pulse)
[![Ruff CI](https://github.com/bilinguator/bilinguator_aligner/actions/workflows/ruff.yml/badge.svg)](https://github.com/bilinguator/bilinguator_aligner/actions/workflows/ruff.yml)

<img src="static/img_for_readme/banner.png" alt="Bilingual mode" height="100%"/>

# Bilinguator Aligner

**Bilinguator Aligner** is a browser-based tool for preparing and aligning two parallel texts in different languages and turning them into bilingual books (TXT, FB2, EPUB, PDF).

Powered by [Bilinguator.com](https://bilinguator.com/).

## Contents

- [Installation](#installation)
- [Launch](#launch)
- [Uninstallation and other command-line options](#uninstallation-and-other-command-line-options)
- [Input texts](#input-texts)
- [Getting started](#getting-started)
- [Monolingual mode](#monolingual-mode)
- [Bilingual mode](#bilingual-mode)
- [Illustrations and cover](#illustrations-and-cover)
- [Contacts](#contacts)
- [Support us](#support-us)
- [Testing](#testing)
- [License](#license)

## Installation

> The installation can take several minutes and needs a stable internet connection, as dependencies include large machine-learning libraries.

### Linux / macOS

Open a terminal and run:

```bash
curl -fsSL https://raw.githubusercontent.com/bilinguator/bilinguator_aligner/refs/heads/main/install.sh | bash
```

The app is installed to `~/bilinguator_aligner`.

### Windows

Open **Command Prompt** (**CMD**; not Windows PowerShell!) and run:

```bash
powershell -NoProfile -ExecutionPolicy Bypass -Command "$f = [IO.Path]::Combine($env:TEMP, 'install.bat'); irm 'https://raw.githubusercontent.com/bilinguator/bilinguator_aligner/main/install.bat' -OutFile $f; & $f; Remove-Item $f -Force"
```

The app is installed to `%USERPROFILE%\bilinguator_aligner`. When the installation finishes, **restart the terminal** so the new `bilinguator_aligner` command is found.

## Launch

Run **Bilinguator Aligner** in one of two ways:

1. Find the icon among your applications and click:
 <img src="static/icon.png" alt="Bilinguator Aligner logo" height="60"/>
2. Run the command `bilinguator_aligner` in the command line of your operating system.

> Firstly, the terminal of the app is opened. **Keep it open** while you work.

> Next, the default browser opens automatically at http://127.0.0.1:2000/. If it doesn’t, open that address yourself in any browser.

> To stop the app, press `Ctrl`+`C` in the terminal or close the terminal.

## Uninstallation and other command-line options

```
bilinguator_aligner [command | option]

(no arguments)       Run the app
--version, -v        Show app version
--help, -h           Show help message
--uninstall          Remove the app
```

After uninstallation, `uv` and its cache are kept. Run `uv cache clean` to free that disk space as well.

## Input texts

The app works with **plain UTF-8 text files** where **each line is one paragraph**. Texts should follow the [aligned text files specification](https://github.com/dmitrii-snitkin/aligned-texts#aligned-text-files-specification). In short:

| Element | Meaning |
| :--- | :--- |
| Line 1 | Author |
| Line 2 | Title (`<delimiter>` may separate the title from a subtitle) |
| `<h1>…</h1>` | Heading (chapter title) |
| `<b>…</b>` | Bold |
| `<i>…</i>` | Italic |
| `<delimiter>` | Line break *inside* a paragraph (e.g. lines of a poem in one stanza) |
| `<img1>`, `<img2>`, … | Illustration placed as its own paragraph |

## Getting started

**Bilinguator Aligner** starts at its home page.

<img src="static/img_for_readme/home_page.png" alt="Home page" height="100%"/>

## Book panels

At the top of the page, there are two book panels corresponding to left (**Book 1**) and right (**Book 2**) texts.

| Button | Name | Action |
| :--- | :--- | :--- |
| **Browse…** | **Browse** | Open explorer to choose a book to edit. |
| **×** | **Close book**  | Close the book. |
| **Language** drop-down list  | **Language**  | Select book language. It affects writing direction, mojification, and other functions. If the language of interest is not found, select the closest one. |

## Upper panel buttons

| Button | Name | Action |
| :--- | :--- | :--- |
| <img src="static/img/settings.svg" alt="Settings" style="background-color: #222A35;" height="25"/> | **Settings** | Open [Settings](#settings). |
| <img src="static/img/about.svg" alt="About" style="background-color: #222A35;" height="25"/> | **About** | Information about the app. |

## Lists of bookmarks and illustrations

**🔖 Bookmarks** are listed below. Double-click an item to open the bilingual editor for the corresponding files. Click the trash icon (<img src="static/img/trash.svg" alt="Trash" style="background-color: #222A35;" height="15"/>) to delete a bookmark.

**🖼️ Illustrations** are listed below. Click the trash icon (<img src="static/img/trash.svg" alt="Trash" style="background-color: #222A35;" height="15"/>) to delete **all** illustrations of a bilingual pair.

### Settings

| Setting | Default | Description |
|---|---|---|
| **Root directory** | `default` (the app folder) | Your working directory for starting the search for texts. Enter a folder path. |
| **Paragraphs per page** | `100` | Number of paragraph couples shown on one page in the [bilingual mode](#bilingual-mode). |
| **Dark mode** | `No` | `Yes` turns on the dark color scheme. |

Click **Save changes and reload** to restart the app with updated settings.

> Restarting reloads the app. Save your work in **all** browser tabs before you change settings.

## Monolingual mode

Monolingual mode opens when a single book is selected. Use this mode to prepare text for alignment, fix punctuation and delete technical artefacts.

<img src="static/img_for_readme/monolingual_mode.png" alt="Monolingual mode" height="100%"/>

### Search / replace panel

| Element | Action |
|---|---|
| **Search field** | Text (or regular expression) to find. |
| **Replacement field** | Replacement text. |
| **Regular expression checkbox** <code>/.*/</code> | Treat content of the **Search field** as a regular expression (JavaScript syntax). |
| <img src="static/img/search.svg" alt="Search" style="background-color: #222A35;" height="25"/> | **Search button** to search for the **Search** field text. |
| <img src="static/img/replace.svg" alt="Replace" style="background-color: #222A35;" height="25"/> | **Replace button** to replace the current selection (left click). Replace all matches with a right click. |

`Ctrl`+`Shift`+`F` copies the selected text into the **Search field**.

### Upper panel buttons

| Button | Name | Action |
| :--- | :--- | :--- |
| <img src="static/img/swap.svg" alt="Swap" style="background-color: #222A35;" height="25"/> | **Swap texts** | Swap texts (left ↔ right). |
| <img src="static/img/statistics.svg" alt="Statistics" style="background-color: #222A35;" height="25"/> | **Statistics** | Open statistics for all unique characters of the text compared to its target alphabet. |
| <img src="static/img/about.svg" alt="About" style="background-color: #222A35;" height="25"/> | **About** | Information about the app. |
| <img src="static/img/remove_html_entities.svg" alt="Remove HTML entities" style="background-color: #222A35;" height="25"/> | **Remove HTML entities** | Decode HTML entities such as `&amp;` into human-readable characters. |
| <img src="static/img/trim_tailing_characters.svg" alt="Trim" style="background-color: #222A35;" height="25"/> | **Trim leading and trailing characters** | Trim leading and trailing characters specified in the popup. |
| <img src="static/img/remove_page_numbers.svg" alt="Remove page numbers" style="background-color: #222A35;" height="25"/> | **Remove page numbers** | Detect and remove page numbers, i.e. lines that consist only of digits. |
| <img src="static/img/remove_notes.svg" alt="Remove notes" style="background-color: #222A35;" height="25"/> | **Remove notes** | Detect and remove note markers such as `[1]`, `(2)` and `{3}`. |
| <img src="static/img/remove_repeated_lines.svg" alt="Remove repeated lines" style="background-color: #222A35;" height="25"/> | **Remove repeated lines** | Detect and remove repeated lines. |
| <img src="static/img/remove_linebreaks.svg" alt="Merge orphans" style="background-color: #222A35;" height="25"/> | **Merge orphans** | Merge lines that were broken in the middle of a sentence, which is typical for texts copied from a PDF. Asks which characters end a sentence. Every line that does **not** end with one of them is joined to the next line with the space character. |
| <img src="static/img/quotation_marks.svg" alt="Quotation marks" style="background-color: #222A35;" height="25"/> | **Quotation marks** | Manage quotation marks found in the text and replace them with the language-specific quotation marks. Replace all automatically (**All** button); replace the hit with a specific quotation mark (**⟳**) or jump to the quote in the text (**→**). Find cases where opening and closing marks stop alternating (**Find mismatch**). |
| <img src="static/img/apostroph.svg" alt="Apostrophes" style="background-color: #222A35;" height="25"/> | **Apostrophes** | Count typewriter (`'`) and typographic (`’`) apostrophes and replace the former with the latter. |
| <img src="static/img/dashes.svg" alt="Dashes" style="background-color: #222A35;" height="25"/> | **Dashes** | Count hyphens (`-`), minus signs (`−`), en dashes (`–`) and em dashes (`—`). Left-click a dash to search for it, right-click to make it the replacement. Use search presets to find target dashes in specific cases. |
| <img src="static/img/ellipsis.svg" alt="Ellipses" style="background-color: #222A35;" height="25"/> | **Ellipses** | Count different kinds of ellipses and replace one with another. Left-click on an ellipsis to search, right-click to set the replacement. |
| <img src="static/img/tag_headings.svg" alt="Tag headings" style="background-color: #222A35;" height="25"/> | **Tag headings** | Detect chapter headings by parameters and tag them with `<h1>…</h1>`.  Use **Search uppercase headings** button to detect lines entirely consisting of uppercase letters. Click **Tag headings** to apply tagging. |
| <img src="static/img/merge_strophes_by_delimiter.svg" alt="Merge strophes" style="background-color: #222A35;" height="25"/> | **Merge strophes** | For poetry. Lines separated by fewer than *N* line breaks are joined into one paragraph with `<delimiter>`, so each stanza becomes one paragraph. Set the **delimiter**, the **minimum line breaks between strophes** and the **start line** (default 3, which skips the author and title). The number of paragraphs *before* and *after* is shown as a preview. **Apply** confirms the change. **Merge lines without opening tags** joins lines lacking any opening tag, so the tagged lines stay separate. |
| <img src="static/img/tag_characters_in_the_play.svg" alt="Tag characters" style="background-color: #222A35;" height="25"/> | **Tag characters in the play** | For drama. Enter the character names, one per line, and the **dialogue delimiter** (e.g. `.` or `:`). **Search** shows how many lines each character speaks; click a result to find it. **Tag characters** makes the speaker names bold (`<b>…</b>`). |
| <img src="static/img/yoditor.svg" alt="Yoditor" style="background-color: #222A35;" height="25"/> | **Dot the Ё’s** | For Russian texts. **Dot unambiguous Ё’s** restores the letter *ё* in words where it is always written. **Dot ambiguous Ё’s** prepares a semi-manual review: it fills **Search** with a regular expression of words that *may* contain *ё*, sets **Replacement** to `ё` and temporarily marks certain dotless letters as `<е>`. Step through the matches with **Search**/**Replace** (case is preserved). **Stop dotting ambiguous Ё’s** or closing the sidebar removes the temporary marks. |

### Footer

| Button | Name | Action | Shortcuts | 
| :--- | :--- | :--- | :--- |
| <img src="static/img/save.svg" alt="Save" style="background-color: #222A35;" height="25"/> | **Save texts** | Save changes in the text. | `Ctrl`+`S` |
| <img src="static/img/backup.svg" alt="Backup" style="background-color: #222A35;" height="25"/> | **Backup** | Write a copy of the current text next to the source file as `<file name>-dump.txt`. | |
| <img src="static/img/h.svg" alt="Title" style="background-color: #222A35;" height="25"/> | **Title** | Wrap selection in `<h1>…</h1>`. | `Ctrl`+`H` |
| <img src="static/img/b.svg" alt="Bold" style="background-color: #222A35;" height="25"/> | **Bold** | Wrap selection in `<b>…</b>`. | `Ctrl`+`B` |
| <img src="static/img/i.svg" style="background-color: #222A35;" alt="Italic" height="25"/> | **Italic** | Wrap selection in `<i>…</i>`. | `Ctrl`+`I` |
| <img src="static/img/delimiter.svg" alt="Delimiter" style="background-color: #222A35;" height="25"/> | **Add delimiter** | Insert `<delimiter>`. | `Ctrl`+`D` |
| <img src="static/img/switch_case.svg" alt="Switch case" style="background-color: #222A35;" height="25"/> | **Switch case** | Switch the case of the selected text between upper and lower. | `Ctrl`+`Q` |
| <img src="static/img/img.svg" alt="Illustration" style="background-color: #222A35;" height="25"/> | **Illustration** | Insert an illustration tag `<imgN>`. *N* is calculated automatically from the number of illustration tags in previous text. | |
| <img src="static/img/division_by_delimiter.svg" alt="Divide by delimiter" style="background-color: #222A35;" height="25"/> | **Divide by delimiter** | Replace all `<delimiter>` tags with line breaks in the selected text. | |
| <img src="static/img/concatenation.svg" alt="Concatenate" style="background-color: #222A35;" height="25"/> | **Concatenate paragraphs** | Join the selected lines into one paragraph with nothing in between. | |
| <img src="static/img/concatenation_space.svg" alt="Concatenate via space" style="background-color: #222A35;" height="25"/> | **Concatenate paragraphs via space** | Join the selected lines with a space. | `Ctrl`+`Space` |
| <img src="static/img/concatenation_delimiter.svg" alt="Concatenate via delimiter" style="background-color: #222A35;" height="25"/> | **Concatenate paragraphs via delimiter** | Join the selected lines with `<delimiter>`. | |
| `12 / 3456  42%` | **Progress** | Current paragraph (click to jump to it) / total number of paragraphs, and the scroll position in percent. | |
| <img src="static/img/scroll_to_top_arrow.svg" alt="Scroll to top" style="background-color: #222A35;" height="25"/> | **Scroll to top** | Scroll to the beginning of the text. | |

## Bilingual mode

Bilingual mode opens when two books are selected. Align paragraphs of both texts with each other.

<img src="static/img_for_readme/bilingual_mode.png" alt="Bilingual mode" height="100%"/>

> Pressing `Enter` splits paragraphs. Use `<delimiter>` to keep in-paragraph line breaks.

### Upper panel

| Button | Name | Action |
|---|---|---|
| <img src="static/img/swap.svg" alt="Swap" style="background-color: #222A35;" height="25"/> | **Swap texts** | Swap texts (left ↔ right). |
| <img src="static/img/mojification.svg" alt="Mojify" style="background-color: #222A35;" height="25"/> | **Mojify texts** | Right-click to mojify. Left-click to de-mojify. See [Mojification](#mojification). |
| <img src="static/img/about.svg" alt="About" style="background-color: #222A35;" height="25"/> | **About** | Information about the app. |

### Mojification

**To mojify** is to wrap corresponding sentences of the texts in two different languages with emojis for easier alignment (powered by [Lingtrain Aligner](https://github.com/averkij/lingtrain-aligner)). Example from [“Le Petit Prince” / “The Little Prince”](https://bilinguator.com/book?book=le_petit_prince):

| French | English |
| :--- | :--- |
|🦊– Les hommes ont oublié cette vérité, dit le renard.🦊 💭Mais tu ne dois pas l’oublier.💭 ⏳Tu deviens responsable pour toujours de ce que tu as apprivoisé.⏳ 🌹Tu es responsable de ta rose…🌹 | 🦊“Men have forgotten this truth,” said the fox.🦊 💭“But you must not forget it.💭 ⏳You become responsible, forever, for what you have tamed.⏳ 🌹You are responsible for your rose…”🌹 |

> ⚠️ Make sure the appropriate languages are selected for both texts before mojifying.

**To de-mojify** is to remove emojis from the aligned texts.

### Footer

| Button | Name | Action | Shortcuts |
| :--- | :--- | :--- | :--- |
| <img src="static/img/save.svg" alt="Save" style="background-color: #222A35;" height="25"/> | **Save texts** | Save changes in the text. Right-click to download a ZIP archive of the project: both texts, meta data (languages and bookmark) and all illustrations if there are any. | `Ctrl`+`S` |
| <img src="static/img/backup.svg" alt="Backup" style="background-color: #222A35;" height="25"/> | **Backup** | Write a copy of each text next to its source file as `<file name>-dump.txt`. | |
| <img src="static/img/save_txt.svg" alt="TXT" style="background-color: #222A35;" height="25"/> | **Save bilingual TXT** | Save a bilingual plain-text book. | |
| <img src="static/img/save_fb2.svg" alt="FB2" style="background-color: #222A35;" height="25"/> | **Save bilingual FB2** | Save a bilingual FB2 e-book with cover and illustrations. | |
| <img src="static/img/save_epub.svg" alt="EPUB" style="background-color: #222A35;" height="25"/> | **Save bilingual EPUB** | Save a bilingual EPUB e-book with cover and illustrations. | |
| <img src="static/img/cols.svg" alt="PDF columns" style="background-color: #222A35;" height="25"/> | **Print bilingual PDF in columns** | Open a new window with paragraphs in two **side-by-side columns** and ready to be printed as a PDF file. | |
| <img src="static/img/rows.svg" alt="PDF rows" style="background-color: #222A35;" height="25"/> | **Print bilingual PDF in rows** | Open a new window with paragraphs **one under another** and ready to be printed as a PDF file. | |
| <img src="static/img/h.svg" alt="Title" style="background-color: #222A35;" height="25"/> | **Title** | Wrap selection in `<h1>…</h1>`. | `Ctrl`+`H` |
| <img src="static/img/b.svg" alt="Bold" style="background-color: #222A35;" height="25"/> | **Bold** | Wrap selection in `<b>…</b>`. | `Ctrl`+`B` |
| <img src="static/img/i.svg" alt="Italic" style="background-color: #222A35;" height="25"/> | **Italic** | Wrap selection in `<i>…</i>`. | `Ctrl`+`I` |
| <img src="static/img/delimiter.svg" alt="Delimiter" style="background-color: #222A35;" height="25"/> | **Add delimiter** | Insert `<delimiter>`. | `Ctrl`+`D` |
| <img src="static/img/switch_case.svg" alt="Switch case" style="background-color: #222A35;" height="25"/> | **Switch case** | Switch the case of the selected text between upper and lower. | `Ctrl`+`Q` |
| <img src="static/img/img.svg" alt="Illustration" style="background-color: #222A35;" height="25"/> | **Illustration** | Insert an illustration tag `<imgN>`. *N* is calculated automatically from the number of illustration tags in previous text. Right-click to open the illustration manager ([see below](#illustrations-and-cover)). | |
| <img src="static/img/division.svg" alt="Divide" style="background-color: #222A35;" height="25"/> | **Divide paragraph** | Split the paragraph into two. | `Enter` |
| <img src="static/img/concatenation.svg" alt="Concatenate" style="background-color: #222A35;" height="25"/> | **Concatenate paragraphs** | Join the current paragraph with the next paragraph on the same side, with nothing in between. | |
| <img src="static/img/concatenation_space.svg" alt="Concatenate via space" style="background-color: #222A35;" height="25"/> | **Concatenate paragraphs via space** | Join the current paragraph with the next paragraph on the same side using a space. | `Ctrl`+`Space` |
| <img src="static/img/concatenation_delimiter.svg" alt="Concatenate via delimiter" style="background-color: #222A35;" height="25"/> | **Concatenate paragraphs via delimiter** | Join the current paragraph with the next paragraph on the same side using `<delimiter>`. | `Shift`+`Space` |
| <img src="static/img_for_readme/indexes.png" alt="Shift" /> | **Paragraph indexes** | Two fields specifying current paragraph indexes of the left (upper field) and right (lower field) texts. Values are updated by clicking paragraph numbers or by typing. |
| <img src="static/img/shift.svg" alt="Shift" style="background-color: #222A35;" height="25"/> | **Shift paragraphs** | Make two paragraphs specified in **paragraph indexes** end up in the same row. Empty paragraphs are inserted before the one with the smaller number, so both land on the row with the larger number. | |
| <img src="static/img/trash.svg" alt="Delete" style="background-color: #222A35;" height="25"/> | **Delete paragraphs by indexes** | Delete paragraph couples **on both sides** from the smaller to the larger of the two **paragraph indexes**, inclusive. | |
| <img src="static/img/focus.svg" alt="Focus" style="background-color: #222A35;" height="25"/> | **To current position** | Jump to the paragraph specified in the upper **paragraph index** field. |
| <img src="static/img/bookmark.svg" alt="Bookmark" style="background-color: #222A35;" height="25"/> | **Set bookmark** | Set the bookmark to the paragraph specified in the upper **paragraph index** field. |
| `120 / 3456  4%` | **Progress** | Bookmark (click to jump to it) / total paragraphs, and the scroll position in percent out of total length of both texts. |
| <img src="static/img/scroll_to_top_arrow.svg" alt="Scroll to top" style="background-color: #222A35;" height="25"/> | **Scroll to top** | Scroll to the top of the current page. |

Use pagination to navigate over pages:

| First | Previous | Current / Total | Next | Last |
| :---: | :---: | :---: | :---: | :---: |
| <img src="static/img/pagination_arrow_beginning.svg" alt="First" style="background-color: #222A35;" height="25"/> | <img src="static/img/pagination_arrow_left.svg" alt="Previous" style="background-color: #222A35;" height="25"/> | `[ 3 ] / 42` | <img src="static/img/pagination_arrow_right.svg" alt="Next" style="background-color: #222A35;" height="25"/> | <img src="static/img/pagination_arrow_end.svg" alt="Last" style="background-color: #222A35;" height="25"/> |

### Paragraph controls

| Control | Action |
| :--- | :--- |
| **Paragraph number** | **Click.** Copy the number into the upper **paragraph index** field (left paragraph) or lower **paragraph index** field (right paragraph) in the footer.<br>**Double-click.** Set / unset the bookmark on this paragraph. |
| <img src="static/img/add.svg" alt="Add" style="background-color: #222A35;" height="15"/><br>**Add** | Insert an empty paragraph **before** the current one on the current side. |
| <img src="static/img/delete.svg" alt="Delete" style="background-color: #222A35;" height="15"/><br>**Delete** | Delete the current paragraph on the current side. |
| | Right-click on the paragraph controls to switch to the alternative buttons listed below or to switch back. |
| <img src="static/img/shift_right_arrow.svg" alt="Copy" style="background-color: #222A35;" height="15"/> / <img src="static/img/shift_left_arrow.svg" alt="Copy" style="background-color: #222A35;" height="15"/><br>**Copy across** | Copy this paragraph’s text into the corresponding paragraph on the other side, overwriting it. |
| <img src="static/img/swap_paragraphs_arrows.svg" alt="Swap" style="background-color: #222A35;" height="15"/><br>**Swap paragraphs** | Exchange the left and right texts of this couple. |

## Illustrations and cover

Illustrations are PNG files stored by the app for each book couple.

1. In bilingual mode, **right-click** the **Illustration** button (<img src="static/img/img.svg" alt="Illustration" style="background-color: #222A35;" height="20"/>). A file dialog opens. Select one or more `.png` files.
2. After uploading, the **Set names for illustrations** panel opens:
   * Name the cover image **`cover`**;
   * Name the other images **`1`**, **`2`**, **`3`**, … in the order they appear in the book;
   * Click the trash icon (<img src="static/img/trash.svg" alt="Trash" style="background-color: #222A35;" height="15"/>) to delete an image;
   * Click **Rename illustrations** to apply. Duplicate names are not allowed.
3. Put the cursor in a paragraph and left-click the **Illustration** button. The tag `<imgN>` is inserted, where *N* is the next free number. A preview of `N.png`, if any, appears under the paragraph.
4. The **cover** is shown above the first page and is used when exporting to FB2, EPUB, and PDF.

To rename or delete illustrations that you already uploaded, right-click the Illustration button and cancel the file dialog. The renaming panel stays open.

To delete all illustrations of a text couple, use the 🖼️ **Illustrations** list on the [home page](#getting-started).

## Contacts

* 🌐 Website: [bilinguator.com](https://bilinguator.com/)
* 🐞 Bug reports and feature requests: [GitHub Issues](https://github.com/bilinguator/bilinguator_aligner/issues)
* ✉️ E-mail: [bilinguator@gmail.com](mailto:bilinguator@gmail.com)
* 💻 Source code: [github.com/bilinguator/bilinguator_aligner](https://github.com/bilinguator/bilinguator_aligner)
* 📸 Instagram: [instagram.com/bilinguator](https://instagram.com/bilinguator)

## Support us

* Bitcoin: `bc1qc95z6e9x9eaul9cqd64v4cv50g9smyl439e8qt`
* Patreon: [patreon.com/bilinguator](https://patreon.com/bilinguator)
* Boosty: [boosty.to/bilinguator](https://boosty.to/bilinguator)

## Testing

The testing report is available in [COMPATIBILITY.md](COMPATIBILITY.md).

## License

Distributed under the terms of the [MIT License](LICENSE).