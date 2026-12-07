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
    'tasks': [],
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
    'loading': False,
    'info': ''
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
        '<h1 class="kege-title">Демонстрационная версия станции КЕГЭ</h1>'
        '<p style="margin:0 0 12px;">Предлагаемая система позволяет проводить тренировку экзамена по Информатике и ИКТ в компьютерной форме (КЕГЭ) с прямым парсингом базы заданий и вариантов <a href="https://kompege.ru/" target="_blank" rel="noopener">kompege.ru</a>.</p>'
        '<p class="kege-subtitle" style="margin-bottom:14px;">Вся логика сайта написана на Python (PyScript). Все изображения, таблицы, LaTeX-формулы и файлы заданий отображаются автоматически, а база данных синхронизируется с вашим Google Диском.</p>'
        '<div style="display:flex;flex-wrap:wrap;gap:10px;margin-bottom:16px;">'
        '<button class="btn btn-primary" data-go-route="tasks">Открыть базу заданий (1–27)</button>'
        '<button class="btn" data-go-route="variants">Архив вариантов</button>'
        '<button class="btn" data-open-kim="25203213">Запустить станцию КЕГЭ</button>'
        '</div>'
        '<div style="border-top:1px solid var(--border);padding-top:14px;">'
        '<div style="font-size:13.5px;font-weight:600;margin-bottom:6px;">Открыть вариант по номеру КИМ с kompege.ru:</div>'
        '<div class="kim-launch-box">'
        '<input type="text" id="homeKimInput" class="kege-input" placeholder="Например: 25203213" value="25203213"/>'
        '<button class="btn btn-primary" id="homeKimLaunchBtn">Открыть КИМ</button>'
        '</div></div></div>'
        '<div class="kege-card" style="margin-bottom:0;">'
        '<h2 class="kege-title" style="font-size:18px;">Последние варианты</h2>'
        '<ul class="news-list">' + ''.join(nov_html) + '</ul>'
        '<div style="margin-top:14px;padding-top:12px;border-top:1px solid var(--border);display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:8px;">'
        '<div style="display:flex;gap:6px;align-items:center;">'
        '<span class="diff-badge diff-0">Базовый</span><span class="diff-badge diff-1">Средний</span><span class="diff-badge diff-2">Сложный</span>'
        '</div>'
        '<div style="font-size:13px;color:var(--text-muted);">Решено задач: <b>' + str(n1) + '</b> · Вариантов: <b>' + str(n2) + '</b></div>'
        '</div></div></div>'
        '<div class="kege-card">'
        '<div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:10px;margin-bottom:10px;">'
        '<h2 class="kege-title" style="font-size:18px;margin:0;">Быстрый переход к заданиям (1–27)</h2>'
        '<span style="font-size:13px;color:var(--text-muted);">Нажмите на номер, чтобы загрузить задачи с kompege.ru</span>'
        '</div><div class="number-chips">' + ''.join(chips) + '</div></div>'
    )

def filtr_zadach():
    res = []
    for t in sost_zad['tasks']:
        if sost_zad['diff'] != 'all' and str(t['difficulty']) != str(sost_zad['diff']):
            continue
        if sost_zad['only_files'] and not t['files']:
            continue
        if sost_zad['only_unsolved'] and storage.resh_li(t['taskId']):
            continue
        if sost_zad['search_txt']:
            q = sost_zad['search_txt'].lower()
            s = (str(t['taskId']) + ' ' + t['comment'] + ' ' + t['text']).lower()
            if q not in s:
                continue
        res.append(t)
    return res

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
        '<a class="task-id-link" href="https://kompege.ru/task?id=' + tid + '" target="_blank" rel="noopener">№ ' + tid + '</a>'
        + ist + '<span class="diff-badge diff-' + str(t['difficulty']) + '">' + sl + '</span>' + r_bad +
        '</div><div style="display:flex;gap:6px;flex-wrap:wrap;">'
        '<button class="btn btn-sm" data-toggle-solved="' + tid + '">' + ('Снять «решено»' if resh else 'Отметить решённым') + '</button>'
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
        '<input type="text" class="kege-input" style="flex:1;min-width:200px;" placeholder="Напишите разбор или заметку..." data-comment-input="' + tid + '"/>'
        '<button class="btn btn-primary btn-sm" data-submit-comment="' + tid + '">Отправить</button>'
        '</div><div data-comments-list="' + tid + '">' + html_kommentov(kom) + '</div></div></article>'
    )

def risovat_zadachi():
    spisok = filtr_zadach()
    vsego_str = max(1, (len(spisok) + sost_zad['per_page'] - 1) // sost_zad['per_page'])
    if sost_zad['page'] > vsego_str:
        sost_zad['page'] = vsego_str
    st = (sost_zad['page'] - 1) * sost_zad['per_page']
    kusok = spisok[st:st + sost_zad['per_page']]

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
        '<div class="filter-field"><label for="taskNumSelect">Поиск по номеру (1–27)</label>'
        '<select id="taskNumSelect" class="kege-select">' + ''.join(opts) + '</select></div>'
        '<div class="filter-field"><label for="taskIdSearch">Поиск по ID задачи</label>'
        '<div style="display:flex;gap:6px;"><input id="taskIdSearch" type="text" class="kege-input" placeholder="Напр. 2385" value="' + parser.ekr(sost_zad['search_id']) + '"/>'
        '<button class="btn btn-primary" id="taskIdSearchBtn">Найти</button></div></div>'
        '<div class="filter-field"><label for="taskDiffSelect">Уровень сложности</label>'
        '<select id="taskDiffSelect" class="kege-select">'
        '<option value="all" ' + ('selected' if sost_zad['diff'] == 'all' else '') + '>Любой уровень</option>'
        '<option value="0" ' + ('selected' if sost_zad['diff'] == '0' else '') + '>Базовый</option>'
        '<option value="1" ' + ('selected' if sost_zad['diff'] == '1' else '') + '>Средний</option>'
        '<option value="2" ' + ('selected' if sost_zad['diff'] == '2' else '') + '>Сложный</option>'
        '</select></div>'
        '<div class="filter-field"><label for="taskTextFilter">Фильтр по источнику/тексту</label>'
        '<input id="taskTextFilter" type="text" class="kege-input" placeholder="Шастин, ЕГКР..." value="' + parser.ekr(sost_zad['search_txt']) + '"/></div>'
        '</div>'
        '<div style="display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:10px;margin-top:12px;">'
        '<div style="display:flex;gap:14px;flex-wrap:wrap;font-size:13.5px;">'
        '<label style="display:inline-flex;align-items:center;gap:6px;cursor:pointer;"><input type="checkbox" id="chkOnlyFiles" ' + ('checked' if sost_zad['only_files'] else '') + '/> Только с файлами</label>'
        '<label style="display:inline-flex;align-items:center;gap:6px;cursor:pointer;"><input type="checkbox" id="chkOnlyUnsolved" ' + ('checked' if sost_zad['only_unsolved'] else '') + '/> Только нерешённые</label>'
        '</div><button class="btn btn-sm" id="btnRefreshParse">↻ Обновить парсинг</button></div>'
        '<div class="number-chips">' + ''.join(chips) + '</div>'
        + ('<div style="margin-top:12px;font-size:13px;color:var(--text-muted);">' + parser.ekr(sost_zad['info']) + '</div>' if sost_zad['info'] else '') +
        '</div>'
    )

    if sost_zad['loading']:
        return top + '<div class="kege-card" style="text-align:center;padding:42px;"><div class="spinner"></div><div style="margin-top:10px;color:var(--text-muted);">Парсим задания № ' + str(sost_zad['number']) + ' с kompege.ru...</div></div>'

    if not kusok:
        return top + '<div class="kege-card" style="text-align:center;padding:34px;color:var(--text-muted);">Заданий по выбранным фильтрам не найдено.</div>'

    cards = ''.join([kartochka_zadachi(x) for x in kusok])
    pag = ''
    if vsego_str > 1:
        pag = (
            '<div style="display:flex;justify-content:center;align-items:center;gap:10px;margin-top:18px;">'
            '<button class="btn btn-sm" id="prevPageBtn" ' + ('disabled' if sost_zad['page'] <= 1 else '') + '>← Назад</button>'
            '<span style="font-size:13.5px;">Страница <b>' + str(sost_zad['page']) + '</b> из <b>' + str(vsego_str) + '</b> (всего ' + str(len(spisok)) + ')</span>'
            '<button class="btn btn-sm" id="nextPageBtn" ' + ('disabled' if sost_zad['page'] >= vsego_str else '') + '>Вперёд →</button></div>'
        )
    return top + '<div>' + cards + '</div>' + pag

def risovat_varianty():
    sv = storage.dai_solved().get('solvedVariants', {})
    bloki = []
    for yr in sample_data.arhiv:
        gs = []
        for g in yr['groups']:
            its = []
            for v in g['items']:
                r = sv.get(str(v['kim']))
                sl = config.slozhnost.get(v['level'], 'Базовый')
                rb = '<div class="solved-badge" style="margin-top:6px;">✓ решено (' + str(r['test']) + ' / 100)</div>' if r else ''
                its.append(
                    '<div class="variant-item-card"><div>'
                    '<div style="display:flex;justify-content:space-between;align-items:center;gap:6px;margin-bottom:6px;">'
                    '<span class="diff-badge diff-' + str(v['level']) + '">' + sl + '</span><span class="news-date">' + v['date'] + '</span></div>'
                    '<div style="font-weight:600;font-size:15px;margin-bottom:4px;">' + parser.ekr(v['title']) + '</div>'
                    '<div style="font-size:12.5px;color:var(--text-muted);font-family:\'JetBrains Mono\',monospace;">КИМ № ' + v['kim'] + '</div>' + rb +
                    '</div><div style="display:flex;gap:8px;">'
                    '<button class="btn btn-primary btn-sm" style="flex:1;" data-open-kim="' + v['kim'] + '">Открыть в станции</button>'
                    '<a class="btn btn-sm" href="https://kompege.ru/variant?kim=' + v['kim'] + '" target="_blank" rel="noopener">↗</a></div></div>'
                )
            gs.append('<div style="margin-bottom:14px;"><div style="font-weight:600;color:var(--text-muted);margin-bottom:10px;font-size:14px;">' + parser.ekr(g['title']) + '</div><div class="archive-grid">' + ''.join(its) + '</div></div>')
        bloki.append('<section class="archive-year-block"><h2 class="archive-year-title">' + parser.ekr(yr['year']) + '</h2>' + ''.join(gs) + '</section>')

    return (
        '<div class="kege-card"><h1 class="kege-title">Варианты КЕГЭ</h1>'
        '<p class="kege-subtitle">Открывайте официальные и авторские варианты по номеру КИМ с kompege.ru в точном эмуляторе станции КЕГЭ.</p>'
        '<div class="kim-launch-box"><input type="text" id="varKimInput" class="kege-input" placeholder="Введите номер КИМ (например, 25203213)"/>'
        '<button class="btn btn-primary" id="varKimBtn">Открыть КИМ</button></div></div>' + ''.join(bloki)
    )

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
        return '<div class="kege-card" style="text-align:center;padding:48px;"><div class="spinner"></div><div style="margin-top:12px;color:var(--text-muted);">Загрузка варианта КИМ № ' + parser.ekr(sost_st['kim']) + ' с kompege.ru...</div></div>'

    if not sost_st['tasks']:
        return (
            '<div class="kege-card" style="text-align:center;padding:40px;"><h2 class="kege-title">Станция КЕГЭ</h2>'
            '<p class="kege-subtitle">Введите номер КИМ для запуска экзаменационного варианта.</p>'
            '<div class="kim-launch-box" style="max-width:420px;margin:0 auto;">'
            '<input id="stEmptyKim" class="kege-input" placeholder="Например: 25203213" value="25203213"/>'
            '<button class="btn btn-primary" id="stEmptyLaunch">Открыть</button></div></div>'
        )

    if sost_st['finished']:
        it = poschitat_itog()
        trs = []
        for r in it['stroki']:
            cls = 'row-ok' if r['ev']['ok'] else 'row-err'
            t = r['t']
            trs.append(
                '<tr class="' + cls + '"><td><b>' + str(t['number']) + '</b></td>'
                '<td><a href="https://kompege.ru/task?id=' + str(t['taskId']) + '" target="_blank" rel="noopener">№ ' + str(t['taskId']) + '</a></td>'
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
            '<div style="overflow-x:auto;"><table class="results-table"><thead><tr><th>№</th><th>ID задачи</th><th>Ваш ответ</th><th>Верный ответ</th><th>Балл</th></tr></thead><tbody>'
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
        '<span style="margin-left:8px;font-size:13px;color:var(--text-muted);">Задание ' + str(t['number']) + ' (ID: ' + str(t['taskId']) + ')</span>'
        + ('<div style="font-size:12px;color:var(--text-muted);">' + parser.ekr(sost_st['info']) + '</div>' if sost_st['info'] else '') +
        '</div><div style="display:flex;align-items:center;gap:10px;">'
        '<div class="station-timer" id="stTimerDisplay">' + format_vremya(sost_st['sec']) + '</div>'
        '<button class="btn btn-danger btn-sm" id="stFinishBtn">Завершить экзамен</button></div></div>'
        '<div class="station-content"><div class="kege-task-content">' + t['html'] + '</div>' + f_html + '</div>'
        '<div class="station-answer-panel"><div style="display:flex;align-items:flex-end;gap:12px;flex-wrap:wrap;flex:1;">'
        '<div><div style="font-weight:600;font-size:13.5px;margin-bottom:5px;">Поле ввода ответа:</div>'
        + parser.html_setki(t, 'station_active', sohr) +
        '</div><button class="btn btn-primary" id="stSaveAnsBtn">Сохранить ответ</button></div>'
        '<div style="display:flex;gap:8px;">'
        '<button class="btn btn-sm" id="stPrevBtn" ' + ('disabled' if sost_st['idx'] <= 0 else '') + '>← Пред.</button>'
        '<button class="btn btn-sm" id="stNextBtn" ' + ('disabled' if sost_st['idx'] >= len(sost_st['tasks']) - 1 else '') + '>След. →</button>'
        '</div></div></div></div>'
    )

def risovat_svoi():
    spisok = storage.dai_svoi()
    opts = ['<option value="' + str(num) + '">' + str(num) + '. ' + parser.ekr(nazv) + '</option>' for num, nazv in config.nomera]
    cards = []
    for raw in spisok:
        t = parser.norm_zadacha(raw, raw.get('number', 1))
        sl = config.slozhnost.get(t['difficulty'], 'Базовый')
        fs = ''
        if t['files']:
            fs = '<div class="task-files-bar"><span class="task-files-label">Файлы:</span>' + ''.join(['<a class="file-chip" href="' + parser.ekr(f['url']) + '" target="_blank" rel="noopener">📎 ' + parser.ekr(f['name']) + '</a>' for f in t['files']]) + '</div>'
        cards.append(
            '<article class="task-card"><div class="task-card-header"><div class="task-meta-left">'
            '<span class="task-num-tag">' + str(t['number']) + '</span><span class="task-id-link">' + parser.ekr(raw.get('id', '')) + '</span>'
            '<span class="diff-badge diff-' + str(t['difficulty']) + '">' + sl + '</span></div>'
            '<button class="btn btn-danger btn-sm" data-del-custom="' + parser.ekr(raw.get('id', '')) + '">Удалить</button></div>'
            '<div class="task-card-body"><div class="kege-task-content">' + t['html'] + '</div>' + fs + '</div>'
            '<div class="task-card-footer"><span style="font-size:13.5px;">Ответ: <code>' + parser.ekr(t['key'] or '—') + '</code></span></div></article>'
        )
    pusto = '<div class="kege-card" style="text-align:center;color:var(--text-muted);">Собственных заданий пока нет.</div>'
    return (
        '<div class="kege-card"><h1 class="kege-title">Мои задания</h1>'
        '<p class="kege-subtitle">Создавайте собственные задания с картинками и файлами. Синхронизация идёт с папкой <code>KEGE_Core/custom_tasks</code> на Google Диске.</p>'
        '<div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:10px;margin-bottom:10px;">'
        '<div class="filter-field"><label for="ctNumber">Номер ЕГЭ (1–27)</label><select id="ctNumber" class="kege-select">' + ''.join(opts) + '</select></div>'
        '<div class="filter-field"><label for="ctDiff">Сложность</label><select id="ctDiff" class="kege-select"><option value="0">Базовый</option><option value="1">Средний</option><option value="2">Сложный</option></select></div>'
        '<div class="filter-field"><label for="ctKey">Правильный ответ</label><input id="ctKey" class="kege-input" placeholder="Например: 42"/></div></div>'
        '<div class="filter-field" style="margin-bottom:10px;"><label for="ctText">Условие задания (HTML / LaTeX)</label><textarea id="ctText" class="kege-textarea" placeholder="Введите текст задания..."></textarea></div>'
        '<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:12px;">'
        '<div class="filter-field"><label for="ctImgUrl">Ссылка на картинку</label><input id="ctImgUrl" class="kege-input" placeholder="https://..."/></div>'
        '<div class="filter-field"><label for="ctFileUrl">Ссылка на файл</label><input id="ctFileUrl" class="kege-input" placeholder="https://..."/></div></div>'
        '<button class="btn btn-primary" id="ctSaveBtn">Сохранить задание</button></div>'
        '<div>' + (''.join(cards) if cards else pusto) + '</div>'
    )

def risovat_dz():
    spisok = storage.dai_dz()
    cards = []
    for hw in spisok:
        ids = hw.get('taskIds', [])
        cards.append(
            '<div class="variant-item-card"><div>'
            '<div style="font-weight:700;font-size:15.5px;margin-bottom:6px;">' + parser.ekr(hw.get('title', '')) + '</div>'
            '<div style="font-size:13px;color:var(--text-muted);margin-bottom:8px;">Задач: <b>' + str(len(ids)) + '</b> · ID: <code>' + parser.ekr(', '.join(ids)) + '</code></div></div>'
            '<div style="display:flex;gap:8px;">'
            '<button class="btn btn-primary btn-sm" style="flex:1;" data-start-hw="' + parser.ekr(hw.get('id', '')) + '">Решать в станции</button>'
            '<button class="btn btn-danger btn-sm" data-del-hw="' + parser.ekr(hw.get('id', '')) + '">✕</button></div></div>'
        )
    pusto = '<div class="kege-card" style="grid-column:1/-1;text-align:center;color:var(--text-muted);">Домашних заданий пока нет.</div>'
    return (
        '<div class="kege-card"><h1 class="kege-title">Домашние задания</h1>'
        '<p class="kege-subtitle">Собирайте подборки из ID задач kompege.ru и запускайте в станции КЕГЭ. Синхронизация — папка <code>KEGE_Core/homework</code>.</p>'
        '<div style="display:grid;grid-template-columns:1.5fr 2fr auto;gap:10px;align-items:end;">'
        '<div class="filter-field"><label for="hwTitle">Название домашки</label><input id="hwTitle" class="kege-input" placeholder="Тренировка №14 и №17"/></div>'
        '<div class="filter-field"><label for="hwIds">ID задач (через запятую или пробел)</label><input id="hwIds" class="kege-input" placeholder="2385, 2388, 2501"/></div>'
        '<button class="btn btn-primary" id="hwCreateBtn">Создать ДЗ</button></div></div>'
        '<div class="archive-grid">' + (''.join(cards) if cards else pusto) + '</div>'
    )
