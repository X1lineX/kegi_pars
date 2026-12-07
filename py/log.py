import time

try:
    from pyscript import document
except Exception:
    document = None

zapisi = []

def _ts():
    t = time.localtime()
    return f'{t[3]:02d}:{t[4]:02d}:{t[5]:02d}'

def pishi(tip, msg):
    s = '[' + _ts() + '] [' + str(tip) + '] ' + str(msg)
    zapisi.append(s)
    if len(zapisi) > 300:
        del zapisi[0]
    obnovit_dom()

def info(msg):
    pishi('INFO', msg)

def ok(msg):
    pishi('OK', msg)

def oshibka(msg):
    pishi('ERR', msg)

def ochistit():
    zapisi.clear()
    obnovit_dom()

def ves_tekst():
    return '\n'.join(zapisi)

def obnovit_dom():
    if document is None:
        return
    el = document.getElementById('secretConsoleBody')
    if el:
        el.textContent = '\n'.join(zapisi) if zapisi else '(Лог пуст)'
        el.scrollTop = el.scrollHeight
