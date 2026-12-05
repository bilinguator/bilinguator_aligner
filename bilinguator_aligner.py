import json
import os
import threading
import webbrowser
import zipfile
from pathlib import Path
from time import sleep

from flask import Flask, jsonify, render_template, request
from markupsafe import Markup

from utils import alphabets, bilingual_formats, fast_mojification, storage, yoditor

SCRIPT_DIRECTORY_RAW = os.path.dirname(os.path.abspath(__file__))
SCRIPT_DIRECTORY = Path(SCRIPT_DIRECTORY_RAW).as_posix()

CONFIG_JSON_PATH = os.path.normpath(f'{SCRIPT_DIRECTORY}/static/json/config.json')

with open(CONFIG_JSON_PATH) as file:
    CONFIG = json.load(file)

ROOT_DIRECTORY = CONFIG.get('root_directory', 'default')

if (ROOT_DIRECTORY == 'default') or (not os.path.isdir(ROOT_DIRECTORY)):
    ROOT_DIRECTORY = SCRIPT_DIRECTORY_RAW.replace('/', os.sep).replace('\\', os.sep)

PARAGRAPHS_PER_PAGE = int(CONFIG.get('paragraphs_per_page', 100))
DARK_MODE = CONFIG.get('dark_mode', 'no')

DOWNLOADS_DIRECTORY = f'{SCRIPT_DIRECTORY}/static/downloads'
if not os.path.isdir(DOWNLOADS_DIRECTORY):
    os.mkdir(DOWNLOADS_DIRECTORY)

STORAGE_DIRECTORY = f'{SCRIPT_DIRECTORY}/static/storage'

LANGUAGES_JSON_PATH = os.path.normpath(f'{SCRIPT_DIRECTORY}/static/json/languages.json')
with open(LANGUAGES_JSON_PATH, 'r', encoding='utf-8') as file:
    languages = json.load(file)
    languages = sorted(languages.items(), key=lambda item: item[1])
    LANGUAGES = dict(languages)

BUTTONS_TITLES_PATH = os.path.normpath(f'{SCRIPT_DIRECTORY}/static/json/button_titles.json')
with open(BUTTONS_TITLES_PATH) as file:
    BUTTONS_TITLES = json.load(file)


app = Flask(__name__)


def render_partial_template(*args, **kwargs):
    """
    Render a Jinja template wrapped as safe HTML (`Markup`).

    tuple `*args` - positional arguments forwarded to `flask.render_template`;
    dict `**kwargs` - keyword arguments forwarded to `flask.render_template`.

    return Markup - rendered HTML markup.
    """

    return Markup(render_template(*args, **kwargs))


def get_mode(text1, text2):
    """
    Determine the application mode based on whether one or both texts are provided.

    str or None `text1` - first text content;
    str or None `text2` - second text content.

    return str - mode identifier ("0", "1", or "2").
    """

    return str(sum([text1 is not None, text2 is not None]))


def get_buttons_list(panel, mode):
    """
    Load button layout configuration for a given UI panel and mode.

    str `panel` - panel name (underscore-separated, corresponding to `<panel>_buttons.json`);
    str `mode` - application mode ("0", "1", or "2");

    return list - button groups configured for the panel and mode.
    """

    panel_json_path = os.path.normpath(f'{SCRIPT_DIRECTORY}/static/json/{panel}_buttons.json')
    
    with open(panel_json_path) as file:
        return json.load(file)[mode]


def render_panel(panel_class, mode, additional_panel_class='', **kwargs):
    """
    Render a UI panel template with button labels, titles, and extra context.

    str `panel_class` - CSS class name of the panel (hyphens converted to underscores for config lookup);
    str `mode` - application mode ("0", "1", or "2");
    str `additional_panel_class` - optional extra CSS classes added to the panel;
    **kwargs - additional template context variables passed to `blocks/panel.html`.

    return Markup or str - rendered panel HTML, or empty string if no buttons are configured.
    """
    file_name = panel_class.replace('-', '_')
    buttons_list = get_buttons_list(file_name, mode)
    
    if not buttons_list:
        return ''
    
    buttons_titles = [
        [BUTTONS_TITLES.get(button_name, '')
          for button_name in buttons_names]
        for buttons_names in buttons_list
    ]

    
    return render_partial_template(
        'blocks/panel.html',
        panel_class=panel_class,
        buttons_list=buttons_list,
        buttons_titles=buttons_titles,
        additional_panel_class=additional_panel_class,
        **kwargs,
    )


def render_paragraph_number_inputs(mode, paragraph1='', paragraph2=''):
    """
    Render paragraph number input controls for the given mode.

    str `mode` - application mode ("0", "1", or "2");
    int or str `paragraph1` - initial paragraph number for the first text;
    int or str `paragraph2` - initial paragraph number for the second text.

    return Markup - rendered HTML for paragraph number inputs.
    """

    return render_partial_template(
        'blocks/paragraph_number_inputs.html',
        mode=mode,
        paragraph1=paragraph1,
        paragraph2=paragraph2,
    )


def get_page_by_paragraph(paragraph):
    """
    Calculate the 1-based page number containing a given paragraph index.

    int `paragraph` - 1-based paragraph number.

    return int - corresponding page number.
    """
    page = paragraph // PARAGRAPHS_PER_PAGE
    page += bool(paragraph % PARAGRAPHS_PER_PAGE)
    return page


def get_pages_count(text1, text2):
    """
    Compute the total number of pages across two aligned texts.

    str or None `text1` - first text content;
    str or None `text2` - second text content.

    return int or None - total page count, or None if either text is missing.
    """

    if None in [text1, text2]:
        return None
    
    max_paragraphs_count = max(
        text1.count('\n')+1,
        text2.count('\n')+1
    )

    pages_count = get_page_by_paragraph(max_paragraphs_count)

    return pages_count


def get_existing_page(text1, text2, page):
    """
    Validate and clamp a requested page number to the `[1, max_page]` range.
    Returns `page` unchanged if either text is `None`, or `1` if `page` is non-numeric or less than 1.

    str or None `text1` - first text content;
    str or None `text2` - second text content;
    int or str `page` - requested page number.

    return int or str - clamped page number.
    """

    if None in [text1, text2]:
        return page

    if not str(page).isnumeric():
        return 1

    page = int(page)

    if page < 1:
        return 1
    
    max_page = get_pages_count(text1, text2)

    if page > max_page:
        return max_page
    
    return page


def get_first_last_paragraphs(text1, text2, page):
    """
    Compute the start and end paragraph indices for a given page.

    str `text1` - first text content;
    str `text2` - second text content;
    int `page` - target page number.

    return tuple of (int, int) - `(first_paragraph, last_paragraph)` slice bounds.
    """

    max_page = get_existing_page(text1, text2, page)

    if page > max_page:
        return get_first_last_paragraphs(text1, text2, max_page)

    first_paragraph = page * PARAGRAPHS_PER_PAGE - PARAGRAPHS_PER_PAGE

    max_number_of_paragraphs = max(
        len(text1.split('\n')[first_paragraph:page*PARAGRAPHS_PER_PAGE]),
        len(text2.split('\n')[first_paragraph:page*PARAGRAPHS_PER_PAGE])
    )

    last_paragraph = first_paragraph + max_number_of_paragraphs

    return first_paragraph, last_paragraph


def render_progress(mode, text1, text2, page=1, bookmark='∅'):
    """
    Render the reading/alignment progress bar and bookmark indicator.

    str `mode` - application mode ("0", "1", or "2");
    str or None `text1` - first text content;
    str or None `text2` - second text content;
    int `page` - current page number (used in mode "2");
    int or str `bookmark` - current bookmark value or placeholder symbol.

    return Markup or str - rendered progress HTML, or empty string when `mode == "0"`.
    """
    if mode == '0':
        return ''
    
    paragraphs_count = max(
        len(str(text1).split('\n')) if text1 else 0,
        len(str(text2).split('\n')) if text2 else 0,
    )
    
    if mode == '1':
        min_percent = 0
        max_percent = 100

        bookmark = '1'
    elif mode == '2': 

        first_paragraph, last_paragraph = get_first_last_paragraphs(text1, text2, page)
        
        total_texts_length = len(str(text1)) + len(str(text2))
        total_texts_length = total_texts_length if total_texts_length else 1

        min_percent = len('\n'.join(str(text1).split('\n')[0:first_paragraph]))
        min_percent += len('\n'.join(str(text2).split('\n')[0:first_paragraph]))
        min_percent = round(min_percent / total_texts_length * 100)

        max_percent = len('\n'.join(str(text1).split('\n')[0:last_paragraph]))
        max_percent += len('\n'.join(str(text2).split('\n')[0:last_paragraph]))
        max_percent = round(max_percent / total_texts_length * 100)

    bookmark = bookmark if bookmark else '∅'

    return render_partial_template(
        'blocks/progress.html',
        mode=mode,
        paragraphs_count=paragraphs_count,
        min_percent=min_percent,
        max_percent=max_percent,
        bookmark=bookmark,
    )


def render_pagination(mode, current_page=None, pages_count=None):
    """
    Render pagination controls when in bilingual mode ("2").

    str `mode` - application mode ("0", "1", or "2");
    int or None `current_page` - active page number;
    int or None `pages_count` - total number of pages.

    return Markup or str - rendered pagination HTML, or empty string if `mode != "2"`.
    """

    if mode != '2':
        return ''
    
    return render_partial_template(
        'blocks/pagination.html',
        current_page=current_page,
        pages_count=pages_count,
    )


def render_bilingual_paragraphs(text1, text2, page, lang1, lang2, bookmark=''):
    """
    Render side-by-side bilingual paragraphs for the requested page.

    str `text1` - first text content;
    str `text2` - second text content;
    int `page` - page number to render;
    str `lang1` - language code of the first text;
    str `lang2` - language code of the second text;
    int or str `bookmark` - active bookmark paragraph number.

    return Markup - rendered HTML for bilingual paragraphs.
    """

    first_paragraph, last_paragraph = get_first_last_paragraphs(text1, text2, page)

    paragraphs1 = text1.split('\n')
    paragraphs2 = text2.split('\n')

    length_difference = len(paragraphs1) - len(paragraphs2)
    
    if length_difference < 0:
        paragraphs1 += [''] * -length_difference
    elif length_difference > 0:
        paragraphs2 += [''] * length_difference

    return render_partial_template(
        'blocks/bilingual_paragraphs.html',
        paragraphs1=paragraphs1,
        paragraphs2=paragraphs2,
        lang1=lang1,
        lang2=lang2,
        first_paragraph=first_paragraph,
        last_paragraph=last_paragraph,
        bookmark=bookmark,
    )


def render_storage_items(mode, storage_items, value_key, heading):
    """
    Render a list of stored project items (such as bookmarks or illustrations) on the home screen.

    str `mode` - application mode ("0", "1", or "2");
    list `storage_items` - items containing `path1`, `path2`, and `value` (page/date or illustration count);
    str `value_key` - attribute key name (e.g. "bookmark" or "illustrations");
    str `heading` - section heading text.

    return Markup or str - rendered HTML list, or empty string if `mode != "0"` or `storage_items` is empty.
    """

    if (mode != '0') or (not storage_items):
        return ''
    
    return render_partial_template(
        'blocks/storage_items.html',
        storage_items=storage_items,
        value_key=value_key,
        heading=heading,
        languages=LANGUAGES,
    )


def render_home_screen(mode):
    """
    Render the home screen with saved bookmarks and illustrations lists in mode "0".

    str `mode` - application mode ("0", "1", or "2");

    return Markup or str - rendered home screen HTML, or empty string if `mode != "0"`.
    """
    if mode != '0':
        return ''
    
    bookmarks_list = render_storage_items(
        mode=mode,
        storage_items=storage.projects_with_attribute('bookmark'),
        value_key='bookmark',
        heading='🔖 Bookmarks',
    )
    
    illustrations_list = render_storage_items(
        mode=mode,
        storage_items=storage.projects_with_attribute('illustrations'),
        value_key='illustrations',
        heading='🖼️ Illustrations',
    )

    return render_partial_template(
        'blocks/home_screen.html',
        storage_items_panel=bookmarks_list + illustrations_list,
    )


def render_monongual_paragraph(text, lang):
    """
    Render a single-language text view for mode "1".

    str `text` - text content;
    str `lang` - language code of the text.

    return Markup - rendered HTML for the monolingual text.
    """

    return render_partial_template(
        'blocks/monolingual_paragraph.html',
        text=text,
        lang=lang,
    )


def get_all_absolute_parts(path_str):
    """
    Return all ancestor and self resolved paths from filesystem root down to `path_str`.

    str `path_str` - filesystem path.

    return list of str - ordered absolute paths from root to target path.
    """
    
    p = Path(path_str).resolve()
    return [str(parent) for parent in [p, *p.parents]][::-1]


def escape_paths(paths):
    """
    Escape filesystem paths to ASCII using `unicode_escape` for safe embedding in HTML/JSON.

    list of str `paths` - list of filesystem paths.

    return list of str - ASCII-escaped path strings.
    """

    return [path.encode('unicode_escape').decode('ascii') for path in paths]


def render_sidebar_templates(mode):
    """
    Render sidebar template blocks when in single-text mode ("1").

    str `mode` - application mode ("0", "1", or "2");

    return Markup or str - rendered sidebar templates HTML, or empty string if `mode != "1"`.
    """
    if mode != '1':
        return ''

    return render_partial_template(
        'blocks/sidebar_templates.html',
        button_titles=BUTTONS_TITLES,
    )


@app.route('/open_explorer', methods=['POST'])
def render_explorer():
    """
    Flask route (`/open_explorer`) that inspects a path and renders the file/folder explorer view.

    return Response - JSON response containing `status` and rendered `template` HTML.
    """

    side = request.json.get('side')
    path = request.json.get('path')

    response = {
        'status': 'Folder_found',
        'template': '',
    }

    if os.path.isfile(path):
        response['status'] = 'File_found'
    elif not os.path.isdir(path):
        response['status'] = 'Invalid_path'
    else:
        upstream_absolute_paths = get_all_absolute_parts(path)
        path = Path(path)
        upstream_folders = path.parts
        downstream_elements = sorted(os.listdir(path))

        downstream_folders = []
        downstream_files = []

        downstream_folders_absolute_paths = []
        downstream_files_absolute_paths = []

        for element in downstream_elements:
            absolute_path = str(path / element)
            if os.path.isdir(absolute_path):
                downstream_folders_absolute_paths.append(absolute_path)
                downstream_folders.append(element)
            else:
                downstream_files_absolute_paths.append(absolute_path)
                downstream_files.append(element)

        response['template'] = render_partial_template(
            'blocks/explorer.html',
            side=side,
            path=path,
            original_path=request.json.get('original_path').encode('unicode_escape').decode('ascii'),
            upstream_folders=upstream_folders,
            upstream_absolute_paths=escape_paths(upstream_absolute_paths),
            downstream_folders=downstream_folders,
            downstream_folders_absolute_paths=escape_paths(downstream_folders_absolute_paths),
            downstream_files=downstream_files,
            downstream_files_absolute_paths=escape_paths(downstream_files_absolute_paths),
        )

    return jsonify(response)


@app.route('/set_bookmark', methods=['POST'])
def set_bookmark():
    """
    Flask route (`/set_bookmark`) that saves bookmark and language attributes for a project.

    return Response - JSON response with `{"status": "success"}`.
    """

    text1_path = request.json.get('text1_path')
    text2_path = request.json.get('text2_path')
    bookmark = request.json.get('bookmark')
    lang1 = request.json.get('lang1')
    lang2 = request.json.get('lang2')
    storage.set_attribute(text1_path, text2_path, 'bookmark', bookmark, set_date=True)
    storage.set_attribute(text1_path, text2_path, 'lang1', lang1, set_date=False)
    storage.set_attribute(text1_path, text2_path, 'lang2', lang2, set_date=False)
    return jsonify({'status': 'success'})


@app.route('/unset_bookmark', methods=['POST'])
def unset_bookmark():
    """
    Flask route (`/unset_bookmark`) that removes bookmark, language, and date attributes for a project.

    return Response - JSON response with `{"status": "success"}`.
    """

    text1_path = request.json.get('text1_path')
    text2_path = request.json.get('text2_path')
    storage.unset_attribute(text1_path, text2_path, 'bookmark', unset_langs=True, unset_date=True)
    return jsonify({'status': 'success'})


def guess_lang(file_name):
    """
    Infer a language code from the trailing underscore segment of a filename.

    str `file_name` - file path or name.

    return str - matched language code from `LANGUAGES`, or `"--"` if not found.
    """

    guessed_lang = file_name[:file_name.rfind('.')].split('_')[-1]

    if guessed_lang in LANGUAGES:
        return guessed_lang

    return '--'

@app.route('/', methods=['POST', 'GET'])
def index():
    """
    Flask route (`/`) handling GET/POST requests to load texts/files and render the main editor / home page.

    return str - rendered `index.html` page.
    """

    if request.method == 'GET':
        text1 = None
        text2 = None
        text1_path = request.values.get('text1_path') or ROOT_DIRECTORY
        text2_path = request.values.get('text2_path') or ROOT_DIRECTORY

        lang1 = request.values.get('lang1', '--')
        lang1 = guess_lang(text1_path) if lang1 == '--' else lang1
        lang2 = request.values.get('lang2', '--')
        lang2 = guess_lang(text2_path) if lang2 == '--' else lang2

        page = request.values.get('page', -1)
    else:
        text1 = request.json.get('text1', None)
        text2 = request.json.get('text2', None)
        text1_path = request.json.get('text1_path') or ROOT_DIRECTORY
        text2_path = request.json.get('text2_path') or ROOT_DIRECTORY
        lang1 = request.json.get('lang1', guess_lang(text1_path))
        lang2 = request.json.get('lang2', guess_lang(text2_path))

        lang1 = request.json.get('lang1', '--')
        lang1 = guess_lang(text1_path) if lang1 == '--' else lang1
        lang2 = request.json.get('lang2', '--')
        lang2 = guess_lang(text2_path) if lang2 == '--' else lang2

        page = request.json.get('page', -1)
    
    if type(text1) != str and not text1 and os.path.isfile(text1_path):
        with open(text1_path, 'r', encoding='utf-8') as file:
            text1 = file.read()
    
    if type(text2) != str and not text2 and os.path.isfile(text2_path):
        with open(text2_path, 'r', encoding='utf-8') as file:
            text2 = file.read()

    mode = get_mode(text1, text2)
    
    bookmark = storage.get_attribute_value(text1_path, text2_path, 'bookmark') if mode == '2' else ''
    with_bookmark = bookmark and bookmark.isnumeric()
    bookmark = int(bookmark) if with_bookmark else ''

    if text1_path and text2_path and with_bookmark and (page == -1):
        page = get_page_by_paragraph(bookmark)
    else:
        page = get_existing_page(text1, text2, page)

    pages_count = get_pages_count(text1, text2)

    page_config = {}
    page_config['paragraph_number_inputs'] = render_paragraph_number_inputs(mode, paragraph1=bookmark)
    page_config['progress'] = render_progress(mode, text1, text2, page, bookmark)

    if mode == '2':
        paragraphs = render_bilingual_paragraphs(text1, text2, page, lang1, lang2, bookmark)
        page_config['pagination'] = render_pagination(mode, page, pages_count)
    elif mode == '1':
        page_config['search_replace_inputs'] = render_partial_template('blocks/search_replace_inputs.html')
        
        if text1:
            paragraphs = render_monongual_paragraph(text1, lang1)
        else:
            paragraphs = render_monongual_paragraph(text2, lang2)

    else:
        paragraphs = ''
    

    hash = storage.project_hash(text1_path, text2_path) if mode == '2' else None
    cover_path = storage.get_cover_path(hash) if page == 1 else None

    cover_HTML = f'<img class="cover-preview" src="{cover_path}">' if cover_path else ''

    return render_template(
        'index.html',
        text1=text1,
        text2=text2,
        lang1=lang1,
        lang2=lang2,
        text1_path=text1_path.replace('/', os.sep).replace('\\', os.sep),
        text2_path=text2_path.replace('/', os.sep).replace('\\', os.sep),
        hash=hash,
        cover_HTML=cover_HTML,
        page=page,
        mode=mode,
        languages=LANGUAGES,
        root_folder=ROOT_DIRECTORY,
        central_panel=render_panel(
            panel_class='central-panel',
            mode=mode,
        ),
        upper_panel=render_panel(
            panel_class='upper-panel',
            mode=mode,
            page_config=page_config,
            additional_panel_class='horizontal-panel',
        ),
        paragraphs=paragraphs,
        footer=render_panel(
            panel_class='footer',
            mode=mode,
            page_config=page_config,
        ),
        sidebar_templates=render_sidebar_templates(mode),
        paragraphs_per_page=PARAGRAPHS_PER_PAGE,
        home_screen=render_home_screen(mode),
        dark_mode=DARK_MODE,
    )


@app.route('/open_settings', methods=['GET', 'POST'])
def open_settings():
    """
    Flask route (`/open_settings`) that reads `config.json` and returns the rendered Settings panel.

    return Response - JSON response containing rendered settings HTML `template`.
    """

    with open(CONFIG_JSON_PATH, 'r') as file:
        config = json.load(file)
    
    return jsonify({
        'template': render_partial_template(
            'blocks/settings.html',
            config=config,
        )
    })


def trigger_reloader():
    """
    Touch the current script file after a short delay to trigger Werkzeug/Flask auto-reloader.

    return None.
    """

    sleep(0.5)
    os.utime(__file__, None)


@app.route('/update_settings', methods=['GET', 'POST'])
def update_settings():
    """
    Flask route (`/update_settings`) that validates and persists updated settings to `config.json` and restarts the server.

    return Response - JSON response with `status` and `message`.
    """

    new_config = {}

    new_config['root_directory'] = request.json.get('root_directory', ROOT_DIRECTORY)
    new_config['paragraphs_per_page'] = request.json.get('paragraphs_per_page', PARAGRAPHS_PER_PAGE)
    new_config['dark_mode'] = request.json.get('dark_mode', DARK_MODE)

    if not os.path.isdir(new_config['root_directory']):
        new_config['root_directory'] = 'default'

    if not new_config['paragraphs_per_page'].isnumeric():
        new_config['paragraphs_per_page'] = PARAGRAPHS_PER_PAGE

    if new_config['dark_mode'] not in ['no', 'yes']:
        new_config['dark_mode'] = DARK_MODE

    with open(CONFIG_JSON_PATH, 'w') as file:
        json.dump(new_config, file, indent=4)

    threading.Thread(target=trigger_reloader).start()

    return jsonify({'status': 'success', 'message': 'Settings saved, server is restarting...'})
    

@app.route('/save_book', methods=['GET', 'POST'])
def save_file():
    """
    Flask route (`/save_book`) that writes text content to a target file path in UTF-8.

    return tuple - `(json_str, status_code, headers)` JSON response indicating success.
    """

    book_address = request.json.get('bookAddress')
    text = request.json.get('text')

    with open(book_address, 'w', encoding='utf-8') as file:
        file.write(text)
    
    return json.dumps({'success': True}), 200, {'ContentType':'application/json'}


@app.route('/save_assets', methods=['GET', 'POST'])
def save_assets():
    """
    Flask route (`/save_assets`) that packages source texts, metadata, and illustrations into a ZIP archive in `DOWNLOADS_DIRECTORY`.

    return tuple - `(json_str, status_code, headers)` JSON response indicating success.
    """

    text1_path = request.json.get('text1_path')
    text2_path = request.json.get('text2_path')
    lang1 = request.json.get('lang1')
    lang2 = request.json.get('lang2')
    file_name = request.json.get('file_name')

    hash = storage.project_hash(text1_path, text2_path)
    illustrations_folder = f'{SCRIPT_DIRECTORY}/static/storage/{hash}/illustrations'
    bookmark = storage.get_attribute_value(text1_path, text2_path, 'bookmark')

    meta_data = f'lang1: {lang1}\nlang2: {lang2}'
    meta_data += f'\nbookmark: {bookmark}' if bookmark else ''

    zip_path = f'{DOWNLOADS_DIRECTORY}/{file_name}'

    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        zipf.write(text1_path, arcname=os.path.basename(text1_path))
        zipf.write(text2_path, arcname=os.path.basename(text2_path))

        zipf.writestr('meta_data.txt', meta_data)

        for root, dirs, files in os.walk(illustrations_folder):
            for file in files:
                full_path = os.path.join(root, file)

                relative_path = os.path.relpath(full_path, start=os.path.dirname(illustrations_folder))
                zipf.write(full_path, arcname=relative_path)

    return json.dumps({'success': True}), 200, {'ContentType':'application/json'}


@app.route('/save_txt', methods=['GET', 'POST'])
def save_txt():
    """
    Flask route (`/save_txt`) that exports bilingual texts into a `.txt` file in `DOWNLOADS_DIRECTORY`.

    return tuple - `(json_str, status_code, headers)` JSON response indicating success.
    """

    text1 = request.json.get('text1')
    text2 = request.json.get('text2')
    file_name = request.json.get('file_name')
    book_address = f'{DOWNLOADS_DIRECTORY}/{file_name}'

    bilingual_formats.save_bilingual_txt(text1, text2, book_address)
    
    return json.dumps({'success': True}), 200, {'ContentType':'application/json'}


@app.route('/save_fb2', methods=['GET', 'POST'])
def save_fb2():
    """
    Flask route (`/save_fb2`) that exports bilingual texts, cover, and illustrations into an `.fb2` file in `DOWNLOADS_DIRECTORY`.

    return tuple - `(json_str, status_code, headers)` JSON response indicating success.
    """

    text1 = request.json.get('text1')
    text2 = request.json.get('text2')
    lang1 = request.json.get('lang1')
    lang2 = request.json.get('lang2')
    text1_path = request.json.get('text1_path')
    text2_path = request.json.get('text2_path')
    file_name = request.json.get('file_name')

    book_address = f'{DOWNLOADS_DIRECTORY}/{file_name}'

    hash = storage.project_hash(text1_path, text2_path)
    cover_path = storage.get_cover_path(hash)
    cover_path = f'{SCRIPT_DIRECTORY}/{cover_path}' if cover_path else ''

    illustrations_folder = f'{SCRIPT_DIRECTORY}/static/storage/{hash}/illustrations'

    bilingual_formats.save_bilingual_fb2(
        text1,
        text2, 
        output_file_address=book_address, 
        cover_address=cover_path,
        pics_folder=illustrations_folder, 
        src_lang=lang1,
        lang=lang2,
        book_id=hash
    )
    
    return json.dumps({'success': True}), 200, {'ContentType':'application/json'}


@app.route('/save_epub', methods=['GET', 'POST'])
def save_epub():
    """
    Flask route (`/save_epub`) that exports bilingual texts, cover, and illustrations into an `.epub` file in `DOWNLOADS_DIRECTORY`.

    return tuple - `(json_str, status_code, headers)` JSON response indicating success.
    """

    text1 = request.json.get('text1')
    text2 = request.json.get('text2')
    lang1 = request.json.get('lang1')
    lang2 = request.json.get('lang2')
    text1_path = request.json.get('text1_path')
    text2_path = request.json.get('text2_path')
    file_name = request.json.get('file_name')

    book_address = f'{DOWNLOADS_DIRECTORY}/{file_name}'

    hash = storage.project_hash(text1_path, text2_path)
    cover_path = storage.get_cover_path(hash)
    cover_path = f'{SCRIPT_DIRECTORY}/{cover_path}' if cover_path else ''

    illustrations_folder = f'{SCRIPT_DIRECTORY}/static/storage/{hash}/illustrations'

    bilingual_formats.save_bilingual_epub(
        text1,
        text2,
        output_file_address=book_address, 
        cover_address=cover_path,
        pics_folder=illustrations_folder, 
        lang1=lang1,
        lang2=lang2,
        book_id=hash
    )
    
    return json.dumps({'success': True}), 200, {'ContentType':'application/json'}


@app.route('/backup', methods=['GET', 'POST'])
def backup():
    """
    Flask route (`/backup`) that writes `-dump.txt` backup copies for non-empty texts with paths.

    return tuple - `(json_str, status_code, headers)` JSON response indicating success.
    """

    text1 = request.json.get('text1', None)
    text2 = request.json.get('text2', None)
    text1_path = request.json.get('text1_path', None)
    text2_path = request.json.get('text2_path', None)

    for text, text_path in [(text1, text1_path), (text2, text2_path)]:
        print(text_path)
        if text and text_path:
            text_path = text_path.split('.')[0] + '-dump.txt'

            with open(text_path, 'w', encoding='utf-8') as file:
                file.write(text)
    
    return json.dumps({'success': True}), 200, {'ContentType':'application/json'}


@app.route('/mojify', methods=['GET', 'POST'])
def mojify():
    """
    Flask route (`/mojify`) that runs sentence/paragraph alignment (`fast_mojification.fast_mojify`) and returns mojified texts and alignment image path.

    return tuple - `(json_str, status_code, headers)` JSON response with `text1`, `text2`, and `image_path`.
    """

    text1_path = request.json.get('text1_path')
    text2_path = request.json.get('text2_path')
    hash = storage.project_hash(text1_path, text2_path)

    project_folder = f'{STORAGE_DIRECTORY}/{hash}'

    if not os.path.isdir(project_folder):
        os.mkdir(project_folder)

    db_path = f'{project_folder}/alignment.db'
    image_path = f'{project_folder}/alignment.png'

    text1, text2 = fast_mojification.fast_mojify(
        text1=request.json.get('text1'),
        text2=request.json.get('text2'),
        lang1=request.json.get('lang1'),
        lang2=request.json.get('lang2'),
        db_path=db_path,
        image_path=image_path,
        text1_split_method=request.json.get('text1_split_method', 'splitter'),
        text2_split_method=request.json.get('text2_split_method', 'splitter'),
        text1_period_marks=request.json.get('text1_period_marks', None),
        text2_period_marks=request.json.get('text2_period_marks', None),
        batch_size=request.json.get('batch_size', 200),
        batch_count=request.json.get('batch_count', 1),
        resolve_conflicts=request.json.get('resolve_conflicts') == 'True',
        demojify_first=True
    )

    response = {
        'text1': text1,
        'text2': text2,
        'image_path': image_path,
    }
    
    return json.dumps(response), 200, {'ContentType':'application/json'}


@app.route('/demojify', methods=['GET', 'POST'])
def demojify():
    """
    Flask route (`/demojify`) that removes emojis from both mojified texts.

    return tuple - `(json_str, status_code, headers)` JSON response with `text1` and `text2`.
    """

    response = {
        'text1': fast_mojification.demojify(request.json.get('text1')),
        'text2': fast_mojification.demojify(request.json.get('text2')),
    }

    return json.dumps(response), 200, {'ContentType':'application/json'}


@app.route('/upload_illustrations', methods=['POST'])
def upload_illustrations():
    """
    Flask route (`/upload_illustrations`) that saves uploaded illustration files to the project's storage folder and updates count metadata.

    return Response - JSON response with `status` (`"done"`) and uploaded file `count`.
    """

    text1_path = request.form.get('text1_path')
    text2_path = request.form.get('text2_path')
    hash = storage.project_hash(text1_path, text2_path)
   
    project_folder = f'{STORAGE_DIRECTORY}/{hash}'
    if not os.path.isdir(project_folder):
        os.mkdir(project_folder)

    illustrations_folder = f'{project_folder}/illustrations'
    if not os.path.isdir(illustrations_folder):
        os.mkdir(illustrations_folder)

    illustrations = request.files.getlist('illustrations')

    for file in illustrations:
        if file.filename:
            file.save(os.path.join(illustrations_folder, file.filename))
    
    storage.set_attribute(text1_path, text2_path, 'illustrations', len(os.listdir(illustrations_folder)))

    print('len(illustrations):', len(illustrations))
    return jsonify({'status': 'done', 'count': len(illustrations)})


@app.route('/remove_illustrations', methods=['POST'])
def remove_illustrations():
    """
    Flask route (`/remove_illustrations`) that deletes all stored illustrations for a project and clears its `illustrations` attribute.

    return Response - JSON response with `{"status": "success"}`.
    """

    text1_path = request.json.get('text1_path')
    text2_path = request.json.get('text2_path')

    hash = storage.project_hash(text1_path, text2_path)
    illustrations_folder = f'{SCRIPT_DIRECTORY}/static/storage/{hash}/illustrations'

    if (os.path.isdir(illustrations_folder)):
        for file in os.listdir(illustrations_folder):
            os.remove(f'{illustrations_folder}/{file}')
        
        os.rmdir(illustrations_folder)

    storage.unset_attribute(text1_path, text2_path, 'illustrations', unset_langs=False, unset_date=True)

    return jsonify({'status': 'success'})


def render_illustrations_renaming(text1_path, text2_path):
    """
    Render the UI panel for renaming `.png` illustrations belonging to a project.

    str `text1_path` - path to the first text file;
    str `text2_path` - path to the second text file.

    return Markup or str - rendered renaming panel HTML, or empty string if no `.png` illustrations exist.
    """

    hash = storage.project_hash(text1_path, text2_path)
    illustrations_folder = f'{SCRIPT_DIRECTORY}/static/storage/{hash}/illustrations'
    if (not os.path.isdir(illustrations_folder)):
        return ''

    illustration_names = [file_name[:-4] for file_name in os.listdir(illustrations_folder)
                          if file_name.endswith('.png')]
    if (not illustration_names):
        return ''

    return render_partial_template(
        'blocks/illustrations_renaming.html',
        illustration_names=illustration_names,
        project=hash,
    )


@app.route('/open_illustrations_renaming_panel', methods=['POST'])
def open_illustrations_renaming_panel():
    """
    Flask route (`/open_illustrations_renaming_panel`) that returns the rendered illustration renaming panel HTML.

    return Response - JSON response containing rendered `template` HTML.
    """

    return jsonify({
        'template': render_illustrations_renaming(
            request.json.get('text1_path'),
            request.json.get('text2_path')
        )
    })


@app.route('/rename_illustrations', methods=['POST'])
def rename_illustrations():
    """
    Flask route (`/rename_illustrations`) that renames project `.png` illustrations using a temporary folder to avoid name collisions.

    return Response - JSON response with `{"status": "success"}`.
    """

    text1_path = request.json.get('text1_path')
    text2_path = request.json.get('text2_path')
    renaming = request.json.get('renaming')

    hash = storage.project_hash(text1_path, text2_path)
    illustrations_folder = f'{SCRIPT_DIRECTORY}/static/storage/{hash}/illustrations'
    tmp_folder = f'{illustrations_folder}/tmp'

    if not os.path.isdir(tmp_folder):
        os.mkdir(tmp_folder)

    for old_name, new_name in renaming.items():
        os.rename(
            f'{illustrations_folder}/{old_name}.png',
            f'{tmp_folder}/{new_name}.png',
        )
    
    for old_name, new_name in renaming.items():
        os.rename(
            f'{tmp_folder}/{new_name}.png',
            f'{illustrations_folder}/{new_name}.png',
        )

    os.rmdir(tmp_folder)

    return jsonify({'status': 'success'})


@app.route('/remove_illustration', methods=['POST'])
def remove_illustration():
    """
    Flask route (`/remove_illustration`) that deletes a single illustration file if it exists.

    return Response or tuple - JSON response with `{"status": "success"}`, or 404 error JSON if not found.
    """

    illustration_path = SCRIPT_DIRECTORY + str(request.json.get('illustration_path'))

    if os.path.isfile(illustration_path):
        os.remove(illustration_path)
        return jsonify({'status': 'success'})
    
    return jsonify({'status': 'error', 'message': 'File not found'}), 404


@app.route('/dot_unambiguous_yos', methods=['GET', 'POST'])
def dot_unambiguous_yos():
    """
    Flask route (`/dot_unambiguous_yos`) that restores unambiguous Cyrillic `ё` characters in text.

    return tuple - `(json_str, status_code, headers)` JSON response with updated `text`.
    """

    text = request.json.get('text')

    response = {
        'text': yoditor.recover_yo_sure(text),
    }
    
    return json.dumps(response), 200, {'ContentType':'application/json'}


@app.route('/get_language_alphabet', methods=['GET', 'POST'])
def get_language_alphabet():
    """
    Flask route (`/get_language_alphabet`) that returns the sorted character alphabet for a requested language.

    return tuple - `(json_str, status_code, headers)` JSON response with `alphabet` string.
    """

    lang = request.json.get('lang')

    response = {
        'alphabet': ''.join(sorted(alphabets.get_alphabet(lang))),
    }
    
    return json.dumps(response), 200, {'ContentType':'application/json'}


@app.route('/escape_unambiguous_yes', methods=['GET', 'POST'])
def escape_unambiguous_yes():
    """
    Flask route (`/escape_unambiguous_yes`) that escapes unambiguous `е`/`ё` characters according to `yoditor` rules.

    return tuple - `(json_str, status_code, headers)` JSON response with updated `text`.
    """

    text = request.json.get('text')

    response = {
        'text': yoditor.escape_ye_sure(text),
    }
    
    return json.dumps(response), 200, {'ContentType':'application/json'}


@app.route('/unescape_unambiguous_yes', methods=['GET', 'POST'])
def unescape_unambiguous_yes():
    """
    Flask route (`/unescape_unambiguous_yes`) that unescapes previously escaped `е`/`ё` characters in text.

    return tuple - `(json_str, status_code, headers)` JSON response with updated `text`.
    """

    text = request.json.get('text')

    response = {
        'text': yoditor.unescape_ye_sure(text),
    }
    
    return json.dumps(response), 200, {'ContentType':'application/json'}


@app.route('/get_ambiguous_yos', methods=['GET', 'POST'])
def get_ambiguous_yos():
    """
    Flask route (`/get_ambiguous_yos`) that finds ambiguous `ё` candidates in text against `yo_unsure.txt`.

    return tuple - `(json_str, status_code, headers)` JSON response with `ambiguous_yos`.
    """

    text = request.json.get('text')
    yobase_path = SCRIPT_DIRECTORY + '/utils/yobase/yo_unsure.txt'

    with open(yobase_path, 'r', encoding='utf-8') as file:
        yobase = [line.strip() for line in file]

    response = {
        'ambiguous_yos': yoditor.yobase_text_intersection(yobase, text),
    }
    
    return json.dumps(response), 200, {'ContentType':'application/json'}


storage.garbage_collection()


def hard_restart():
    """
    Touch the current script file after a short delay to trigger a server reload.

    return None - no return value.
    """

    sleep(0.3)
    os.utime(__file__, None)


@app.route('/restart', methods=['POST'])
def restart_app():
    """
    Flask route (`/restart`) that spawns a background thread to restart the server.

    return Response - JSON response with `status` (`"restarting"`) and `message`.
    """

    threading.Thread(target=hard_restart).start()

    return jsonify(
        {'status': 'restarting', 'message': 'Restarting...'}
    )


if __name__ == '__main__':
    if not os.environ.get('WERKZEUG_RUN_MAIN'):
        webbrowser.open_new('http://127.0.0.1:2000/')

    app.run(port=2000, debug=False, use_reloader=True)