# КЕГЭ — Парсер kompege.ru на Python (PyScript) + GitHub Pages + Google Apps Script

Весь фронтенд сайта переписан на **Python** (работает прямо в браузере на GitHub Pages через быстрый движок PyScript MicroPython), а бэкенд базы данных и CORS-прокси работает на **Google Apps Script** (`backend/Code.gs`, привязан к вашим папкам `KEGE_Core` на Google Диске).

## Структура
- `index.html`, `pyscript.json`, `css/styles.css`
- `py/config.py` — настройки, ID папок Google Диска, справочник 1–27, шкала ЕГЭ
- `py/storage.py` — локальное хранение прогресса, кэша, ДЗ, комментариев
- `py/cloud.py` — асинхронный клиент Google Apps Script
- `py/sample_data.py` — оффлайн демо-задания и архив вариантов
- `py/parser.py` — 3-уровневый парсер `kompege.ru`, нормализация картинок/файлов, рендер LaTeX (KaTeX), табличный ввод ответов (до 2 столбцов) и частичный подсчёт баллов (№26, №27)
- `py/views.py` — экраны: Главная, База заданий, Варианты, Станция КЕГЭ, Мои задания, Домашки
- `py/app.py` — точка входа, навигация, таймер, события, лайтбокс, Ctrl+V по ячейкам
- `backend/Code.gs` — Google Apps Script для Google Диска и прокси `kompege.ru`

## Запуск
1. Разверните `backend/Code.gs` в [script.google.com](https://script.google.com) как веб-приложение (доступ: «Все»).
2. Залейте все файлы из архива в репозиторий GitHub и включите **Settings → Pages → main / root**.
3. Вставьте URL веб-приложения Google Apps Script в настройки сайта (или в `py/config.py` → `gas_url_def`).
