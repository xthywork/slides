#!/usr/bin/env python3
"""Import HTML files dropped into inbox/ as presentations and refresh the catalog.

Drop rules:
  inbox/<file>.html             -> category「未分類」
  inbox/<分類名稱>/<file>.html   -> category from the folder name

Each file becomes presentations/<slug>/index.html (content kept as-is, plus a
hidden top-left link back to the hub), gets a catalog entry and an SVG cover,
and is removed from inbox/. Dropping a file with the same name again updates the
same presentation (curated entries keep their catalog details). Auto entries whose folder was deleted are removed from the
catalog. Manually registered presentations are never overwritten.
"""
from datetime import date, datetime, timezone
import hashlib
from html import escape, unescape
import json
from pathlib import Path
import re
import shutil
import sys

ROOT = Path(__file__).resolve().parent.parent
INBOX = ROOT / 'inbox'
CATALOG = ROOT / 'presentations.json'
DEFAULT_CATEGORY = '未分類'

HUB_CORNER = '''<!-- 簡報室返回入口：平時隱藏，滑鼠移到左上角才顯示 -->
<style>
#hub-corner{position:fixed;left:0;top:0;width:56px;height:56px;z-index:2147483000}
#hub-corner:hover,#hub-corner:focus-within{width:180px;height:88px}
#hub-corner a{position:absolute;left:14px;top:14px;display:inline-flex;align-items:center;height:40px;padding:0 16px;border-radius:999px;
  background:rgba(255,255,255,.92);backdrop-filter:blur(14px) saturate(1.4);-webkit-backdrop-filter:blur(14px) saturate(1.4);
  border:1px solid rgba(31,36,48,.1);box-shadow:0 10px 30px rgba(31,36,48,.16);color:#1F2430;font:800 14px/1 "Noto Sans TC","PingFang TC","Microsoft JhengHei",system-ui,sans-serif;text-decoration:none;white-space:nowrap;
  opacity:0;transform:translate(-24px,-24px) scale(.9);pointer-events:none;transition:opacity .25s,transform .25s}
#hub-corner:hover a,#hub-corner a:focus-visible{opacity:1;transform:none;pointer-events:auto;cursor:pointer}
#hub-corner a:hover{background:#1F2430;color:#fff}
#hub-corner a:focus-visible{outline:3px solid #E0A100;outline-offset:2px}
</style>
<div id="hub-corner"><a href="../../" title="回到我的簡報室" onkeydown="event.stopPropagation()">‹ 簡報室</a></div>
'''


def decode(data):
    for encoding in ('utf-8-sig', 'utf-8', 'cp950'):
        try:
            return data.decode(encoding), encoding
        except UnicodeDecodeError:
            pass
    return data.decode('utf-8', 'replace'), 'utf-8'


def text_of(fragment):
    return re.sub(r'\s+', ' ', unescape(re.sub(r'<[^>]+>', ' ', fragment))).strip()


def metadata(html, fallback_title):
    title = re.search(r'<title[^>]*>(.*?)</title>', html, re.I | re.S)
    title = text_of(title.group(1)) if title else ''
    description = ''
    for tag in re.findall(r'<meta\b[^>]*>', html, re.I):
        if re.search(r'name\s*=\s*["\']description["\']', tag, re.I):
            content = re.search(r'content\s*=\s*"([^"]*)"|content\s*=\s*\'([^\']*)\'', tag, re.I)
            if content:
                description = text_of(content.group(1) or content.group(2) or '')
                break
    if not description:
        body = re.sub(r'<(script|style)\b.*?</\1>', ' ', html, flags=re.I | re.S)
        for paragraph in re.findall(r'<p\b[^>]*>(.*?)</p>', body, re.I | re.S):
            candidate = text_of(paragraph)
            if len(candidate) >= 12:
                description = candidate
                break
    if len(description) > 140:
        description = description[:139].rstrip() + '…'
    return (title or fallback_title)[:120], description


def slug_for(stem):
    ascii_part = re.sub(r'[^a-z0-9]+', '-', stem.lower()).strip('-')[:40].strip('-')
    if ascii_part and ascii_part == re.sub(r'[\s_]+', '-', stem.lower()).strip('-'):
        return ascii_part
    digest = hashlib.sha1(stem.encode('utf-8')).hexdigest()[:6]
    return f'{ascii_part}-{digest}' if ascii_part else f'deck-{digest}'


def with_hub_corner(html):
    if 'id="hub-corner"' in html:
        return html
    closing = list(re.finditer(r'</body\s*>', html, re.I))
    if closing:
        at = closing[-1].start()
        return html[:at] + HUB_CORNER + html[at:]
    return html + '\n' + HUB_CORNER


def write_cover(path, title):
    path.write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 600"><rect width="900" height="600" fill="#e8f2ec"/><rect x="100" y="100" width="660" height="380" rx="18" fill="#d7e6dc" transform="rotate(-5 430 290)"/><rect x="113" y="90" width="660" height="380" rx="18" fill="#f9fcfa" stroke="#bdd4c5" stroke-width="2"/><rect x="113" y="90" width="14" height="380" rx="6" fill="#187e64"/><text x="165" y="230" font-family="system-ui,sans-serif" font-size="38" font-weight="650" fill="#203f33">{escape(title[:22])}</text><path d="M167 285h475m-475 35h360" stroke="#d0e3d6" stroke-width="14" stroke-linecap="round"/><text x="166" y="418" font-family="system-ui,sans-serif" font-size="20" fill="#6a8a76">HTML 簡報</text></svg>''', encoding='utf-8')


def main():
    catalog = json.loads(CATALOG.read_text(encoding='utf-8'))
    entries = catalog['presentations']
    by_id = {e['id']: e for e in entries}
    changed = False

    # Remove auto-imported entries whose presentation folder was deleted.
    for entry in list(entries):
        if entry.get('auto') and not (ROOT / entry['path'] / 'index.html').is_file():
            entries.remove(entry)
            by_id.pop(entry['id'], None)
            cover = ROOT / entry['cover']
            if cover.is_file():
                cover.unlink()
            print(f'Removed {entry["id"]} (folder deleted)')
            changed = True

    drops = sorted(p for p in INBOX.rglob('*') if p.is_file() and p.suffix.lower() in ('.html', '.htm')) if INBOX.is_dir() else []
    for source in drops:
        relative = source.relative_to(INBOX)
        category = relative.parts[0].strip() if len(relative.parts) > 1 else DEFAULT_CATEGORY
        slug = slug_for(source.stem)
        existing = by_id.get(slug)
        if existing and not existing.get('auto') and Path(existing.get('source', '')).stem == source.stem:
            # A curated presentation that came from this file: refresh the page, keep its metadata.
            html, encoding = decode(source.read_bytes())
            (ROOT / existing['path'] / 'index.html').write_bytes(with_hub_corner(html).encode(encoding if encoding != 'utf-8-sig' else 'utf-8'))
            existing['updated'] = date.today().isoformat()
            existing['added'] = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
            source.unlink()
            print(f'Updated {relative} -> {existing["path"]} (catalog details kept; check slide count and notes)')
            changed = True
            continue
        folder_taken = (ROOT / 'presentations' / slug).exists() and not existing
        if (existing and not existing.get('auto')) or folder_taken:
            slug = f'{slug}-{hashlib.sha1(source.stem.encode("utf-8")).hexdigest()[:6]}'
            existing = by_id.get(slug)
            if existing and not existing.get('auto'):
                print(f'Skipped {relative}: slug {slug} belongs to a manual presentation', file=sys.stderr)
                continue
        html, encoding = decode(source.read_bytes())
        title, description = metadata(html, source.stem)
        folder = ROOT / 'presentations' / slug
        folder.mkdir(parents=True, exist_ok=True)
        (folder / 'index.html').write_bytes(with_hub_corner(html).encode(encoding if encoding != 'utf-8-sig' else 'utf-8'))
        cover = ROOT / 'assets' / f'{slug}.svg'
        write_cover(cover, title)
        entry = {'id': slug, 'title': title, 'subtitle': '', 'description': description,
                 'category': category, 'tags': [], 'updated': date.today().isoformat(),
                 'status': '已完成', 'path': f'presentations/{slug}/', 'cover': f'assets/{slug}.svg',
                 'auto': True, 'source': relative.as_posix(),
                 'added': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}
        if existing:
            if len(relative.parts) == 1:
                # Re-uploaded to inbox/ root: keep the category and labels chosen earlier.
                for key in ('category', 'subtitle', 'tags'):
                    if existing.get(key):
                        entry[key] = existing[key]
            entries[entries.index(existing)] = entry
        else:
            entries.append(entry)
        by_id[slug] = entry
        source.unlink()
        print(f'Imported {relative} -> presentations/{slug}/ ({category})')
        changed = True

    # Clean up emptied category folders, keeping inbox/ itself.
    if INBOX.is_dir():
        for folder in sorted((p for p in INBOX.rglob('*') if p.is_dir()), key=lambda p: len(p.parts), reverse=True):
            if not any(folder.iterdir()):
                shutil.rmtree(folder)

    if changed:
        temporary = CATALOG.with_suffix('.json.tmp')
        temporary.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        temporary.replace(CATALOG)
    print(f'Catalog contains {len(entries)} presentation(s); {"updated" if changed else "no changes"}.')


if __name__ == '__main__':
    main()
