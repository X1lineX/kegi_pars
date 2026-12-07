import asyncio
import json
import storage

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

async def zapros_get(d):
    u = dai_url()
    if not u:
        raise Exception('net GAS url')
    a = []
    for k in d:
        a.append(zakod(k) + '=' + zakod(d[k]))
    r = await asyncio.wait_for(fetch(u + '?' + '&'.join(a)), 15)
    if not r.ok:
        raise Exception('HTTP ' + str(r.status))
    return json.loads(str(await asyncio.wait_for(r.text(), 15)))

async def zapros_post(d):
    u = dai_url()
    if not u:
        raise Exception('net GAS url')
    r = await asyncio.wait_for(
        fetch(
            u,
            method='POST',
            headers={'Content-Type': 'text/plain;charset=utf-8'},
            body=json.dumps(d)
        ),
        15
    )
    if not r.ok:
        raise Exception('HTTP ' + str(r.status))
    return json.loads(str(await asyncio.wait_for(r.text(), 15)))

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

async def spisok_svoih():
    return await zapros_get({'action': 'list_custom_tasks'})

async def sohranit_svoyu(zadacha):
    return await zapros_post({'action': 'save_custom_task', 'task': zadacha})

async def udalit_svoyu(tid):
    return await zapros_post({'action': 'delete_custom_task', 'id': tid})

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

async def spisok_dz():
    return await zapros_get({'action': 'list_homework'})

async def sohranit_dz(domashka):
    return await zapros_post({'action': 'save_homework', 'homework': domashka})

async def udalit_dz(did):
    return await zapros_post({'action': 'delete_homework', 'id': did})
