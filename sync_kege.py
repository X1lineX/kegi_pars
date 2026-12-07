import json
import os
import re
import ssl
import urllib.request

sait = 'https://kompege.ru'
papka = 'data'
ctx = ssl.create_default_context()

def skachat(put):
    u = sait + put
    req = urllib.request.Request(
        u,
        headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': 'application/json, text/plain, */*',
            'Referer': 'https://kompege.ru/'
        }
    )
    with urllib.request.urlopen(req, timeout=20, context=ctx) as r:
        return r.read().decode('utf-8', errors='replace')

def szhat_zadachu(a, num):
    faily = []
    rf = a.get('files') or []
    for f in rf:
        if isinstance(f, dict) and (f.get('url') or f.get('path')):
            faily.append({'name': f.get('name') or 'file', 'url': f.get('url') or f.get('path')})
    d = {
        'taskId': a.get('taskId') or a.get('id') or 0,
        'number': int(a.get('number') or num),
        'text': a.get('text') or '',
        'key': str(a.get('key')) if a.get('key') is not None else '',
        'difficulty': int(a.get('difficulty') or 0),
        'comment': a.get('comment') or '',
        'files': faily
    }
    if a.get('videourl'):
        d['videourl'] = a['videourl']
    if a.get('table'):
        d['table'] = a['table']
    return d

def chist_nazv(s):
    a = str(s or '').strip()
    if not a or len(a) < 2 or len(a) > 75:
        return ''
    if a.startswith(('http', '/', './', 'assets', 'variant', 'class', 'style', 'div', 'span')):
        return ''
    if any(x in a for x in ('{', '}', '=>', 'function', 'return', 'margin', 'padding')):
        return ''
    return a

def razobrat_json_arhiv(d):
    if isinstance(d, dict):
        for k in ('years', 'archive', 'variants', 'data', 'items'):
            if k in d and isinstance(d[k], list):
                d = d[k]
                break
    if not isinstance(d, list) or not d:
        return []
    if isinstance(d[0], dict) and 'groups' in d[0]:
        return d

    by_year = {}
    for x in d:
        if not isinstance(x, dict):
            continue
        kim = str(x.get('kim') or x.get('variantId') or x.get('id') or '').strip()
        if not kim.isdigit() or len(kim) < 5:
            continue
        nazv = str(x.get('title') or x.get('name') or x.get('description') or ('Вариант ' + kim)).strip()
        god = str(x.get('year') or x.get('academicYear') or 'Варианты КЕГЭ').strip()
        if god.isdigit() or '/' in god:
            if 'Варианты' not in god:
                god = 'Варианты за ' + god + ' учебный год'
        grp = str(x.get('group') or x.get('author') or x.get('category') or 'Открытые и авторские варианты').strip()
        if god not in by_year:
            by_year[god] = {}
        if grp not in by_year[god]:
            by_year[god][grp] = []
        by_year[god][grp].append({'title': nazv, 'kim': kim})

    res = []
    for god in by_year:
        gs = []
        for grp in by_year[god]:
            gs.append({'title': grp, 'items': by_year[god][grp]})
        res.append({'year': god, 'groups': gs})
    return res

def naiti_varianty_v_bloke(gblk):
    items = []
    seen = set()

    def dobav(nazv, kim):
        a = chist_nazv(nazv)
        b = str(kim or '').strip()
        if not a or not b.isdigit() or len(b) < 6:
            return
        if b not in seen:
            seen.add(b)
            items.append({'title': a, 'kim': b})

    pats = [
        (r'(?:title|name|label|text)\s*:\s*["\'`]([^"\'`]{2,70})["\'`][^}]{0,220}?(?:kim|variant|id)\s*:\s*["\'`]?(\d{6,10})["\'`]?', 1, 2),
        (r'(?:kim|variant|id)\s*:\s*["\'`]?(\d{6,10})["\'`]?[^}]{0,220}?(?:title|name|label|text)\s*:\s*["\'`]([^"\'`]{2,70})["\'`]', 2, 1),
        (r'variant\?kim=(\d{6,10})["\'`][^"\'`]{0,160}["\'`]([^"\'`]{2,70})["\'`]', 2, 1),
        (r'["\'`]([^"\'`]{2,70})["\'`][^"\'`]{0,160}variant\?kim=(\d{6,10})', 1, 2),
        (r'variant\?kim=(\d{6,10})[^>]{0,120}>([^<]{2,70})<', 2, 1)
    ]
    for pat, gi_t, gi_k in pats:
        for m in re.finditer(pat, gblk):
            dobav(m.group(gi_t), m.group(gi_k))
    return items

def vytashit_arhiv(txt):
    pos = [(m.group(0), m.start()) for m in re.finditer(r'Варианты за 20\d\d/\d\d учебный год', txt)]
    if not pos:
        all_it = naiti_varianty_v_bloke(txt)
        if len(all_it) >= 5:
            return [{'year': 'Варианты КЕГЭ', 'groups': [{'title': 'Все варианты', 'items': all_it}]}]
        return []
    years = []
    for i in range(len(pos)):
        yr_title, st = pos[i]
        en = pos[i + 1][1] if i + 1 < len(pos) else min(len(txt), st + 220000)
        blk = txt[st:en]
        gpos = [(m.group(1).strip(), m.start()) for m in re.finditer(
            r'(Открытые пробники[^"\'`<>]{0,60}|Варианты от [^"\'`<>]{2,60}|Авторские варианты|Пробники [^"\'`<>]{2,60}|Статград[^"\'`<>]{0,40})',
            blk
        )]
        if not gpos:
            gpos = [('Варианты', 0)]
        groups = []
        for j in range(len(gpos)):
            gt, gs = gpos[j]
            ge = gpos[j + 1][1] if j + 1 < len(gpos) else len(blk)
            gblk = blk[gs:ge]
            items = naiti_varianty_v_bloke(gblk)
            if items:
                groups.append({'title': gt, 'items': items})
        if groups:
            years.append({'year': yr_title, 'groups': groups})
    return years

def skachat_arhiv():
    try:
        html = skachat('/archive')
    except Exception:
        html = skachat('/')

    urls = []
    for m in re.finditer(r'["\'](/assets/[^"\']+\.js)["\']', html):
        if m.group(1) not in urls:
            urls.append(m.group(1))

    chunks = []
    api_found = []
    i = 0
    while i < len(urls) and i < 45:
        try:
            c = skachat(urls[i])
            chunks.append((urls[i], c))
            for m in re.finditer(r'["\'](\.?/?(?:assets/)?[A-Za-z0-9_\-]+\.js)["\']', c):
                u = m.group(1)
                if u.startswith('./'):
                    u = '/assets/' + u[2:]
                elif not u.startswith('/'):
                    u = '/assets/' + u
                if u not in urls and len(urls) < 45:
                    urls.append(u)
            for m in re.finditer(r'(/api/v\d+/[a-zA-Z0-9_/\-]+)', c):
                ep = m.group(1)
                if ep not in api_found:
                    api_found.append(ep)
        except Exception:
            pass
        i += 1

    print('API endpoints found in JS:', api_found)

    candidates = []
    for ep in api_found:
        low = ep.lower()
        if any(w in low for w in ('archive', 'variant', 'kim', 'news')):
            candidates.append(ep)
    for ep in ('/api/v1/archive', '/api/v1/variant/archive', '/api/v1/variant/list', '/api/v1/variant/kim', '/api/v1/kim/archive'):
        if ep not in candidates:
            candidates.append(ep)

    for ep in candidates:
        try:
            t = skachat(ep).strip()
            if t.startswith('[') or t.startswith('{'):
                d = json.loads(t)
                res = razobrat_json_arhiv(d)
                cnt = sum(len(g['items']) for y in res for g in y['groups'])
                if cnt >= 5:
                    print('Arhiv iz API ' + ep + ': ' + str(cnt) + ' variantov')
                    return res
        except Exception:
            pass

    best = []
    best_cnt = 0
    for u, c in chunks:
        if ('Варианты за 202' in c) or ('Открытые пробники' in c) or ('variant?kim=' in c):
            res = vytashit_arhiv(c)
            cnt = sum(len(g['items']) for y in res for g in y['groups'])
            if cnt > best_cnt:
                best = res
                best_cnt = cnt
                print('Arhiv iz JS ' + u + ': ' + str(cnt) + ' variantov')
    return best

def main():
    if not os.path.exists(papka):
        os.makedirs(papka)
    vsego = 0
    for n in range(1, 28):
        try:
            raw = json.loads(skachat('/api/v1/task/number/' + str(n)))
            sp = [szhat_zadachu(x, n) for x in raw if isinstance(x, dict)] if isinstance(raw, list) else []
            with open(os.path.join(papka, 'num_' + str(n) + '.json'), 'w', encoding='utf-8') as f:
                json.dump(sp, f, ensure_ascii=False, separators=(',', ':'))
            vsego += len(sp)
            print('Nomer ' + str(n) + ': ' + str(len(sp)) + ' zadach')
        except Exception as err:
            print('Oshibka nomer ' + str(n) + ': ' + str(err))

    try:
        arh = skachat_arhiv()
        if arh:
            with open(os.path.join(papka, 'archive.json'), 'w', encoding='utf-8') as f:
                json.dump(arh, f, ensure_ascii=False, separators=(',', ':'))
            k = sum(len(g['items']) for y in arh for g in y['groups'])
            print('Arhiv sohranen: ' + str(k) + ' variantov')
        else:
            print('Arhiv ne naiden')
    except Exception as err:
        print('Oshibka arhiva: ' + str(err))

    print('Gotovo! Vsego zadach: ' + str(vsego))

if __name__ == '__main__':
    main()
