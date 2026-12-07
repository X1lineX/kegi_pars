import config
import storage
import sample_data
import parser

sost_zad = {
    'number': 1,
    'diff': 'all',
    'search_id': '',
    'search_txt': '',
    'only_files': False,
    'only_unsolved': False,
    'page': 1,
    'per_page': 15,
    'total': 0,
    'tasks': [],
    'loading': False,
    'info': ''
}

sost_arh = {
    'years': sample_data.arhiv,
    'loaded': False,
    'loading': False,
    'info': ''
}

sost_st = {
    'kim': '25203213',
    'title': 'Станция КЕГЭ',
    'tasks': [],
    'idx': 0,
    'answers': {},
    'finished': False,
    'sec': 3 * 3600 + 55 * 60,
    'loading': False
}

def ikonka_faila(imya):
    a = str(imya or '').split('.')[-1].lower()
    if a in ('xlsx', 'xls', 'ods', 'csv'):
        return '📊'
    if a in ('txt', 'log'):
        return '📄'
    if a in ('docx', 'doc', 'rtf', 'pdf'):
        return '📝'
    if a in ('zip', 'rar', '7z'):
        return '📦'
    return '📎'

def mozhno_prosmotr(imya):
    a = str(imya or '').split('.')[-1].lower()
    return a in ('txt', 'csv', 'json', 'py')

def format_vremya(sec):
    h = sec // 3600
    m = (sec % 3600) // 60
    s = sec % 60
    return f'{h:02d}:{m:02d}:{s:02d}'

def html_kommentov(spisok):
    if not spisok:
        return '<div style="font-size:13px;color:var(--text-muted);">Комментариев пока нет.</div>'
    a = []
    for c in spisok:
        a.append(
            '<div style="padding:8px 10px;border:1px solid var(--border);border-radius:5px;margin-bottom:6px;background:var(--surface-alt);">'
            '<div style="font-size:12px;color:var(--text-muted);margin-bottom:3px;"><b>' + parser.ekr(c.get('author', 'Гость')) + '</b> · ' + parser.ekr(c.get('createdAt', '')) + '</div>'
            '<div style="font-size:13.5px;white-space:pre-wrap;">' + parser.ekr(c.get('text', '')) + '</div></div>'
        )
    return ''.join(a)

def risovat_glavnuyu():
    sv = storage.dai_solved()
    n1 = len(sv.get('solvedTasks', {}))
    n2 = len(sv.get('solvedVariants', {}))
    nov_html = []
    for x in sample_data.novosti:
        nov_html.append(
            '<li><div><span class="news-date">' + x['date'] + '</span>'
            '<span style="margin-left:6px;">' + parser.ekr(x['text']) + '</span></div>'
            '<button class="btn btn-sm" data-open-kim="' + x['kim'] + '">Решать</button></li>'
        )
    chips = []
    for num, nazv in config.nomera:
        chips.append('<button class="num-chip" data-jump-num="' + str(num) + '" title="' + str(num) + '. ' + parser.ekr(nazv) + '">' + str(num) + '</button>')

    return (
        '<div class="home-hero-grid">'
        '<div class="kege-card" style="margin-bottom:0;">'
        '<h1 class="kege-title">Тренажёр станции КЕГЭ</h1>'
        '<p style="margin:0 0 12px;">Платформа для подготовки к ЕГЭ по информатике в компьютерной форме: актуальная база заданий 1–27, открытые и авторские варианты, а также эмулятор экзаменационной станции.</p>'
        '<p class="kege-subtitle" style="margin-bottom:14px;">Все схемы, таблицы, формулы и прикреплённые файлы открываются прямо в заданиях, а ваши результаты и решённые задачи сохраняются автоматически.</p>'
        '<div style="display:flex;flex-wrap:wrap;gap:10px;margin-bottom:16px;">'
        '<button class="btn btn-primary" data-go-route="tasks">Открыть базу заданий</button>'
        '<button class="btn" data-go-route="variants">Все варианты</button>'
        '<button class="btn" data-open-kim="25203213">Запустить экзамен</button>'
        '</div>'
        '<div style="border-top:1px solid var(--border);padding-top:14px;">'
        '<div style="font-size:13.5px;font-weight:600;margin-bottom:6px;">Открыть вариант по номеру КИМ:</div>'
        '<div class="kim-launch-box">'
        '<input type="text" id="homeKimInput" class="kege-input" placeholder="Например: 25203213" value="25203213"/>'
        '<button class="btn btn-primary" id="homeKimLaunchBtn">Открыть</button>'
        '</div></div></div>'
        '<div class="kege-card" style="margin-bottom:0;">'
        '<h2 class="kege-title" style="font-size:18px;">Новые варианты</h2>'
        '<ul class="news-list">' + ''.join(nov_html) + '</ul>'
        '<div style="margin-top:14px;padding-top:12px;border-top:1px solid var(--border);display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:8px;">'
        '<div style="display:flex;gap:6px;align-items:center;">'
        '<span class="diff-badge diff-0">Базовый</span><span class="diff-badge diff-1">Средний</span><span class="diff-badge diff-2">Сложный</span>'
        '</div>'
        '<div style="font-size:13px;color:var(--text-muted);">Решено задач: <b>' + str(n1) + '</b> · Вариантов: <b>' + str(n2) + '</b></div>'
        '</div></div></div>'
        '<div class="kege-card">'
        '<div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:10px;margin-bottom:10px;">'
        '<h2 class="kege-title" style="font-size:18px;margin:0;">Задания по номерам (1–27)</h2>'
        '<span style="font-size:13px;color:var(--text-muted);">Выберите номер задания ЕГЭ</span>'
        '</div><div class="number-chips">' + ''.join(chips) + '</div></div>'
        '<div style="text-align:center;font-size:12.5px;color:var(--text-muted);margin-top:8px;">КЕГЭ · Версия ' + parser.ekr(config.versiya) + '</div>'
    )

def kartochka_zadachi(t):
    tid = str(t['taskId'])
    resh = storage.resh_li(tid)
    sl = config.slozhnost.get(t['difficulty'], 'Базовый')
    kom = storage.dai_kom(tid)

    f_html = ''
    if t['files']:
        a = []
        for idx in range(len(t['files'])):
            f = t['files'][idx]
            a.append(
                '<a class="file-chip" href="' + parser.ekr(f['url']) + '" target="_blank" rel="noopener" download="' + parser.ekr(f['name']) + '">'
                '<span>' + ikonka_faila(f['name']) + '</span><span>' + parser.ekr(f['name']) + '</span></a>'
            )
            if mozhno_prosmotr(f['name']):
                a.append('<button class="btn btn-sm" data-preview-file="' + tid + ':' + str(idx) + '">Просмотр</button>')
        f_html = '<div class="task-files-bar"><span class="task-files-label">Файлы к заданию:</span>' + ''.join(a) + '</div>'

    vid = '<a class="btn btn-sm" href="' + parser.ekr(t['videourl']) + '" target="_blank" rel="noopener">▶ Видеоразбор</a>' if t['videourl'] else ''
    ist = '<span class="task-source-tag">' + parser.ekr(t['comment']) + '</span>' if t['comment'] else ''
    r_bad = '<span class="solved-badge">✓ решено</span>' if resh else ''

    return (
        '<article class="task-card ' + ('is-solved' if resh else '') + '" data-task-id="' + tid + '">'
        '<div class="task-card-header"><div class="task-meta-left">'
        '<span class="task-num-tag">' + str(t['number']) + '</span>'
        '<span class="task-id-link">№ ' + tid + '</span>'
        + ist + '<span class="diff-badge diff-' + str(t['difficulty']) + '">' + sl + '</span>' + r_bad +
        '</div><div style="display:flex;gap:6px;flex-wrap:wrap;">'
        '<button class="btn btn-sm" data-toggle-solved="' + tid + '">' + ('Снять отметку' if resh else 'Отметить решённым') + '</button>'
        '<button class="btn btn-sm" data-toggle-comments="' + tid + '">💬 Комментарии (' + str(len(kom)) + ')</button>'
        '</div></div>'
        '<div class="task-card-body"><div class="kege-task-content">' + t['html'] + '</div>' + f_html + '</div>'
        '<div class="task-card-footer"><div class="answer-check-group" style="align-items:flex-end;">'
        + parser.html_setki(t, 'task_' + tid, '') +
        '<div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">'
        '<button class="btn btn-primary btn-sm" data-check-answer="' + tid + '">Проверить</button>'
        '<button class="btn btn-sm" data-show-answer="' + tid + '">Показать ответ</button>'
        '<span class="check-feedback" data-feedback="' + tid + '"></span>'
        '</div></div>' + vid + '</div>'
        '<div style="display:none;padding:0 18px 14px;" data-answer-box="' + tid + '">'
        '<div class="answer-reveal-box">Ответ:\n' + parser.ekr(t['key'] or '—') + '</div></div>'
        '<div style="display:none;padding:14px 18px;border-top:1px solid var(--border);background:var(--surface);" data-comments-box="' + tid + '">'
        '<div style="font-weight:600;font-size:14px;margin-bottom:8px;">Комментарии к задаче № ' + tid + '</div>'
        '<div style="display:flex;gap:8px;margin-bottom:10px;flex-wrap:wrap;">'
        '<input type="text" class="kege-input" style="flex:1;min-width:200px;" placeholder="Напишите комментарий или идею решения..." data-comment-input="' + tid + '"/>'
        '<button class="btn btn-primary btn-sm" data-submit-comment="' + tid + '">Отправить</button>'
        '</div><div data-comments-list="' + tid + '">' + html_kommentov(kom) + '</div></div></article>'
    )

def risovat_zadachi():
    spisok = []
    for t in sost_zad['tasks']:
        if sost_zad['only_unsolved'] and storage.resh_li(t['taskId']):
            continue
        spisok.append(t)

    vsego = max(len(spisok), int(sost_zad.get('total', 0)))
    vsego_str = max(1, (vsego + sost_zad['per_page'] - 1) // sost_zad['per_page'])

    opts = []
    for num, nazv in config.nomera:
        sel = 'selected' if num == sost_zad['number'] else ''
        opts.append('<option value="' + str(num) + '" ' + sel + '>' + str(num) + '. ' + parser.ekr(nazv) + '</option>')

    chips = []
    for num, nazv in config.nomera:
        act = 'active' if num == sost_zad['number'] else ''
        chips.append('<button class="num-chip ' + act + '" data-chip-num="' + str(num) + '" title="' + str(num) + '. ' + parser.ekr(nazv) + '">' + str(num) + '</button>')

    top = (
        '<div class="kege-card"><div class="task-filters-grid">'
        '<div class="filter-field"><label for="taskNumSelect">Номер задания (1–27)</label>'
        '<select id="taskNumSelect" class="kege-select">' + ''.join(opts) + '</select></div>'
        '<div class="filter-field"><label for="taskIdSearch">Поиск по номеру задачи</label>'
        '<div style="display:flex;gap:6px;"><input id="taskIdSearch" type="text" class="kege-input" placeholder="Например, 2385" value="' + parser.ekr(sost_zad['search_id']) + '"/>'
        '<button class="btn btn-primary" id="taskIdSearchBtn">Найти</button></div></div>'
        '<div class="filter-field"><label for="taskDiffSelect">Сложность</label>'
        '<select id="taskDiffSelect" class="kege-select">'
        '<option value="all" ' + ('selected' if sost_zad['diff'] == 'all' else '') + '>Любая</option>'
        '<option value="0" ' + ('selected' if sost_zad['diff'] == '0' else '') + '>Базовый</option>'
        '<option value="1" ' + ('selected' if sost_zad['diff'] == '1' else '') + '>Средний</option>'
        '<option value="2" ' + ('selected' if sost_zad['diff'] == '2' else '') + '>Сложный</option>'
        '</select></div>'
        '<div class="filter-field"><label for="taskTextFilter">Поиск по тексту или автору</label>'
        '<div style="display:flex;gap:6px;"><input id="taskTextFilter" type="text" class="kege-input" placeholder="Шастин, ЕГКР..." value="' + parser.ekr(sost_zad['search_txt']) + '"/>'
        '<button class="btn" id="taskFilterApplyBtn">Найти</button></div></div>'
        '</div>'
        '<div style="display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:10px;margin-top:12px;">'
        '<div style="display:flex;gap:14px;flex-wrap:wrap;font-size:13.5px;">'
        '<label style="display:inline-flex;align-items:center;gap:6px;cursor:pointer;"><input type="checkbox" id="chkOnlyFiles" ' + ('checked' if sost_zad['only_files'] else '') + '/> Только с файлами</label>'
        '<label style="display:inline-flex;align-items:center;gap:6px;cursor:pointer;"><input type="checkbox" id="chkOnlyUnsolved" ' + ('checked' if sost_zad['only_unsolved'] else '') + '/> Только нерешённые</label>'
        '</div><button class="btn btn-sm" id="btnRefreshParse">↻ Обновить</button></div>'
        '<div class="number-chips">' + ''.join(chips) + '</div>'
        + ('<div style="margin-top:12px;font-size:13px;color:var(--text-muted);">' + parser.ekr(sost_zad['info']) + '</div>' if sost_zad['info'] else '') +
        '</div>'
    )

    if sost_zad['loading']:
        return top + '<div class="kege-card" style="text-align:center;padding:42px;"><div class="spinner"></div><div style="margin-top:10px;color:var(--text-muted);">Загрузка заданий № ' + str(sost_zad['number']) + '...</div></div>'

    if not spisok:
        return top + '<div class="kege-card" style="text-align:center;padding:34px;color:var(--text-muted);">Заданий по выбранным фильтрам не найдено.</div>'

    cards = ''.join([kartochka_zadachi(x) for x in spisok])
    pag = ''
    if vsego_str > 1:
        pag = (
            '<div style="display:flex;justify-content:center;align-items:center;gap:10px;margin-top:18px;">'
            '<button class="btn btn-sm" id="prevPageBtn" ' + ('disabled' if sost_zad['page'] <= 1 else '') + '>← Назад</button>'
            '<span style="font-size:13.5px;">Страница <b>' + str(sost_zad['page']) + '</b> из <b>' + str(vsego_str) + '</b></span>'
            '<button class="btn btn-sm" id="nextPageBtn" ' + ('disabled' if sost_zad['page'] >= vsego_str else '') + '>Вперёд →</button></div>'
        )
    return top + '<div>' + cards + '</div>' + pag

def risovat_varianty():
    sv = storage.dai_solved().get('solvedVariants', {})
    top = (
        '<div class="kege-card">'
        '<div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;margin-bottom:8px;">'
        '<h1 class="kege-title" style="margin:0;">Варианты КЕГЭ</h1>'
        '<button class="btn btn-sm" id="btnRefreshArchive">↻ Обновить</button></div>'
        '<div class="kim-launch-box"><input type="text" id="varKimInput" class="kege-input" placeholder="Введите номер КИМ (например, 25203213)"/>'
        '<button class="btn btn-primary" id="varKimBtn">Открыть вариант</button></div>'
        + ('<div style="margin-top:10px;font-size:13px;color:var(--text-muted);">' + parser.ekr(sost_arh['info']) + '</div>' if sost_arh['info'] else '') +
        '</div>'
    )

    if sost_arh['loading']:
        return top + '<div class="kege-card" style="text-align:center;padding:38px;"><div class="spinner"></div><div style="margin-top:10px;color:var(--text-muted);">Загрузка вариантов...</div></div>'

    bloki = []
    for yr in sost_arh['years']:
        gs = []
        for g in yr.get('groups', []):
            pills = []
            for v in g.get('items', []):
                kim = str(v.get('kim', ''))
                r = sv.get(kim)
                cls = 'var-pill-btn is-done' if r else 'var-pill-btn'
                m = (' · ' + str(r['test']) + 'б') if r else ''
                pills.append(
                    '<button class="' + cls + '" data-open-kim="' + parser.ekr(kim) + '" title="КИМ № ' + parser.ekr(kim) + '">'
                    + parser.ekr(v.get('title', 'Вариант')) + m + '</button>'
                )
            gs.append('<div class="archive-group-title">' + parser.ekr(g.get('title', '')) + '</div><div class="var-pill-row">' + ''.join(pills) + '</div>')
        bloki.append('<div class="kege-card"><h2 class="archive-year-center" style="margin-top:4px;">' + parser.ekr(yr.get('year', '')) + '</h2>' + ''.join(gs) + '</div>')

    return top + ''.join(bloki)

def poschitat_itog():
    perv = 0
    max_p = 0
    stroki = []
    for i in range(len(sost_st['tasks'])):
        t = sost_st['tasks'][i]
        u = sost_st['answers'].get(i, '')
        ev = parser.proverit_otvet(t, u)
        max_p += ev['maxScore']
        perv += ev['score']
        if ev['ok']:
            storage.perekl_resh(t['taskId'], True)
        stroki.append({'t': t, 'u': u, 'ev': ev})
    idx = min(perv, len(config.shkala) - 1)
    test_b = config.shkala[idx]
    storage.otmet_var(sost_st['kim'], perv, test_b)
    return {'perv': perv, 'max_p': max_p, 'test_b': test_b, 'stroki': stroki}

def risovat_stanciyu():
    if sost_st['loading']:
        return '<div class="kege-card" style="text-align:center;padding:48px;"><div class="spinner"></div><div style="margin-top:12px;color:var(--text-muted);">Загрузка варианта № ' + parser.ekr(sost_st['kim']) + '...</div></div>'

    if not sost_st['tasks']:
        return (
            '<div class="kege-card" style="text-align:center;padding:40px;"><h2 class="kege-title">Станция КЕГЭ</h2>'
            '<p class="kege-subtitle">Введите номер КИМ, чтобы начать тренировочный экзамен.</p>'
            '<div class="kim-launch-box" style="max-width:420px;margin:0 auto;">'
            '<input id="stEmptyKim" class="kege-input" placeholder="Например: 25203213" value="25203213"/>'
            '<button class="btn btn-primary" id="stEmptyLaunch">Начать</button></div></div>'
        )

    if sost_st['finished']:
        it = poschitat_itog()
        trs = []
        for r in it['stroki']:
            cls = 'row-ok' if r['ev']['ok'] else 'row-err'
            t = r['t']
            trs.append(
                '<tr class="' + cls + '"><td><b>' + str(t['number']) + '</b></td>'
                '<td>№ ' + str(t['taskId']) + '</td>'
                '<td style="font-family:\'JetBrains Mono\',monospace;white-space:pre-wrap;">' + parser.ekr(r['u'] or '—') + '</td>'
                '<td style="font-family:\'JetBrains Mono\',monospace;white-space:pre-wrap;">' + parser.ekr(t['key'] or '—') + '</td>'
                '<td><b>' + str(r['ev']['score']) + ' / ' + str(r['ev']['maxScore']) + '</b></td></tr>'
            )
        return (
            '<div class="kege-card"><div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px;margin-bottom:16px;">'
            '<div><h1 class="kege-title" style="margin:0;">Результаты: ' + parser.ekr(sost_st['title']) + '</h1>'
            '<div style="font-size:13.5px;color:var(--text-muted);margin-top:4px;">КИМ № ' + parser.ekr(sost_st['kim']) + '</div></div>'
            '<div style="display:flex;gap:12px;align-items:center;"><div style="text-align:right;">'
            '<div style="font-size:26px;font-weight:800;color:var(--primary);">' + str(it['test_b']) + ' / 100</div>'
            '<div style="font-size:12.5px;color:var(--text-muted);">Первичный балл: ' + str(it['perv']) + ' из ' + str(it['max_p']) + '</div></div>'
            '<button class="btn btn-primary" id="stBackToExam">Вернуться к задачам</button></div></div>'
            '<div style="overflow-x:auto;"><table class="results-table"><thead><tr><th>№</th><th>Задача</th><th>Ваш ответ</th><th>Верный ответ</th><th>Балл</th></tr></thead><tbody>'
            + ''.join(trs) + '</tbody></table></div></div>'
        )

    t = sost_st['tasks'][sost_st['idx']]
    sohr = sost_st['answers'].get(sost_st['idx'], '')
    btns = []
    for i in range(len(sost_st['tasks'])):
        a = 'active' if i == sost_st['idx'] else ''
        b = 'answered' if str(sost_st['answers'].get(i, '')).strip() else ''
        btns.append('<button class="station-num-btn ' + a + ' ' + b + '" data-st-idx="' + str(i) + '">' + str(sost_st['tasks'][i]['number']) + '</button>')

    f_html = ''
    if t['files']:
        fs = ['<a class="file-chip" href="' + parser.ekr(f['url']) + '" target="_blank" rel="noopener" download="' + parser.ekr(f['name']) + '">📎 ' + parser.ekr(f['name']) + '</a>' for f in t['files']]
        f_html = '<div class="task-files-bar"><span class="task-files-label">Файлы к заданию:</span>' + ''.join(fs) + '</div>'

    return (
        '<div class="station-shell"><aside class="station-sidebar">' + ''.join(btns) + '</aside>'
        '<div class="station-main"><div class="station-topbar"><div>'
        '<strong style="font-size:15.5px;">' + parser.ekr(sost_st['title']) + '</strong>'
        '<span style="margin-left:8px;font-size:13px;color:var(--text-muted);">Задание ' + str(t['number']) + ' (№ ' + str(t['taskId']) + ')</span>'
        '</div><div style="display:flex;align-items:center;gap:10px;">'
        '<div class="station-timer" id="stTimerDisplay">' + format_vremya(sost_st['sec']) + '</div>'
        '<button class="btn btn-danger btn-sm" id="stFinishBtn">Завершить экзамен</button></div></div>'
        '<div class="station-content"><div class="kege-task-content">' + t['html'] + '</div>' + f_html + '</div>'
        '<div class="station-answer-panel"><div style="display:flex;align-items:flex-end;gap:12px;flex-wrap:wrap;flex:1;">'
        '<div><div style="font-weight:600;font-size:13.5px;margin-bottom:5px;">Ваш ответ:</div>'
        + parser.html_setki(t, 'station_active', sohr) +
        '</div><button class="btn btn-primary" id="stSaveAnsBtn">Сохранить ответ</button></div>'
        '<div style="display:flex;gap:8px;">'
        '<button class="btn btn-sm" id="stPrevBtn" ' + ('disabled' if sost_st['idx'] <= 0 else '') + '>← Пред.</button>'
        '<button class="btn btn-sm" id="stNextBtn" ' + ('disabled' if sost_st['idx'] >= len(sost_st['tasks']) - 1 else '') + '>След. →</button>'
        '</div></div></div></div>'
    )
