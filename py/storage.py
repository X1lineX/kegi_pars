import json
import time
import config

try:
    from pyscript import window
except Exception:
    window = None

k_resh = 'kege_solved_store_v1'
k_nast = 'kege_settings_v1'
k_svoi = 'kege_custom_tasks_v1'
k_dz = 'kege_homework_v1'
k_kom = 'kege_comments_v1'

def vzyat_ls(k, d):
    if window is None:
        return d
    try:
        s = window.localStorage.getItem(k)
        if s:
            return json.loads(str(s))
    except Exception:
        pass
    return d

def zapis_ls(k, v):
    if window is None:
        return
    try:
        window.localStorage.setItem(k, json.dumps(v))
    except Exception:
        pass

baza = {
    'solved': vzyat_ls(k_resh, {'solvedTasks': {}, 'solvedVariants': {}, 'bookmarks': {}}),
    'settings': vzyat_ls(k_nast, {
        'theme': 'light',
        'gasUrl': config.gas_url_def,
        'userName': 'Arseniy',
        'invertDarkImages': True
    }),
    'custom': vzyat_ls(k_svoi, []),
    'homework': vzyat_ls(k_dz, []),
    'comments': vzyat_ls(k_kom, {}),
    'kesh': {}
}

if config.gas_url_def:
    baza['settings']['gasUrl'] = config.gas_url_def
    zapis_ls(k_nast, baza['settings'])

def dai_nastr():
    return baza['settings']

def sohr_nastr(a):
    for k in a:
        baza['settings'][k] = a[k]
    zapis_ls(k_nast, baza['settings'])

def resh_li(tid):
    return str(tid) in baza['solved']['solvedTasks']

def perekl_resh(tid, val=None):
    k = str(tid)
    a = val if isinstance(val, bool) else (k not in baza['solved']['solvedTasks'])
    if a:
        baza['solved']['solvedTasks'][k] = {'ts': int(time.time() * 1000)}
    else:
        if k in baza['solved']['solvedTasks']:
            del baza['solved']['solvedTasks'][k]
    zapis_ls(k_resh, baza['solved'])
    return a

def otmet_var(kim, p, t):
    baza['solved']['solvedVariants'][str(kim)] = {
        'ts': int(time.time() * 1000),
        'primary': p,
        'test': t
    }
    zapis_ls(k_resh, baza['solved'])

def dai_solved():
    return baza['solved']

def sliyanie_solved(d):
    if not isinstance(d, dict):
        return
    for x in ('solvedTasks', 'solvedVariants', 'bookmarks'):
        a = d.get(x, {})
        if isinstance(a, dict):
            for k in a:
                if k not in baza['solved'][x]:
                    baza['solved'][x][k] = a[k]
    zapis_ls(k_resh, baza['solved'])

def dai_svoi():
    return baza['custom']

def sohr_svoyu(zadacha):
    if not zadacha.get('id'):
        zadacha['id'] = 'custom_' + str(int(time.time() * 1000))
    spisok = baza['custom']
    n = -1
    for i in range(len(spisok)):
        if str(spisok[i].get('id')) == str(zadacha['id']):
            n = i
            break
    if n >= 0:
        spisok[n] = zadacha
    else:
        spisok.insert(0, zadacha)
    zapis_ls(k_svoi, spisok)
    return zadacha

def udal_svoyu(tid):
    spisok = []
    for a in baza['custom']:
        if str(a.get('id')) != str(tid):
            spisok.append(a)
    baza['custom'] = spisok
    zapis_ls(k_svoi, spisok)

def zadat_svoi(spisok):
    baza['custom'] = spisok if isinstance(spisok, list) else []
    zapis_ls(k_svoi, baza['custom'])

def dai_dz():
    return baza['homework']

def sohr_dz(domashka):
    if not domashka.get('id'):
        domashka['id'] = 'hw_' + str(int(time.time() * 1000))
    spisok = baza['homework']
    n = -1
    for i in range(len(spisok)):
        if str(spisok[i].get('id')) == str(domashka['id']):
            n = i
            break
    if n >= 0:
        spisok[n] = domashka
    else:
        spisok.insert(0, domashka)
    zapis_ls(k_dz, spisok)
    return domashka

def udal_dz(did):
    spisok = []
    for a in baza['homework']:
        if str(a.get('id')) != str(did):
            spisok.append(a)
    baza['homework'] = spisok
    zapis_ls(k_dz, spisok)

def zadat_dz(spisok):
    baza['homework'] = spisok if isinstance(spisok, list) else []
    zapis_ls(k_dz, baza['homework'])

def dai_kom(tid):
    return baza['comments'].get(str(tid), [])

def dobav_kom(tid, kom):
    k = str(tid)
    if k not in baza['comments']:
        baza['comments'][k] = []
    baza['comments'][k].insert(0, kom)
    zapis_ls(k_kom, baza['comments'])
    return baza['comments'][k]

def zadat_kom(tid, spisok):
    baza['comments'][str(tid)] = spisok if isinstance(spisok, list) else []
    zapis_ls(k_kom, baza['comments'])

def dai_kesh(k):
    return baza['kesh'].get(k)

def pishi_kesh(k, v):
    baza['kesh'][k] = v
