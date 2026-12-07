import asyncio
import time
from pyscript import document, window
from pyscript.ffi import create_proxy

import config
import storage
import cloud
import parser
import views
import log

tek_ekran = 'home'
kliki_logo = []

def primenit_temu(t):
    document.documentElement.setAttribute('data-theme', t)
    btn = document.getElementById('themeToggleBtn')
    if btn:
        btn.textContent = '☀️' if t == 'dark' else '🌙'

def toast(s):
    host = document.getElementById('toastContainer')
    if not host:
        return
    el = document.createElement('div')
    el.className = 'toast'
    el.textContent = str(s)
    host.appendChild(el)
    async def ubrat():
        await asyncio.sleep(3.0)
        try:
            el.remove()
        except Exception:
            pass
    asyncio.create_task(ubrat())

def otkrit_konsol(force=None):
    m = document.getElementById('secretConsoleModal')
    if not m:
        return
    otkr = m.classList.contains('open')
    nxt = force if isinstance(force, bool) else (not otkr)
    if nxt:
        m.classList.add('open')
        inp = document.getElementById('dbgGasInput')
        if inp:
            inp.value = cloud.dai_url()
        log.obnovit_dom()
    else:
        m.classList.remove('open')

def kopirovat_log():
    txt = log.ves_tekst() or '(пусто)'
    try:
        window.navigator.clipboard.writeText(txt)
        toast('Лог скопирован')
        return
    except Exception:
        pass
    try:
        ta = document.createElement('textarea')
        ta.value = txt
        document.body.appendChild(ta)
        ta.select()
        document.execCommand('copy')
        ta.remove()
        toast('Лог скопирован')
    except Exception:
        toast('Выделите и скопируйте текст вручную')

def pererisovat():
    box = document.getElementById('appView')
    if not box:
        return
    if tek_ekran == 'home':
        box.innerHTML = views.risovat_glavnuyu()
    elif tek_ekran == 'tasks':
        box.innerHTML = views.risovat_zadachi()
    elif tek_ekran == 'variants':
        box.innerHTML = views.risovat_varianty()
    elif tek_ekran == 'station':
        box.innerHTML = views.risovat_stanciyu()
    parser.render_math(box)

def pereiti(ekran, n=None):
    global tek_ekran
    tek_ekran = ekran
    log.info('ROUTE -> ' + str(ekran) + (' num=' + str(n) if n is not None else ''))
    btns = document.querySelectorAll('.kege-nav-btn')
    for i in range(btns.length):
        b = btns.item(i)
        if b.getAttribute('data-route') == ekran:
            b.classList.add('active')
        else:
            b.classList.remove('active')
    if ekran == 'tasks':
        if n is not None or not views.sost_zad['tasks']:
            asyncio.create_task(zagruzit_zadachi_nom(n if n is not None else views.sost_zad['number'], 1))
            return
    if ekran == 'variants' and not views.sost_arh['loaded']:
        asyncio.create_task(zagruzit_arhiv_live(False))
        return
    pererisovat()
    window.scrollTo(0, 0)

async def zagruzit_arhiv_live(refresh=False):
    views.sost_arh['loading'] = True
    pererisovat()
    try:
        res = await parser.zagruzit_arhiv(refresh)
        views.sost_arh['years'] = res['years']
        views.sost_arh['loaded'] = True
        vsego = 0
        for y in res['years']:
            for g in y.get('groups', []):
                vsego += len(g.get('items', []))
        views.sost_arh['info'] = 'Доступно вариантов: ' + str(vsego)
    except Exception as err:
        log.oshibka('zagruzit_arhiv_live: ' + str(err))
        views.sost_arh['info'] = 'Показаны основные варианты'
    views.sost_arh['loading'] = False
    pererisovat()

async def zagruzit_zadachi_nom(n, page=1, refresh=False):
    views.sost_zad['number'] = int(n)
    views.sost_zad['page'] = int(page)
    views.sost_zad['loading'] = True
    pererisovat()
    try:
        res = await parser.zagruzit_stranicu(
            views.sost_zad['number'],
            page=views.sost_zad['page'],
            limit=views.sost_zad['per_page'],
            diff=views.sost_zad['diff'],
            only_files=views.sost_zad['only_files'],
            q=views.sost_zad['search_txt'],
            refresh=refresh
        )
        views.sost_zad['tasks'] = res['tasks']
        views.sost_zad['total'] = res.get('total', len(res['tasks']))
        views.sost_zad['info'] = 'Найдено заданий: ' + str(views.sost_zad['total'])
    except Exception as err:
        log.oshibka('zagruzit_zadachi_nom: ' + str(err))
        views.sost_zad['tasks'] = []
        views.sost_zad['total'] = 0
        views.sost_zad['info'] = 'Не удалось загрузить задания. Попробуйте обновить страницу.'
    views.sost_zad['loading'] = False
    pererisovat()

async def zagruzit_zadachu_id(tid):
    views.sost_zad['loading'] = True
    pererisovat()
    try:
        res = await parser.zagruzit_id(tid)
        views.sost_zad['tasks'] = [res['task']] if res.get('task') else []
        views.sost_zad['total'] = len(views.sost_zad['tasks'])
        views.sost_zad['page'] = 1
        views.sost_zad['info'] = 'Найдена задача № ' + str(tid) if views.sost_zad['tasks'] else 'Задача не найдена'
    except Exception as err:
        log.oshibka('zagruzit_zadachu_id: ' + str(err))
        views.sost_zad['tasks'] = []
        views.sost_zad['total'] = 0
        views.sost_zad['info'] = 'Задача с таким номером не найдена'
    views.sost_zad['loading'] = False
    pererisovat()

async def zapustit_timer():
    while True:
        await asyncio.sleep(1)
        if tek_ekran == 'station' and not views.sost_st['finished'] and not views.sost_st['loading'] and views.sost_st['tasks']:
            if views.sost_st['sec'] > 0:
                views.sost_st['sec'] -= 1
                el = document.getElementById('stTimerDisplay')
                if el:
                    el.textContent = views.format_vremya(views.sost_st['sec'])

async def otkrit_kim(kim):
    global tek_ekran
    tek_ekran = 'station'
    log.info('OPEN KIM ' + str(kim))
    btns = document.querySelectorAll('.kege-nav-btn')
    for i in range(btns.length):
        b = btns.item(i)
        if b.getAttribute('data-route') == 'station':
            b.classList.add('active')
        else:
            b.classList.remove('active')
    views.sost_st['kim'] = str(kim)
    views.sost_st['loading'] = True
    views.sost_st['finished'] = False
    views.sost_st['answers'] = {}
    views.sost_st['idx'] = 0
    views.sost_st['sec'] = 3 * 3600 + 55 * 60
    pererisovat()
    try:
        res = await parser.zagruzit_kim(kim)
        views.sost_st['title'] = res['title']
        views.sost_st['tasks'] = res['tasks']
        log.ok('KIM LOADED tasks=' + str(len(res['tasks'])) + ' live=' + str(res['live']))
    except Exception as err:
        log.oshibka('otkrit_kim: ' + str(err))
        views.sost_st['tasks'] = []
        toast('Не удалось загрузить вариант')
    views.sost_st['loading'] = False
    pererisovat()

def sohr_tek_st():
    box = document.getElementById('appView')
    if box:
        v = parser.prochitat_setku(box, 'station_active')
        views.sost_st['answers'][views.sost_st['idx']] = v

async def sinh_oblako():
    if not cloud.est_gas():
        return
    try:
        a = await cloud.poluchit_progres()
        if isinstance(a, dict) and a.get('ok') and a.get('data'):
            storage.sliyanie_solved(a['data'])
    except Exception as err:
        log.oshibka('sinh_oblako: ' + str(err))

async def otkrit_prosmotr_faila(f):
    m = document.getElementById('filePreviewModal')
    t = document.getElementById('filePreviewTitle')
    pre = document.getElementById('filePreviewContent')
    dl = document.getElementById('filePreviewDownload')
    if not m or not t or not pre or not dl:
        return
    t.textContent = 'Файл: ' + f['name']
    dl.setAttribute('href', f['url'])
    dl.setAttribute('download', f['name'])
    pre.textContent = 'Загрузка файла...'
    m.classList.add('open')
    try:
        txt = await parser.zagruzit_tekst_faila(f)
        pre.textContent = txt or '(Файл пуст)'
    except Exception as err:
        log.oshibka('preview file: ' + str(err))
        pre.textContent = 'Предпросмотр недоступен — нажмите «Скачать» выше.'

async def podgruzit_kom(tid):
    if not cloud.est_gas():
        return
    try:
        r = await cloud.poluchit_kom(tid)
        if isinstance(r, dict) and r.get('ok') and r.get('comments') is not None:
            storage.zadat_kom(tid, r['comments'])
            el = document.querySelector('[data-comments-list="' + str(tid) + '"]')
            if el:
                el.innerHTML = views.html_kommentov(r['comments'])
    except Exception as err:
        log.oshibka('podgruzit_kom: ' + str(err))

async def dbg_ping_gas():
    try:
        r = await cloud.ping()
        log.ok('PING RESULT: ' + str(r))
    except Exception as err:
        log.oshibka('PING FAIL: ' + str(err))

def obrab_klik(e):
    t = e.target
    if not t:
        return

    if t.tagName == 'IMG' and t.getAttribute('data-lightbox') == '1':
        document.getElementById('lightboxImg').setAttribute('src', t.getAttribute('src'))
        document.getElementById('lightboxModal').classList.add('open')
        return

    if t.id == 'lightboxModal':
        t.classList.remove('open')
        return

    el = t.closest('button, [data-route], [data-go-route], [data-open-kim], [data-jump-num], [data-chip-num], #brandHomeBtn')
    if not el:
        return

    eid = el.id or ''

    if eid == 'brandHomeBtn':
        now = time.time()
        kliki_logo.append(now)
        while kliki_logo and now - kliki_logo[0] > 3.0:
            kliki_logo.pop(0)
        if len(kliki_logo) >= 5:
            kliki_logo.clear()
            otkrit_konsol()
            return
        pereiti('home')
        return

    if eid == 'dbgClose':
        otkrit_konsol(False)
        return
    if eid == 'dbgClearLog':
        log.ochistit()
        return
    if eid == 'dbgCopyLog':
        kopirovat_log()
        return
    if eid == 'dbgTestGas':
        asyncio.create_task(dbg_ping_gas())
        return
    if eid == 'dbgTestNum1':
        asyncio.create_task(zagruzit_zadachi_nom(1, 1, True))
        return
    if eid == 'dbgTestArch':
        asyncio.create_task(zagruzit_arhiv_live(True))
        return
    if eid == 'dbgSaveGas':
        u = str(document.getElementById('dbgGasInput').value).strip()
        storage.sohr_nastr({'gasUrl': u})
        log.ok('GAS URL sohranen: ' + (u[:50] + '...' if len(u) > 50 else u))
        toast('GAS URL сохранён')
        return

    if eid == 'themeToggleBtn':
        cur = document.documentElement.getAttribute('data-theme')
        nxt = 'light' if cur == 'dark' else 'dark'
        storage.sohr_nastr({'theme': nxt})
        primenit_temu(nxt)
        return
    if eid == 'closeFilePreviewBtn':
        document.getElementById('filePreviewModal').classList.remove('open')
        return

    r = el.getAttribute('data-route') or el.getAttribute('data-go-route')
    if r:
        pereiti(r)
        return

    k = el.getAttribute('data-open-kim')
    if k:
        asyncio.create_task(otkrit_kim(k))
        return

    if eid == 'homeKimLaunchBtn':
        v = str(document.getElementById('homeKimInput').value).strip()
        if v:
            asyncio.create_task(otkrit_kim(v))
        return
    if eid == 'varKimBtn':
        v = str(document.getElementById('varKimInput').value).strip()
        if v:
            asyncio.create_task(otkrit_kim(v))
        return
    if eid == 'btnRefreshArchive':
        asyncio.create_task(zagruzit_arhiv_live(True))
        return
    if eid == 'stEmptyLaunch':
        v = str(document.getElementById('stEmptyKim').value).strip()
        if v:
            asyncio.create_task(otkrit_kim(v))
        return

    jn = el.getAttribute('data-jump-num')
    if jn:
        pereiti('tasks', int(jn))
        return

    cn = el.getAttribute('data-chip-num')
    if cn:
        asyncio.create_task(zagruzit_zadachi_nom(int(cn), 1))
        return

    if eid == 'taskIdSearchBtn':
        v = str(document.getElementById('taskIdSearch').value).strip()
        views.sost_zad['search_id'] = v
        if v:
            asyncio.create_task(zagruzit_zadachu_id(v))
        return
    if eid == 'taskFilterApplyBtn':
        inp = document.getElementById('taskTextFilter')
        views.sost_zad['search_txt'] = str(inp.value).strip() if inp else ''
        asyncio.create_task(zagruzit_zadachi_nom(views.sost_zad['number'], 1))
        return
    if eid == 'btnRefreshParse':
        asyncio.create_task(zagruzit_zadachi_nom(views.sost_zad['number'], 1, True))
        return
    if eid == 'prevPageBtn':
        if views.sost_zad['page'] > 1:
            asyncio.create_task(zagruzit_zadachi_nom(views.sost_zad['number'], views.sost_zad['page'] - 1))
            window.scrollTo(0, 0)
        return
    if eid == 'nextPageBtn':
        asyncio.create_task(zagruzit_zadachi_nom(views.sost_zad['number'], views.sost_zad['page'] + 1))
        window.scrollTo(0, 0)
        return

    add_r = el.getAttribute('data-add-grid-row')
    if add_r:
        wrap = document.querySelector('[data-grid-wrap="' + add_r + '"]')
        if wrap:
            parser.dobav_stroku(wrap, add_r, int(wrap.getAttribute('data-cols') or 2))
        return

    sa = el.getAttribute('data-show-answer')
    if sa:
        box = document.querySelector('[data-answer-box="' + sa + '"]')
        if box:
            otkr = box.style.display != 'none'
            box.style.display = 'none' if otkr else 'block'
            el.textContent = 'Показать ответ' if otkr else 'Скрыть ответ'
        return

    ca = el.getAttribute('data-check-answer')
    if ca:
        z = None
        for x in views.sost_zad['tasks']:
            if str(x['taskId']) == str(ca):
                z = x
                break
        fb = document.querySelector('[data-feedback="' + ca + '"]')
        root = document.getElementById('appView')
        if z and fb and root:
            u = parser.prochitat_setku(root, 'task_' + ca)
            if not u:
                return
            ev = parser.proverit_otvet(z, u)
            if ev['ok']:
                fb.textContent = ('✓ Верно! (' + str(ev['score']) + '/' + str(ev['maxScore']) + ')') if ev['maxScore'] > 1 else '✓ Верно!'
                fb.className = 'check-feedback ok'
                storage.perekl_resh(ca, True)
                if cloud.est_gas():
                    asyncio.create_task(cloud.sohranit_progres(storage.dai_solved()))
                card = document.querySelector('.task-card[data-task-id="' + ca + '"]')
                if card:
                    card.classList.add('is-solved')
            elif ev['partial']:
                fb.textContent = '◐ Частично (' + str(ev['score']) + '/' + str(ev['maxScore']) + ')'
                fb.className = 'check-feedback'
                fb.style.color = 'var(--warning)'
            else:
                fb.textContent = '✗ Неверно'
                fb.className = 'check-feedback err'
        return

    ts = el.getAttribute('data-toggle-solved')
    if ts:
        storage.perekl_resh(ts)
        if cloud.est_gas():
            asyncio.create_task(cloud.sohranit_progres(storage.dai_solved()))
        pererisovat()
        return

    tc = el.getAttribute('data-toggle-comments')
    if tc:
        box = document.querySelector('[data-comments-box="' + tc + '"]')
        if box:
            skryt = box.style.display == 'none'
            box.style.display = 'block' if skryt else 'none'
            if skryt:
                asyncio.create_task(podgruzit_kom(tc))
        return

    sc = el.getAttribute('data-submit-comment')
    if sc:
        inp = document.querySelector('[data-comment-input="' + sc + '"]')
        txt = str(inp.value).strip() if inp else ''
        if not txt:
            return
        avt = storage.dai_nastr().get('userName', 'Гость')
        kom = {'id': 'c_' + str(int(time.time() * 1000)), 'author': avt, 'text': txt, 'createdAt': 'только что'}
        obn = storage.dobav_kom(sc, kom)
        inp.value = ''
        lst = document.querySelector('[data-comments-list="' + sc + '"]')
        if lst:
            lst.innerHTML = views.html_kommentov(obn)
        if cloud.est_gas():
            asyncio.create_task(cloud.dobavit_kom(sc, avt, txt, ''))
        toast('Комментарий добавлен')
        return

    pf = el.getAttribute('data-preview-file')
    if pf:
        a, b = pf.split(':')
        for x in views.sost_zad['tasks']:
            if str(x['taskId']) == str(a):
                f = x['files'][int(b)]
                asyncio.create_task(otkrit_prosmotr_faila(f))
                break
        return

    si = el.getAttribute('data-st-idx')
    if si is not None:
        sohr_tek_st()
        views.sost_st['idx'] = int(si)
        pererisovat()
        return

    if eid == 'stSaveAnsBtn':
        sohr_tek_st()
        toast('Ответ сохранён')
        pererisovat()
        return
    if eid == 'stPrevBtn':
        sohr_tek_st()
        if views.sost_st['idx'] > 0:
            views.sost_st['idx'] -= 1
            pererisovat()
        return
    if eid == 'stNextBtn':
        sohr_tek_st()
        if views.sost_st['idx'] < len(views.sost_st['tasks']) - 1:
            views.sost_st['idx'] += 1
            pererisovat()
        return
    if eid == 'stFinishBtn':
        sohr_tek_st()
        views.sost_st['finished'] = True
        pererisovat()
        if cloud.est_gas():
            asyncio.create_task(cloud.sohranit_progres(storage.dai_solved()))
        return
    if eid == 'stBackToExam':
        views.sost_st['finished'] = False
        pererisovat()
        return

def obrab_change(e):
    t = e.target
    if not t:
        return
    eid = t.id or ''
    if eid == 'taskNumSelect':
        asyncio.create_task(zagruzit_zadachi_nom(int(t.value), 1))
    elif eid == 'taskDiffSelect':
        views.sost_zad['diff'] = str(t.value)
        asyncio.create_task(zagruzit_zadachi_nom(views.sost_zad['number'], 1))
    elif eid == 'chkOnlyFiles':
        views.sost_zad['only_files'] = bool(t.checked)
        asyncio.create_task(zagruzit_zadachi_nom(views.sost_zad['number'], 1))
    elif eid == 'chkOnlyUnsolved':
        views.sost_zad['only_unsolved'] = bool(t.checked)
        pererisovat()

def obrab_paste(e):
    t = e.target
    if not t or not t.classList or not t.classList.contains('kege-cell-input'):
        return
    cd = e.clipboardData or window.clipboardData
    if not cd:
        return
    txt = str(cd.getData('text') or '').strip()
    if (' ' not in txt) and ('\n' not in txt) and ('\t' not in txt):
        return
    e.preventDefault()
    gid = t.getAttribute('data-grid-id')
    sr = int(t.getAttribute('data-r'))
    sc = int(t.getAttribute('data-c'))
    wrap = document.querySelector('[data-grid-wrap="' + gid + '"]')
    if not wrap:
        return
    stolb = int(wrap.getAttribute('data-cols') or 2)
    mat = parser.razbit_otvet(txt, stolb)
    tbody = wrap.querySelector('tbody')
    for dr in range(len(mat)):
        tr_idx = sr + dr
        while tbody.rows.length <= tr_idx:
            parser.dobav_stroku(wrap, gid, stolb)
        row = mat[dr]
        for dc in range(len(row)):
            tc_idx = sc + dc
            cell = wrap.querySelector('[data-grid-id="' + gid + '"][data-r="' + str(tr_idx) + '"][data-c="' + str(tc_idx) + '"]')
            if cell:
                cell.value = row[dc]
    if gid == 'station_active':
        sohr_tek_st()

def obrab_klav(e):
    if getattr(e, 'ctrlKey', False) and getattr(e, 'shiftKey', False) and str(getattr(e, 'code', '')) == 'KeyL':
        e.preventDefault()
        otkrit_konsol()

def start():
    log.info('START KEGE v' + config.versiya + ' | GAS=' + ('SET' if cloud.est_gas() else 'EMPTY'))
    primenit_temu(storage.dai_nastr().get('theme', 'light'))
    document.body.addEventListener('click', create_proxy(obrab_klik))
    document.body.addEventListener('change', create_proxy(obrab_change))
    document.body.addEventListener('paste', create_proxy(obrab_paste))
    window.addEventListener('keydown', create_proxy(obrab_klav))
    asyncio.create_task(zapustit_timer())
    if cloud.est_gas():
        asyncio.create_task(sinh_oblako())
    if str(window.location.hash) == '#debug':
        otkrit_konsol(True)
    pereiti('home')

start()
