#!/usr/bin/env python3
"""Просчёт H.264 в браузере: кодировщик craft-video (storytold/craft-libs) всегда заводит пул потоков, а в WebAssembly
потоков нет, и очередь рендеринга останавливалась с «cannot build the 1-thread pool». Возможность `threads` включает
ещё и зависимость filmcraft-codecs, поэтому выключить её у себя мало. Здесь, на машине сборки, в скачанном исходнике
кодировщика пул для WebAssembly просто не создаётся (кодировщик умеет работать без него).

Запускается из studio/build/package.sh перед сборкой; повторный запуск ничего не меняет.
"""
import os
import pathlib
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
OLD = '            pool: Some(\n                rayon::ThreadPoolBuilder::new()\n                    .num_threads(threads)\n                    .build()\n'
NEW = '            pool: if cfg!(target_arch = "wasm32") { None } else { Some(\n                rayon::ThreadPoolBuilder::new()\n                    .num_threads(threads)\n                    .build()\n'
TAIL = 'cannot build the {threads}-thread pool: {e}")))?,\n            ),\n'

subprocess.run(['cargo', 'fetch', '--target', 'wasm32-unknown-unknown'], cwd=ROOT, check=True)
home = pathlib.Path(os.environ.get('CARGO_HOME') or pathlib.Path.home() / '.cargo')
fixed = 0
for f in home.glob('git/checkouts/craft-libs-*/*/crates/video/src/h264/encode/mod.rs'):
    s = f.read_text(encoding='utf-8')
    if NEW in s:
        fixed += 1
        continue
    if s.count(OLD) == 1 and s.count(TAIL) == 1:
        f.write_text(s.replace(OLD, NEW).replace(TAIL, TAIL.replace('            ),\n', '            ) },\n')), encoding='utf-8')
        fixed += 1
if not fixed:
    sys.exit('wasm_threads.py: кодировщик H.264 изменился — проверьте просчёт MP4 в браузере и studio/build/wasm_threads.py.')
# Готовая сборка кодировщика из кэша могла быть сделана до правки: пусть соберётся заново.
target = pathlib.Path(os.environ.get('CARGO_TARGET_DIR') or ROOT / 'target')
stale = [d for d in target.glob('wasm32-unknown-unknown/**/*') if d.name.startswith(('craft-video', 'craft_video', 'libcraft_video'))]
for d in stale:
    if d.is_dir():
        shutil.rmtree(d, ignore_errors=True)
    else:
        d.unlink(missing_ok=True)
print(f'wasm_threads.py: убрано из кэша сборки: {len(stale)}')
print(f'wasm_threads.py: кодировщик H.264 без потоков в браузере ({fixed})')
