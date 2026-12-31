"""The Quantum Research Center site's frame, which every page of this repository is built inside.

The site publishes its frame as assets/shell.json (contract 1). It is read from the QRC_SHELL variable, a checkout of
the site beside this repository, or the live site, in that order. {root} stands for the path up to the site's root.
"""
import json
import os
import urllib.request
from functools import lru_cache
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONTRACT = 1
LIVE = 'https://quantumresearch.center/assets/shell.json'


@lru_cache(maxsize=None)
def shell():
    local = ROOT.parent / 'quantumresearchcenter/assets/shell.json'
    source = os.environ.get('QRC_SHELL') or (str(local) if local.is_file() else LIVE)
    if source.startswith(('https://', 'http://')):
        request = urllib.request.Request(source, headers={'User-Agent': 'qrc-component-build/1.0'})
        with urllib.request.urlopen(request, timeout=60) as reply:
            frame = json.load(reply)
    else:
        frame = json.loads(Path(source).read_text())
    if frame.get('contract') != CONTRACT:
        raise SystemExit(f'{source}: shell contract {frame.get("contract")}, this build expects {CONTRACT}')
    return frame


def up(source):
    """The path from a page of this repository, served at <site>/entanglement/, up to the site's root."""
    return '../' * (source.count('/') + 1)


def shared(source, path):
    """One of the site's shared files, with the content version the site publishes for it."""
    version = shell()['versions'].get(path)
    return up(source) + path + (f'?v={version}' if version else '')


def bar(source):
    """The site's bar, with Research marked: this project belongs to it."""
    root = up(source)
    logo = shell()['logo'].replace('{cls}', 'news-brand')
    nav = shell()['nav'].replace('data-section="research"', 'data-section="research" aria-current="location"')
    return f'<header class="site-bar news-toolbar">{logo}{nav}</header>'.replace('{root}', root)


def crumbs(source, title, middle=()):
    """The breadcrumb every page starts with: Map, Research, then (address, label) steps, and the page itself."""
    root = up(source)
    items = [(root + 'map/index.html', 'Map'), (root + 'research/index.html', 'Research'), *middle]
    links = ''.join(f'<li><a href="{escape(href, quote=True)}">{escape(label)}</a></li>' for href, label in items)
    return (f'<nav class="breadcrumbs site-crumbs" aria-label="Breadcrumb"><ol>{links}'
            f'<li><span aria-current="page">{escape(title)}</span></li></ol></nav>')
