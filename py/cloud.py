import asyncio
import json
import storage
import log

try:
    from pyscript import fetch, window
except Exception:
    fetch = None
    window = None

def zakod(s):
    if window is not None:
        return str(window.encodeURIComponent(str(s)))
    return str(s)

def dai_url():
    return str(storage.dai_nastr().get('gasUrl', '')).strip()

def est_gas():
    return len(dai_url()) > 0

async def _fetch_get(u):
    r = await fetch(u)
    if not r.ok:
        raise Exception('HTTP ' + str(r.status))
    t = await r.text()
    return json.loads(str(t))

async def _fetch_post(u, body_str):
    r = await fetch(
        u,
        method='POST',
        headers={'Content-Type': 'text/plain;charset=utf-8'},
        body=body_str
    )
    if not r.ok:
        raise Exception('HTTP ' + str(r.status))
    t = await r.text()
    return json.loads(str(t))

async def zapros_get(d):
    u = dai_url()
    if not u:
        raise Exception('GAS URL пуст')
    a = []
    for k in d:
        a.append(zakod(k) + '=' + zakod(d[k]))
    full = u + '?' + '&'.join(a)
    log.info('GAS GET action=' + str(d.get('action', '')))
    try:
        res = await asyncio.wait_for(_fetch_get(full), 18)
        log.ok('GAS GET ok action=' + str(d.get('action', '')))
        return res
    except Exception as err:
        log.oshibka('GAS GET fail action=' + str(d.get('action', '')) + ': ' + type(err).__name__ + ' ' + str(err))
        raise err

async def zapros_post(d):
    u = dai_url()
    if not u:
        raise Exception('GAS URL пуст')
    log.info('GAS POST action=' + str(d.get('action', '')))
    try:
        res = await asyncio.wait_for(_fetch_post(u, json.dumps(d)), 18)
        log.ok('GAS POST ok action=' + str(d.get('action', '')))
        return res
    except Exception as err:
        log.oshibka('GAS POST fail action=' + str(d.get('action', '')) + ': ' + type(err).__name__ + ' ' + str(err))
        raise err

async def ping():
    return await zapros_get({'action': 'ping'})

async def poluchit_progres(imya=''):
    u = imya or storage.dai_nastr().get('userName', 'guest')
    return await zapros_get({'action': 'get_progress', 'user': u})

async def sohranit_progres(d, imya=''):
    u = imya or storage.dai_nastr().get('userName', 'guest')
    return await zapros_post({
        'action': 'save_progress',
        'user': u,
        'solvedTasks': d.get('solvedTasks', {}),
        'solvedVariants': d.get('solvedVariants', {}),
        'bookmarks': d.get('bookmarks', {})
    })

async def poluchit_kom(tid):
    return await zapros_get({'action': 'get_comments', 'taskId': str(tid)})

async def dobavit_kom(tid, avtor, tekst, kod=''):
    return await zapros_post({
        'action': 'add_comment',
        'taskId': str(tid),
        'author': avtor,
        'text': tekst,
        'code': kod
    })
