#!/usr/bin/env python3
"""Готовит исходный проект (EffectCraft) к сборке AI Анимации. Запускается перед сборкой (studio/build/package.sh).

Исходный код в репозитории лежит БЕЗ наших правок — как в storytold/effectcraft (ревизия в studio/UPSTREAM),
кроме веб-приложения (apps/effectcraft-web: мост страницы, шрифты, файлы на сервере). Всё остальное, чем
AI Анимация отличается внутри редактора, — точечные замены ниже; они делаются в рабочей копии на машине сборки.
Если исходный проект изменил место, которое мы правим, сборка остановится здесь и назовёт его.

Переводы: меню по-русски есть в исходном проекте; панели — studio/i18n/ru.tsv, названия эффектов —
studio/i18n/ru-effects.tsv, сообщения программы — studio/bridge/toasts.rs.

Повторный запуск ничего не портит: сделанная замена распознаётся и пропускается.
"""
import pathlib
import re
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
NAME = 'AI Анимация'
UPSTREAM_NAME = 'EffectCraft'
done = []


def stop(path, what, detail):
    sys.exit(f'prepare.py: {path}: «{what}» — {detail}. Исходный проект изменил это место: поправьте studio/build/prepare.py.')


def edit(path, old, new, what, count=1):
    p = ROOT / path
    s = p.read_text(encoding='utf-8')
    grows = old in new  # замена дописывает к старому тексту: сделана, если новый текст уже есть
    if (new in s) if grows else (old not in s and (not new or new in s)):
        done.append(f'= {what}')
        return
    if s.count(old) != count:
        stop(path, what, f'ожидалось {count} вхождений, найдено {s.count(old)}')
    p.write_text(s.replace(old, new), encoding='utf-8')
    done.append(f'+ {what}')


def cut(path, start, end, new, what):
    """Заменяет текст от `start` до `end` (сам `end` остаётся)."""
    p = ROOT / path
    s = p.read_text(encoding='utf-8')
    if new in s:
        done.append(f'= {what}')
        return
    if s.count(start) != 1 or end not in s[s.index(start):]:
        stop(path, what, 'не найдены границы места')
    a = s.index(start)
    b = s.index(end, a + len(start))
    p.write_text(s[:a] + new + s[b:], encoding='utf-8')
    done.append(f'+ {what}')


U = 'crates/ui-egui/src/'
G = 'crates/engine/src/'

# 1. Знак ArtCraft исходного проекта — товарный знак; изменённым версиям его лицензия велит его убрать.
#    В репозитории его нет; на его месте при сборке — наш знак.
brand = ROOT / 'docs/brand'
brand.mkdir(parents=True, exist_ok=True)
shutil.copyfile(ROOT / 'studio/web/apple-touch-icon.png', brand / 'artcraft-mark.png')
done.append('+ наш знак вместо знака ArtCraft')
for _f in ('framework.rs', 'lib.rs'):
    edit(U + _f, '../../../assets/app-icon/hicolor/128x128/apps/ai.storyteller.effectcraft.png', '../../../studio/web/apple-touch-icon.png', f'значок программы: {_f}')
edit(U + 'framework.rs', 'AppInfo { id: "effectcraft", name: "EffectCraft"', f'AppInfo {{ id: "effectcraft", name: "{NAME}"', 'название: framework.rs')
edit(U + 'channel.rs', 'LaunchIdentity::Stable => "EffectCraft",', f'LaunchIdentity::Stable => "{NAME}",', 'название: channel.rs')
edit(U + 'channel.rs', 'Report a problem: {}", effectcraft_engine::links::ISSUES', 'Сообщить об ошибке: {}", "кнопка с жуком"', 'название: без ссылки на чужие ошибки')

# 2. Русский интерфейс и 25 кадров в секунду с первого запуска.
edit(G + 'settings/prefs/sections.rs', 'language: String = "system".into(),', 'language: String = "ru".into(),', 'язык по умолчанию')
edit(G + 'cmd/comp.rs', 'rate_p(p).unwrap_or(FrameRate::FPS_29_97)', 'rate_p(p).unwrap_or(FrameRate::FPS_25)', '25 кадров в секунду: команда')
edit(U + 'panels/comp_settings.rs', '            fps: 29.97,\n', '            fps: 25.0,\n', '25 кадров в секунду: окно')
for _p in (G + 'render_queue.rs', G + 'settings/autosave.rs', G + 'cmd/file_more.rs', U + 'menus/frontend.rs'):
    edit(_p, '|| "Untitled Project".into()', '|| "Без названия".into()', f'«Без названия»: {_p}')
edit(U + 'menus/frontend.rs', 'format!("Untitled Project{suffix}.{ext}")', 'format!("Без названия{suffix}.{ext}")', '«Без названия»: сохранение')
edit(U + 'panels/unsaved.rs', '"Untitled Project.ecproj".into()', '"Без названия.ecproj".into()', '«Без названия»: заголовок')
edit(U + 'panels/unsaved.rs', 'format!("{app_name} - {document}{}"', 'format!("{app_name} — {document}{}"', 'заголовок вкладки')

# 3. Демопроект — без чужого названия.
edit(G + 'home/demo.rs', 'pub const MAIN_COMP: &str = "EffectCraft Intro";', 'pub const MAIN_COMP: &str = "Демо-ролик";', 'демо: название')
edit(G + 'home/demo.rs', '"Built with EffectCraft"', '"Сделано в AI Анимации"', 'демо: подпись', 2)
edit(G + 'home/demo.rs', '"EFFECTCRAFT"', '"МОУШН"', 'демо: заголовок', 2)
edit(G + 'home/demo.rs', '"MOTION GRAPHICS  ·  VISUAL EFFECTS  ·  PURE RUST"', '"АНИМАЦИЯ  ·  ЭФФЕКТЫ  ·  КОМПОЗИТИНГ"', 'демо: строка')

# 3a. Заголовок вкладки: имя проекта, без пути. (Просчёт H.264 в браузере чинит studio/build/wasm_threads.py.)
edit(U + 'panels/unsaved.rs', '    let doc = app.session.path.clone().unwrap_or_else(|| project_name(app));\n', '    let doc = project_name(app);\n', 'имя проекта в заголовке')

# 4. Меню «Справка»: только то, что работает без интернета.
for _l in ('  EffectCraft Help... | help.docs {"page":"help"} | F1\n', '  Scripting Help... | help.docs {"page":"scripting"}\n',
           '  Expression Reference... | help.docs {"page":"expressions"}\n', '  Effect Reference... | help.docs {"page":"effects"}\n',
           '  Online Tutorials... | help.onlineTutorials\n', '  Enable Logging | help.enableLogging\n', '  Reveal Logging File | help.revealLogFile\n',
           '  Join the ArtCraft Discord... | help.discord\n  Provide Feedback... | help.reportIssue\n  ---\n  ArtCraft Website | help.website\n'
           '  EffectCraft Home Page | help.appPage\n  EffectCraft on GitHub | help.github\n'):
    edit(G + 'menus.rs', _l, '', 'справка без интернета: ' + _l.strip().split(' | ')[0])

# 5. Шапка: вместо Discord, GitHub и сайта — «Все приложения» и «ИИ».
edit(U + 'hooks.rs', '/// Host hooks provided by the native app (file pickers etc.).\n', '/// Host hooks provided by the native app (file pickers etc.) and by the page.\n', 'крючки страницы: описание')
_h = (ROOT / (U + 'hooks.rs')).read_text(encoding='utf-8')
_m = re.search(r'pub struct Hooks \{\n', _h)
if not _m:
    stop(U + 'hooks.rs', 'крючки страницы', 'нет структуры Hooks')
edit(U + 'hooks.rs', 'pub struct Hooks {\n', 'pub struct Hooks {\n'
     '    /// AI Анимация: уйти на главную страницу со всеми приложениями.\n'
     '    pub go_home: Option<Box<dyn Fn()>>,\n'
     '    /// AI Анимация: меню «ИИ» страницы в этой точке холста.\n'
     '    pub ai_assist: Option<Box<dyn Fn(f32, f32)>>,\n', 'крючки страницы')
edit(U + 'header.rs', 'p.layout_no_wrap(tr("Discord").to_string(), Tokens::semibold(12.0), Color32::WHITE);', 'p.layout_no_wrap("Все приложения".to_string(), Tokens::semibold(12.0), t.text);', 'шапка: подпись')
edit(U + 'header.rs', '    let dc = Color32::from_rgb(0x58, 0x65, 0xf2);\n    p.rect_filled(discord, 13.0, if dresp.hovered() { dc.gamma_multiply(1.2) } else { dc });\n',
     '    let ink = app.tokens.text;\n    p.rect_filled(discord, 13.0, if dresp.hovered() { app.tokens.hover } else { app.tokens.field_bg });\n', 'шапка: спокойная кнопка')
edit(U + 'header.rs', 'vec2(14.0, 14.0)), Icon::Chat, Color32::WHITE);\n    if let Some(label) = label {\n        p.galley(pos2(discord.min.x + 30.0, cy - label.size().y / 2.0), label, Color32::WHITE);\n',
     'vec2(14.0, 14.0)), Icon::Grid, ink);\n    if let Some(label) = label {\n        p.galley(pos2(discord.min.x + 30.0, cy - label.size().y / 2.0), label, ink);\n', 'шапка: значок')
edit(U + 'header.rs', 'crate::a11y::button(&dresp, tr("Discord"), ui.is_enabled());', 'crate::a11y::button(&dresp, "Все приложения", ui.is_enabled());', 'шапка: имя кнопки')
edit(U + 'header.rs', '    if dresp.on_hover_text(tr("Join the ArtCraft community on Discord")).clicked() {\n        let _ = app.session.execute("help.discord", json!({}));\n    }\n',
     '    if dresp.on_hover_text("Вернуться на главную страницу со всеми приложениями").clicked()\n        && let Some(go) = app.hooks.go_home.as_ref()\n    {\n        go();\n    }\n', 'шапка: «Все приложения»')
cut(U + 'header.rs', 'fn community_links(app: &mut EffectcraftApp, ui: &mut egui::Ui, mut rx: f32, cy: f32) -> f32 {\n', '/// Appearance: Sync with System, Light, Dark',
    '''fn community_links(app: &mut EffectcraftApp, ui: &mut egui::Ui, rx: f32, cy: f32) -> f32 {
    // AI Анимация: меню помощника вместо ссылок наружу. Место то же (два значка), без переноса строки.
    if app.hooks.ai_assist.is_none() {
        return rx;
    }
    let t = app.tokens;
    let r = Rect::from_min_max(pos2(rx - 52.0, cy - 13.0), pos2(rx, cy + 13.0));
    let resp = ui.interact(r, egui::Id::unique("hdr-ai"), Sense::click());
    let fill = if resp.hovered() { t.accent_hover } else { t.accent };
    let ink = if t.kind == crate::theme::ThemeKind::Light { Color32::WHITE } else { Color32::from_rgb(0x0b, 0x12, 0x20) };
    let p = ui.painter();
    p.rect_filled(r, 13.0, fill);
    icons::paint(p, Rect::from_center_size(pos2(r.min.x + 16.0, cy), vec2(14.0, 14.0)), Icon::Sparkle, ink);
    p.text(pos2(r.min.x + 27.0, cy), egui::Align2::LEFT_CENTER, "ИИ", Tokens::semibold(12.0), ink);
    crate::a11y::button(&resp, "ИИ", ui.is_enabled());
    widgets::focus_outline(ui, &resp, &t);
    app.auto.add_response("header.ai", &resp, "AI assistant menu");
    let zoom = ui.ctx().zoom_factor();
    if resp.on_hover_text("ИИ для текста: переписать, сократить, перевести, варианты заголовка").clicked()
        && let Some(open) = app.hooks.ai_assist.as_ref()
    {
        open(r.min.x * zoom, (r.max.y + 6.0) * zoom);
    }
    r.min.x - 8.0
}

''', 'шапка: «ИИ»')

# 6. Стартовая страница и «О программе» — без чужого сообщества и ссылок наружу.
cut(U + 'panels/home.rs', '    // Community links at the foot (below the pages when the window is short).\n', '/// The Home page: the welcome, quick-start tiles', '    let _ = (x0, w, y);\n}\n\n', 'стартовая страница без ссылок')
edit(U + 'panels/home.rs', 'tr("Welcome to EffectCraft")', '"Добро пожаловать в AI Анимацию"', 'стартовая страница: приветствие')
edit(U + 'panels/dialogs.rs', 'ui.selectable_label(tab == i, *label)', 'ui.selectable_label(tab == i, tr(label))', '«О программе»: вкладки')
edit(U + 'panels/dialogs.rs', 'format!("Version {}  •  Motion graphics & VFX in pure Rust", crate::channel::version())', 'format!("Версия {}  •  анимация и композитинг в браузере", crate::channel::version())', '«О программе»: версия')
cut(U + 'panels/dialogs.rs', '    ui.label(tr("A clean-room, open-source compositor', 'fn comp_settings(app: &mut EffectcraftApp',
    '''    ui.label("Композиции, слои, ключевые кадры, эффекты, выражения, 3D-камеры и свет, очередь рендеринга — и помощник с ИИ на панели справа.");
    ui.add_space(8.0);
    ui.label("Основан на EffectCraft команды ArtCraft (MIT OR Apache-2.0).");
    ui.add_space(8.0);
    ui.label(egui::RichText::new("After Effects — товарный знак компании Adobe. AI Анимация не связана с Adobe.").small().color(t.text_faint));
    let _ = (app, cmd);
}

''', '«О программе»: текст')

# 7. Переводы там, где панели рисуют английские слова напрямую.
for _f, _old, _new, _n in (
    ('panels/effect_controls/rows.rs', 'Align2::LEFT_CENTER, &prop.name, Tokens::ui(12.0), t.text);', 'Align2::LEFT_CENTER, crate::i18n::tr(&prop.name), Tokens::ui(12.0), t.text);', 1),
    ('panels/effect_controls/rows.rs', 'Align2::LEFT_CENTER, &prop.name, Tokens::ui(12.0), t.text_dim);', 'Align2::LEFT_CENTER, crate::i18n::tr(&prop.name), Tokens::ui(12.0), t.text_dim);', 1),
    ('panels/effect_controls/rows.rs', 'Align2::LEFT_CENTER, &sg.name, Tokens::ui(12.0), t.text);', 'Align2::LEFT_CENTER, crate::i18n::tr(&sg.name), Tokens::ui(12.0), t.text);', 1),
    ('panels/effect_controls/rows.rs', '    if let ParamUi::Popup { options } = &prop.ui {\n        let widest', '    if let ParamUi::Popup { options } = &prop.ui {\n        let options: &Vec<String> = &options.iter().map(|o| crate::i18n::tr(o).to_string()).collect();\n        let widest', 1),
    ('panels/effect_controls/panel.rs', 'crate::i18n::tr("About...")', '"Инфо"', 1),
    ('panels/project.rs', '"type" => it.type_name().to_string(),', '"type" => crate::i18n::tr(it.type_name()).to_string(),', 1),
    ('panels/properties.rs', 'Align2::LEFT_CENTER, title, Tokens::semibold(12.0), t.text);', 'Align2::LEFT_CENTER, crate::i18n::tr(title), Tokens::semibold(12.0), t.text);', 1),
    ('panels/properties.rs', 'Align2::LEFT_CENTER, label, Tokens::ui(12.0), t.text);', 'Align2::LEFT_CENTER, crate::i18n::tr(label), Tokens::ui(12.0), t.text);', 1),
    ('panels/properties.rs', '(r.width() * 0.5).max(130.0)', '(r.width() * 0.5).max(150.0)', 1),
    ('panels/text_panels.rs', '"Click in the Composition panel to sample text {}", &[&label]', '"Click in the Composition panel to sample text {}", &[&crate::i18n::tr(label).to_lowercase()]', 1),
    ('panels/text_panels.rs', 'Align2::LEFT_CENTER, label, Tokens::ui(11.5), t.text_dim);', 'Align2::LEFT_CENTER, crate::i18n::tr(label), Tokens::ui(11.5), t.text_dim);', 1),
    ('panels/timeline.rs', 'lp.text(at, Align2::LEFT_CENTER, shown, Tokens::ui(12.0), t.text);', 'lp.text(at, Align2::LEFT_CENTER, crate::i18n::tr(shown), Tokens::ui(12.0), t.text);', 1),
    ('panels/timeline.rs', '.unwrap_or("None".into()),', '.unwrap_or(crate::i18n::tr("None").into()),', 1),
    ('panels/timeline.rs', 'if *k == "-" { "-".to_string() } else { l.to_string() }', 'if *k == "-" { "-".to_string() } else { crate::i18n::tr(l).to_string() }', 1),
    ('app/frame.rs', '        if let Some(m) = msg {\n', '        if let Some(m) = msg.map(|m| crate::i18n::toasts::translate(&m)) {\n', 1),
):
    edit(U + _f, _old, _new, f'перевод: {_f}', _n)
shutil.copyfile(ROOT / 'studio/bridge/toasts.rs', ROOT / U / 'i18n/toasts.rs')
_i = (ROOT / (U + 'i18n.rs')).read_text(encoding='utf-8')
_m = re.search(r'^(?:pub(?:\([a-z]+\))? )?mod effects;\n', _i, re.M)
if not _m:
    stop(U + 'i18n.rs', 'модуль сообщений', 'нет строки mod effects')
edit(U + 'i18n.rs', _m[0], _m[0] + 'pub(crate) mod toasts;\n', 'модуль сообщений')


def table(name):
    for line in (ROOT / 'studio/i18n' / name).read_text(encoding='utf-8').split('\n'):
        if line and not line.startswith('#'):
            yield line.split('\t')


# 8. Каталог панелей: русский встаёт рядом с остальными языками.
p = ROOT / (U + 'i18n/ui.rs')
s = p.read_text(encoding='utf-8')
if 'const RUSSIAN:' in s:
    done.append('= перевод панелей')
else:
    a, b, c = '    ("ja", JAPANESE),\n', '    static JA: OnceLock<Index> = OnceLock::new();\n', '        "ja" => (&JA, JAPANESE),\n'
    for x in (a, b, c):
        if s.count(x) != 1:
            stop(U + 'i18n/ui.rs', 'перевод панелей', 'изменился список языков')
    s = s.replace(a, a + '    ("ru", RUSSIAN),\n').replace(b, b + '    static RU: OnceLock<Index> = OnceLock::new();\n').replace(c, c + '        "ru" => (&RU, RUSSIAN),\n')
    lines = [f'    ("{en}", "{ru.replace(UPSTREAM_NAME, NAME)}"),' for en, ru in table('ru.tsv')]
    s = s.rstrip('\n') + '\n\nconst RUSSIAN: &[(&str, &str)] = &[\n' + '\n'.join(lines) + '\n];\n'
    p.write_text(s, encoding='utf-8')
    done.append(f'+ перевод панелей: {len(lines)}')

# 9. Названия эффектов.
p = ROOT / (U + 'i18n/effects.rs')
s = p.read_text(encoding='utf-8')
if 'RUSSIAN_CATALOG' in s:
    done.append('= названия эффектов')
else:
    a, b = '    match language {\n        "zh-hans" => Some(&SIMPLIFIED),\n', '        "zh-hans" => Some(&SIMPLIFIED),\n'
    if s.count(a) != 1:
        stop(U + 'i18n/effects.rs', 'названия эффектов', 'изменился список языков')
    s = s.replace(a, '    static RUSSIAN_CATALOG: Catalog = Catalog { rows: RUSSIAN, categories: RUSSIAN_CATEGORIES, index: OnceLock::new() };\n' + a.replace(b, '        "ru" => Some(&RUSSIAN_CATALOG),\n' + b))
    rows = list(table('ru-effects.tsv'))
    s = s.rstrip('\n') + '\n\nconst RUSSIAN_CATEGORIES: &[(&str, &str)] = &[\n' + ''.join(f'    ("{en}", "{ru}"),\n' for i, en, ru in rows if not i) + '];\n'
    s += '\nconst RUSSIAN: &[Row] = &[\n' + ''.join(f'    ("{i}", "{en}", "{ru}"),\n' for i, en, ru in rows if i) + '];\n'
    p.write_text(s, encoding='utf-8')
    done.append(f'+ названия эффектов: {len(rows)}')

# 10. Название программы в русском меню.
p = ROOT / (U + 'i18n.rs')
s = p.read_text(encoding='utf-8')
a = s.index('const RUSSIAN: &[(&str, &str, &str)] = &[')
b = s.index('\n];', a)
block = s[a:b]
fix = block
for old, new in (('"О EffectCraft..."', f'"О программе {NAME}..."'), ('"Скрыть EffectCraft"', '"Скрыть AI Анимацию"'), ('"Выйти из EffectCraft"', '"Выйти из AI Анимации"'),
                 ('"Проект EffectCraft..."', '"Проект AI Анимации..."'), ('"Справка EffectCraft..."', '"Справка AI Анимации..."')):
    fix = fix.replace(old, new)
if fix != block:
    p.write_text(s[:a] + fix + s[b:], encoding='utf-8')
    done.append('+ название в меню')
else:
    done.append('= название в меню')

# Слова общих элементов каркаса — по-русски (studio/bridge/framework_ru.rs и .tsv, одни на все наши программы).
for _e in ('rs', 'tsv'):
    shutil.copyfile(ROOT / f'studio/bridge/framework_ru.{_e}', ROOT / U / f'framework_ru.{_e}')
_c = (ROOT / 'crates/ui-egui/Cargo.toml').read_text(encoding='utf-8')
if 'craft-i18n' not in _c:
    _rev = re.search(r'^name = "craft-host"\n(?:.*\n)*?source = "git\+https://github\.com/storytold/craft-libs\?rev=([0-9a-f]{40})', (ROOT / 'Cargo.lock').read_text(encoding='utf-8'), re.M)
    if not _rev:
        stop('Cargo.lock', 'слова каркаса', 'не найдена ревизия craft-host')
    edit('crates/ui-egui/Cargo.toml', '\n[dependencies]\n', f'\n[dependencies]\ncraft-i18n = {{ git = "https://github.com/storytold/craft-libs", rev = "{_rev[1]}" }}\n', 'слова каркаса: зависимость')
edit(U + 'lib.rs', 'pub mod framework;\n', 'pub mod framework;\nmod framework_ru;\n', 'слова каркаса: модуль')
_p = ROOT / (U + 'framework.rs')
_s = _p.read_text(encoding='utf-8')
if 'framework_ru::words' in _s:
    done.append('= слова каркаса')
else:
    _s, _n = re.subn(r'Host::builder\((AppInfo \{[^{}]*\})\)', r'crate::framework_ru::words(Host::builder(\1))', _s)
    if _n != 1:
        stop(U + 'framework.rs', 'слова каркаса', f'мест: {_n}')
    _p.write_text(_s, encoding='utf-8')
    done.append('+ слова каркаса')

# === Фирменная тема внутри редактора ===

# Фирменная тема внутри редактора (studio/bridge/dwr_theme.rs, один на все наши программы): тёмная тема получает
# графитовые поверхности и приглушённый фиолетовый акцент, пока на странице выбрана «Фирменная».
U = 'crates/ui-egui/src/'
shutil.copyfile(ROOT / 'studio/bridge/dwr_theme.rs', ROOT / U / 'dwr_theme.rs')
edit(U + 'lib.rs', 'pub mod theme;\n', 'pub mod theme;\npub mod dwr_theme;\n', 'фирменная тема: модуль')
PAGE_BRAND = 'eframe::web_sys::window().and_then(|w| w.document()).and_then(|d| d.document_element()).is_some_and(|e| e.class_name().split_whitespace().any(|c| c == "studio-brand"))'


def brand_tokens(path, keep=(), **kinds):
    """Метод Tokens::brand(): каждое поле-цвет перекрашивается само (auto), кроме перечисленных."""
    s = (ROOT / path).read_text(encoding='utf-8')
    body = s.split('pub struct Tokens {', 1)[1].split('\n}', 1)[0]
    fields = [l.split(':')[0].replace('pub', '').strip() for l in body.splitlines() if l.strip().startswith('pub ') and l.strip().endswith(': Color32,')]
    how = {f: k for k, fs in kinds.items() for f in fs}
    lost = [f for f in list(how) + list(keep) if f not in fields]
    if lost or len(fields) < 15:
        stop(path, 'фирменная тема: цвета', f'нет полей: {lost}, всего {len(fields)}')
    fixed = {'solid': 'crate::dwr_theme::VIOLET', 'hover': 'crate::dwr_theme::VIOLET_HOVER', 'white': 'Color32::WHITE', 'ink': 'Color32::from_rgb(0x16, 0x12, 0x28)'}
    rows = ''.join(f'            {f}: ' + (fixed.get(how.get(f)) or f'crate::dwr_theme::{how.get(f, "auto")}(self.{f})') + ',\n' for f in fields if f not in keep)
    (ROOT / path).write_text(s + f"""
impl Tokens {{
    /// Эти же цвета в фирменной теме (crate::dwr_theme).
    pub(crate) fn brand(self) -> Self {{
        Tokens {{
{rows}            ..self
        }}
    }}
}}
""", encoding='utf-8')
    done.append(f'+ фирменная тема: {len(fields)} цветов')


brand_tokens(U + 'theme.rs', keep=('cache_green', 'cache_blue', 'expr_text', 'danger', 'on_danger', 'warning'), solid=('accent',), hover=('accent_hover', 'focus', 'cti'), soft=('row_selected', 'fx_header_active'))
edit(U + 'theme.rs', '    pub fn for_kind(kind: ThemeKind) -> Self {\n', """    pub fn for_kind(kind: ThemeKind) -> Self {
        let plain = Tokens::plain_kind(kind);
        // Фирменная тема (crate::dwr_theme).
        if !kind.is_light() && crate::dwr_theme::on() { plain.brand() } else { plain }
    }

    fn plain_kind(kind: ThemeKind) -> Self {
""", 'фирменная тема: тёмная палитра')
edit(U + 'app/prefs.rs', '    /// Change settings from the UI (applied next frame and saved).\n', """    /// Страница сменила фирменную тему на обычную или обратно.
    pub fn brand_changed(&mut self, ctx: &egui::Context) {
        self.applied_prefs = None;
        self.apply_prefs(ctx);
        ctx.request_repaint();
    }

    /// Change settings from the UI (applied next frame and saved).
""", 'фирменная тема: смена')
edit(U + 'framework.rs', '        let root = RootEnv::new().mode(mode).scale(Scale::new(scale));\n', """        let mut root = RootEnv::new().mode(mode).scale(Scale::new(scale));
        if crate::dwr_theme::on()
            && let Some(def) = crate::dwr_theme::theme("craft.pro")
        {
            root = root.library_theme(def);
        }
""", 'фирменная тема: корень')
edit('apps/effectcraft-web/src/app.rs', '        self.app.raw_input_hook(ctx, raw_input);\n', '        if effectcraft_ui_egui::dwr_theme::set(' + PAGE_BRAND + ') {\n            self.app.brand_changed(ctx);\n        }\n        self.app.raw_input_hook(ctx, raw_input);\n', 'фирменная тема: со страницы')
edit(U + 'theme.rs', '    v.widgets.open.weak_bg_fill = t.hover;\n', '    v.widgets.open.weak_bg_fill = t.hover;\n    crate::dwr_theme::visuals(&mut v);\n', 'фирменная тема: заголовки окон')

print('prepare.py:', NAME)
for d in done:
    print('  ', d)
