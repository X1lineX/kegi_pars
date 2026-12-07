import asyncio
import json
import time
import config
import storage
import cloud
import sample_data
import log

try:
    from pyscript import document, window, fetch
    from pyscript.ffi import to_js
except Exception:
    document = None
    window = None
    fetch = None
    to_js = None

rezhim = 'ready'

def dai_rezhim():
    return rezhim

def poln_url(s):
    if not s:
        return ''
    a = str(s).strip()
    if a.startswith('http://') or a.startswith('https://') or a.startswith('data:') or a.startswith('blob:'):
        return a
    if a.startswith('//'):
        return 'https:' + a
    if a.startswith('/'):
        return config.sait + a
    return config.sait + '/' + a

def ekr(s):
    a = str(s if s is not None else '')
    return a.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')

def norm_html(html):
    if not html:
        return '<p class="kege-subtitle">Текст задания отсутствует.</p>'
    s = str(html)
    low = s.lower()
    while '<script' in low:
        a = low.find('<script')
        b = low.find('</script>', a)
        if b == -1:
            s = s[:a]
            break
        s = s[:a] + s[b + 9:]
        low = s.lower()

    s = s.replace('src="/', 'src="' + config.sait + '/')
    s = s.replace("src='/", "src='" + config.sait + '/')
    s = s.replace('href="/', 'target="_blank" rel="noopener" href="' + config.sait + '/')
    s = s.replace("href='/", "target='_blank' rel='noopener' href='" + config.sait + '/')

    inv = bool(storage.dai_nastr().get('invertDarkImages', True))
    cls = ' class="invert-dark"' if inv else ''
    s = s.replace('<img ', '<img data-lightbox="1" loading="lazy" referrerpolicy="no-referrer"' + cls + ' ')
    return s

def norm_zadacha(raw, def_num=1):
    if not isinstance(raw, dict):
        return None
    faily = []
    rf = raw.get('files', [])
    if isinstance(rf, list):
        for f in rf:
            if isinstance(f, dict):
                p = f.get('url') or f.get('path') or ''
                u = poln_url(p)
                if u:
                    imya = f.get('name') or (p.split('/')[-1] if '/' in p else 'file')
                    faily.append({'name': imya, 'url': u, 'rawPath': p})
    tid = raw.get('taskId') or raw.get('id') or 0
    num = int(raw.get('number') or def_num or 1)
    txt = str(raw.get('text') or '')
    return {
        'taskId': tid,
        'number': num,
        'text': txt,
        'html': norm_html(txt),
        'key': str(raw.get('key')) if raw.get('key') is not None else '',
        'difficulty': int(raw.get('difficulty') or 0),
        'comment': str(raw.get('comment') or raw.get('source') or ''),
        'files': faily,
        'videourl': str(raw.get('videourl') or ''),
        'table': raw.get('table'),
        'isCustom': bool(raw.get('isCustom', False))
    }

def razbit_otvet(s, max_stolb=2):
    a = str(s or '').strip()
    if not a:
        return []
    cap = max_stolb if max_stolb else 2
    stroki = a.replace('\r\n', '\n').split('\n')
    mat = []
    for st in stroki:
        b = st.strip()
        if not b:
            continue
        t = b.replace('\t', ' ').split()
        if len(t) > cap:
            i = 0
            while i < len(t):
                mat.append(t[i:i + cap])
                i += cap
        else:
            mat.append(t)
    return mat

def setka_otveta(zadacha):
    n = int(zadacha.get('number', 0)) if isinstance(zadacha, dict) else 0
    km = razbit_otvet(zadacha.get('key', '') if isinstance(zadacha, dict) else '', 2)
    strok = 1
    stolb = 1
    tb = zadacha.get('table') if isinstance(zadacha, dict) else None

    if isinstance(tb, dict) and (int(tb.get('rows') or 0) > 0 or int(tb.get('cols') or 0) > 0):
        strok = max(1, int(tb.get('rows') or 1))
        stolb = min(2, max(1, int(tb.get('cols') or 1)))
    elif n in (17, 18, 20, 26):
        strok = 1
        stolb = 2
    elif n == 25:
        strok = max(6, len(km))
        stolb = 2
    elif n == 27:
        strok = max(1, min(2, len(km) if len(km) > 0 else 2))
        stolb = 2
    elif len(km) > 1 or (len(km) == 1 and len(km[0]) > 1):
        strok = len(km)
        m = 1
        for r in km:
            if len(r) > m:
                m = len(r)
        stolb = min(2, m)

    if len(km) > strok:
        strok = len(km)
    stolb = min(2, max(1, stolb))

    metki = []
    for i in range(strok):
        if n == 27 and strok == 2:
            metki.append('Файл A' if i == 0 else 'Файл B')
        else:
            metki.append(str(i + 1))

    return {
        'strok': strok,
        'stolb': stolb,
        'metki': metki,
        'dobav': (n == 25),
        'multi': (strok > 1 or stolb > 1)
    }

def html_setki(zadacha, gid, sohr=''):
    sp = setka_otveta(zadacha)
    mat = razbit_otvet(sohr, sp['stolb'])
    if not sp['multi']:
        return (
            '<input type="text" class="kege-input" style="min-width:210px;" '
            'placeholder="Введите ответ..." data-grid-single="' + ekr(gid) + '" value="' + ekr(sohr) + '"/>'
        )
    skolko = max(sp['strok'], len(mat))
    th = '<tr><th>#</th>'
    for c in range(sp['stolb']):
        th += '<th>Столбец ' + str(c + 1) + '</th>'
    th += '</tr>'

    tb = ''
    for r in range(skolko):
        m = sp['metki'][r] if r < len(sp['metki']) else str(r + 1)
        tb += '<tr><th>' + ekr(m) + '</th>'
        for c in range(sp['stolb']):
            v = mat[r][c] if (r < len(mat) and c < len(mat[r])) else ''
            tb += (
                '<td><input type="text" class="kege-cell-input" '
                'data-grid-id="' + ekr(gid) + '" data-r="' + str(r) + '" data-c="' + str(c) + '" '
                'value="' + ekr(v) + '"/></td>'
            )
        tb += '</tr>'

    kn = '<button type="button" class="btn btn-sm" data-add-grid-row="' + ekr(gid) + '">+ строка</button>' if sp['dobav'] else ''
    return (
        '<div class="kege-answer-grid-wrap" data-grid-wrap="' + ekr(gid) + '" data-cols="' + str(sp['stolb']) + '">'
        '<table class="kege-answer-table"><thead>' + th + '</thead><tbody>' + tb + '</tbody></table>'
        '<div style="display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;">'
        '<span class="kege-answer-hint">Можно вставить сразу несколько значений через Ctrl+V</span>' + kn +
        '</div></div>'
    )

def prochitat_setku(root, gid):
    if root is None:
        return ''
    odin = root.querySelector('[data-grid-single="' + gid + '"]')
    if odin:
        return str(odin.value).strip()
    els = root.querySelectorAll('[data-grid-id="' + gid + '"]')
    if els.length == 0:
        return ''
    d = {}
    for i in range(els.length):
        el = els.item(i)
        r = int(el.getAttribute('data-r'))
        c = int(el.getAttribute('data-c'))
        if r not in d:
            d[r] = {}
        d[r][c] = str(el.value).strip()
    a = []
    for r in sorted(d.keys()):
        row = d[r]
        mx = max(row.keys()) if row else -1
        b = [row.get(c, '') for c in range(mx + 1)]
        if any(x != '' for x in b):
            a.append(' '.join(b).strip())
    return '\n'.join(a)

def dobav_stroku(wrap, gid, stolb):
    if document is None or wrap is None:
        return
    tbody = wrap.querySelector('tbody')
    r = tbody.rows.length
    tr = document.createElement('tr')
    s = '<th>' + str(r + 1) + '</th>'
    for c in range(stolb):
        s += '<td><input type="text" class="kege-cell-input" data-grid-id="' + ekr(gid) + '" data-r="' + str(r) + '" data-c="' + str(c) + '" value=""/></td>'
    tr.innerHTML = s
    tbody.appendChild(tr)

def proverit_otvet(zadacha, user_raw):
    n = int(zadacha.get('number', 0)) if isinstance(zadacha, dict) else 0
    max_b = 2 if n in (26, 27) else 1
    sp = setka_otveta(zadacha)
    u = razbit_otvet(user_raw, sp['stolb'])
    k = razbit_otvet(zadacha.get('key', '') if isinstance(zadacha, dict) else '', sp['stolb'])
    if not u or not k:
        return {'score': 0, 'maxScore': max_b, 'ok': False, 'partial': False}

    def ravny(a, b):
        if len(a) != len(b):
            return False
        for i in range(len(a)):
            if a[i].lower() != b[i].lower():
                return False
        return True

    if len(u) == len(k):
        vse = True
        for i in range(len(u)):
            if not ravny(u[i], k[i]):
                vse = False
                break
        if vse:
            return {'score': max_b, 'maxScore': max_b, 'ok': True, 'partial': False}

    if n == 26 and len(u) > 0 and len(k) > 0 and len(k[0]) == 2:
        a = len(u[0]) > 0 and u[0][0].lower() == k[0][0].lower()
        b = len(u[0]) > 1 and u[0][1].lower() == k[0][1].lower()
        if a or b:
            return {'score': 1, 'maxScore': 2, 'ok': False, 'partial': True}

    if n == 27:
        if len(k) == 2:
            a = len(u) > 0 and ravny(u[0], k[0])
            b = len(u) > 1 and ravny(u[1], k[1])
            if a or b:
                return {'score': 1, 'maxScore': 2, 'ok': False, 'partial': True}
        elif len(k) == 1 and len(k[0]) == 2 and len(u) > 0:
            a = len(u[0]) > 0 and u[0][0].lower() == k[0][0].lower()
            b = len(u[0]) > 1 and u[0][1].lower() == k[0][1].lower()
            if a or b:
                return {'score': 1, 'maxScore': 2, 'ok': False, 'partial': True}

    return {'score': 0, 'maxScore': max_b, 'ok': False, 'partial': False}

def latex_v_tekst(s):
    z = [
        ('\\land', '∧'), ('\\lor', '∨'), ('\\neg', '¬'), ('\\lnot', '¬'),
        ('\\geq', '≥'), ('\\ge', '≥'), ('\\leq', '≤'), ('\\le', '≤'),
        ('\\neq', '≠'), ('\\ne', '≠'), ('\\equiv', '≡'), ('\\leftrightarrow', '↔'),
        ('\\rightarrow', '→'), ('\\to', '→'), ('\\times', '×'), ('\\cdot', '·'),
        ('\\div', '÷'), ('\\pm', '±'), ('\\in', '∈'), ('\\infty', '∞'),
        ('\\,', ' '), ('\\;', ' '), ('\\left', ''), ('\\right', '')
    ]
    a = str(s)
    for x, y in z:
        a = a.replace(x, y)
    return a.strip()

def render_math(root):
    if document is None or window is None or root is None:
        return
    els = root.querySelectorAll('.kege-task-content')
    fn = getattr(window, 'renderMathInElement', None)
    if fn:
        opts = to_js({
            'delimiters': [
                {'left': '$$', 'right': '$$', 'display': True},
                {'left': '\\[', 'right': '\\]', 'display': True},
                {'left': '\\(', 'right': '\\)', 'display': False}
            ],
            'throwOnError': False,
            'strict': False
        })
        for i in range(els.length):
            try:
                fn(els.item(i), opts)
            except Exception:
                pass
        return

    for i in range(els.length):
        el = els.item(i)
        s = str(el.innerHTML)
        if '\\(' in s:
            parts = s.split('\\(')
            res = parts[0]
            for j in range(1, len(parts)):
                if '\\)' in parts[j]:
                    a, b = parts[j].split('\\)', 1)
                    res += '<span class="kege-math-fallback">' + latex_v_tekst(a) + '</span>' + b
                else:
                    res += '\\(' + parts[j]
            el.innerHTML = res

async def _raw_fetch_json(url):
    r = await fetch(url)
    if not r.ok:
        raise Exception('HTTP ' + str(r.status))
    txt = await r.text()
    return json.loads(str(txt))

async def fetch_json_safe(url, sec=12):
    if fetch is None:
        raise Exception('fetch nedostupen')
    t0 = time.time()
    d = await asyncio.wait_for(_raw_fetch_json(url), sec)
    ms = int((time.time() - t0) * 1000)
    log.ok('FETCH ' + str(ms) + 'ms -> ' + url[:90])
    return d

def filtr_kusok(raw, num, page, limit, diff, only_files, q):
    filtr = []
    ql = str(q or '').lower().strip()
    for a in raw:
        if not isinstance(a, dict):
            continue
        if diff != 'all' and str(a.get('difficulty')) != str(diff):
            continue
        if only_files and not a.get('files'):
            continue
        if ql:
            s = (str(a.get('taskId', '')) + ' ' + str(a.get('comment', '')) + ' ' + str(a.get('text', ''))).lower()
            if ql not in s:
                continue
        filtr.append(a)
    st = (int(page) - 1) * int(limit)
    kusok = filtr[st:st + int(limit)]
    sp = []
    for x in kusok:
        z = norm_zadacha(x, num)
        if z:
            sp.append(z)
    return sp, len(filtr)

async def zapros_api(put):
    global rezhim
    k = 'api:' + put
    c = storage.dai_kesh(k)
    if c is not None:
        log.info('CACHE HIT ' + put)
        return c

    full = config.sait + put
    gas = cloud.dai_url()

    if fetch is not None:
        try:
            log.info('TRY DIRECT ' + full)
            d = await fetch_json_safe(full, 6)
            rezhim = 'direct'
            storage.pishi_kesh(k, d)
            return d
        except Exception as err:
            log.oshibka('DIRECT FAIL ' + put + ': ' + type(err).__name__ + ' ' + str(err))

    if gas and fetch is not None:
        try:
            log.info('TRY GAS proxy_api ' + put)
            d = await fetch_json_safe(gas + '?action=proxy_api&endpoint=' + cloud.zakod(put), 20)
            if isinstance(d, dict) and d.get('ok') and 'data' in d:
                rezhim = 'gas_proxy'
                storage.pishi_kesh(k, d['data'])
                return d['data']
            log.oshibka('GAS proxy_api bad response: ' + str(d)[:160])
        except Exception as err:
            log.oshibka('GAS proxy_api FAIL ' + put + ': ' + type(err).__name__ + ' ' + str(err))
    else:
        log.info('GAS URL ne zadan (propusk)')

    if fetch is not None:
        proksi = [
            'https://api.allorigins.win/raw?url=' + cloud.zakod(full),
            'https://corsproxy.io/?' + cloud.zakod(full)
        ]
        for u in proksi:
            try:
                log.info('TRY RELAY ' + u[:65])
                d = await fetch_json_safe(u, 9)
                rezhim = 'cors_relay'
                storage.pishi_kesh(k, d)
                return d
            except Exception as err:
                log.oshibka('RELAY FAIL: ' + str(err))

    rezhim = 'offline'
    raise Exception('Нет связи с kompege.ru')

async def zagruzit_stranicu(n, page=1, limit=15, diff='all', only_files=False, q='', refresh=False):
    global rezhim
    num = int(n)
    ck = 'static_num_' + str(num)
    log.info('LOAD TASKS num=' + str(num) + ' page=' + str(page) + ' refresh=' + str(refresh))

    if not refresh:
        c = storage.dai_kesh(ck)
        if isinstance(c, list):
            sp, tot = filtr_kusok(c, num, page, limit, diff, only_files, q)
            log.ok('TASKS FROM MEM CACHE: ' + str(len(sp)) + '/' + str(tot))
            return {'live': True, 'mode': 'local_data', 'total': tot, 'tasks': sp}

        if fetch is not None:
            try:
                log.info('TRY STATIC ./data/num_' + str(num) + '.json')
                d = await fetch_json_safe('./data/num_' + str(num) + '.json', 5)
                if isinstance(d, list) and len(d) > 0:
                    rezhim = 'direct'
                    storage.pishi_kesh(ck, d)
                    sp, tot = filtr_kusok(d, num, page, limit, diff, only_files, q)
                    log.ok('TASKS FROM STATIC data/: ' + str(len(sp)) + '/' + str(tot))
                    return {'live': True, 'mode': 'local_data', 'total': tot, 'tasks': sp}
            except Exception as err:
                log.info('STATIC data/ miss num=' + str(num) + ': ' + type(err).__name__ + ' ' + str(err))

    if fetch is not None:
        try:
            log.info('TRY DIRECT kompege num=' + str(num))
            raw = await fetch_json_safe(config.sait + '/api/v1/task/number/' + str(num), 7)
            if isinstance(raw, list) and len(raw) > 0:
                rezhim = 'direct'
                storage.pishi_kesh(ck, raw)
                sp, tot = filtr_kusok(raw, num, page, limit, diff, only_files, q)
                log.ok('TASKS FROM DIRECT: ' + str(len(sp)) + '/' + str(tot))
                return {'live': True, 'mode': 'direct', 'total': tot, 'tasks': sp}
        except Exception as err:
            log.oshibka('DIRECT num=' + str(num) + ' FAIL: ' + str(err))

    gas = cloud.dai_url()
    if gas and fetch is not None:
        try:
            u = (
                gas + '?action=tasks_page&num=' + str(num) +
                '&page=' + str(page) + '&limit=' + str(limit) +
                '&diff=' + cloud.zakod(diff) +
                '&files=' + ('1' if only_files else '0') +
                '&q=' + cloud.zakod(q) +
                '&refresh=' + ('1' if refresh else '0')
            )
            log.info('TRY GAS tasks_page num=' + str(num))
            d = await fetch_json_safe(u, 22)
            if isinstance(d, dict) and d.get('ok') and isinstance(d.get('tasks'), list):
                rezhim = 'gas_proxy'
                sp = []
                for x in d['tasks']:
                    z = norm_zadacha(x, num)
                    if z:
                        sp.append(z)
                log.ok('TASKS FROM GAS: ' + str(len(sp)) + '/' + str(d.get('total', 0)))
                return {'live': True, 'mode': 'gas_proxy', 'total': int(d.get('total', len(sp))), 'tasks': sp}
            log.oshibka('GAS tasks_page bad resp: ' + str(d)[:180])
        except Exception as err:
            log.oshibka('GAS tasks_page FAIL: ' + str(err))
    else:
        log.oshibka('GAS URL pust — propusk GAS tasks_page')

    sp = []
    for x in sample_data.po_nomeru(num):
        z = norm_zadacha(x, num)
        if z:
            sp.append(z)
    log.oshibka('FALLBACK TO OFFLINE SAMPLE DATA (' + str(len(sp)) + ')')
    return {'live': False, 'mode': 'offline', 'total': len(sp), 'tasks': sp}

async def zagruzit_arhiv(refresh=False):
    global rezhim
    k = 'archive_live'
    log.info('LOAD ARCHIVE refresh=' + str(refresh))
    if not refresh:
        c = storage.dai_kesh(k)
        if c:
            log.ok('ARCHIVE FROM MEM CACHE')
            return {'live': True, 'years': c}
        if fetch is not None:
            try:
                log.info('TRY STATIC ./data/archive.json')
                d = await fetch_json_safe('./data/archive.json', 5)
                if isinstance(d, list) and len(d) > 0:
                    rezhim = 'direct'
                    storage.pishi_kesh(k, d)
                    log.ok('ARCHIVE FROM STATIC data/: ' + str(len(d)) + ' years')
                    return {'live': True, 'years': d}
            except Exception as err:
                log.info('STATIC archive.json miss: ' + str(err))

    gas = cloud.dai_url()
    if gas and fetch is not None:
        try:
            log.info('TRY GAS get_archive')
            d = await fetch_json_safe(gas + '?action=get_archive&refresh=' + ('1' if refresh else '0'), 22)
            if isinstance(d, dict) and d.get('ok') and isinstance(d.get('years'), list) and len(d['years']) > 0:
                rezhim = 'gas_proxy'
                storage.pishi_kesh(k, d['years'])
                log.ok('ARCHIVE FROM GAS: ' + str(len(d['years'])) + ' years')
                return {'live': True, 'years': d['years']}
            log.oshibka('GAS get_archive bad resp: ' + str(d)[:180])
        except Exception as err:
            log.oshibka('GAS get_archive FAIL: ' + str(err))
    else:
        log.oshibka('GAS URL pust — propusk get_archive')

    log.oshibka('ARCHIVE FALLBACK TO SAMPLE (10 variants)')
    return {'live': False, 'years': sample_data.arhiv}

async def zagruzit_id(tid):
    s = ''.join([c for c in str(tid) if c.isdigit()])
    if not s:
        raise Exception('Введите числовой ID')
    try:
        raw = await zapros_api('/api/v1/task/' + s)
        return {'live': True, 'mode': rezhim, 'task': norm_zadacha(raw)}
    except Exception as err:
        x = sample_data.po_id(s)
        if x:
            return {'live': False, 'mode': 'offline', 'error': str(err), 'task': norm_zadacha(x)}
        raise err

async def zagruzit_kim(kim):
    s = ''.join([c for c in str(kim) if c.isdigit()])
    if not s:
        raise Exception('Введите номер КИМ')
    try:
        raw = await zapros_api('/api/v1/variant/kim/' + s)
        spisok = []
        rt = raw.get('tasks', []) if isinstance(raw, dict) else []
        for i in range(len(rt)):
            z = norm_zadacha(rt[i], rt[i].get('number', i + 1))
            if z:
                spisok.append(z)
        return {
            'live': True,
            'mode': rezhim,
            'kim': s,
            'title': (raw.get('title') if isinstance(raw, dict) and raw.get('title') else 'Вариант КИМ № ' + s),
            'tasks': spisok
        }
    except Exception as err:
        fb = sample_data.demo_var(s)
        spisok = []
        for i in range(len(fb['tasks'])):
            z = norm_zadacha(fb['tasks'][i], fb['tasks'][i].get('number', i + 1))
            if z:
                spisok.append(z)
        return {'live': False, 'mode': 'offline', 'error': str(err), 'kim': s, 'title': fb['title'], 'tasks': spisok}

async def _raw_fetch_text(url):
    r = await fetch(url)
    if not r.ok:
        raise Exception('HTTP ' + str(r.status))
    return str(await r.text())

async def zagruzit_tekst_faila(f):
    try:
        t = await asyncio.wait_for(_raw_fetch_text(f['url']), 6)
        return t[:15000]
    except Exception as err:
        log.oshibka('FILE DIRECT FAIL: ' + str(err))
    gas = cloud.dai_url()
    rp = f.get('rawPath', '')
    if gas and rp.startswith('/') and fetch is not None:
        d = await fetch_json_safe(gas + '?action=proxy_file&path=' + cloud.zakod(rp), 12)
        if isinstance(d, dict) and d.get('ok') and d.get('textPreview') is not None:
            return str(d['textPreview'])
    raise Exception('Не удалось прочитать файл')
