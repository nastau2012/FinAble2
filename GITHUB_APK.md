# Сборка APK FinAble через GitHub Actions (без WSL)

Тебе **не нужно** ставить Ubuntu/Buildozer на свой ПК.
GitHub сам поднимает Linux-сервер, собирает APK, ты только скачиваешь файл.

---

## Шаг 1. Аккаунт GitHub

1. Открой https://github.com
2. Зарегистрируйся или войди.
3. Подтверди email, если попросят.

---

## Шаг 2. Новый репозиторий

1. На главной нажми **New** (или + → New repository).
2. **Repository name:** например `FinAble`
3. Visibility: **Private** (чтобы код не был публичным) или Public — как удобно.
4. **НЕ** ставь галочки “Add README / .gitignore / license” (у тебя уже есть проект).
5. Нажми **Create repository**.

---

## Шаг 3. Залей проект на GitHub

### Способ А — через сайт (самый простой)

1. Распакуй `FinAble_updated.zip` на диск (например `D:\FinAble`).
2. На странице пустого репозитория GitHub выбери  
   **uploading an existing file**.
3. Перетащи **содержимое** папки FinAble (не сам zip):
   - `main.py`
   - `buildozer.spec`
   - `ui/`
   - `finable/`
   - `assets/`
   - `.github/`  ← важно, там workflow
   - и остальные файлы
4. Внизу: Commit message → `Initial FinAble upload` → **Commit changes**.

> Если папка `.github` не видна в проводнике Windows — включи  
> «Отображение скрытых файлов» (Параметры проводника → Вид → Скрытые элементы).

### Способ Б — через PyCharm

1. VCS → Enable Version Control → Git.
2. Git → Manage Remotes → Add → URL репозитория с GitHub.
3. Commit всех файлов + Push.

### Способ В — командная строка

```bash
cd D:\FinAble
git init
git add .
git commit -m "FinAble app"
git branch -M main
git remote add origin https://github.com/ТВОЙ_ЛОГИН/FinAble.git
git push -u origin main
```

(GitHub может попросить войти / Personal Access Token.)

---

## Шаг 4. Проверь, что workflow на месте

В репозитории должен быть путь:

```text
.github/workflows/build-apk.yml
```

Если его нет — создай вручную:

1. Add file → Create new file  
2. Имя: `.github/workflows/build-apk.yml`  
3. Вставь содержимое из файла в проекте (уже есть в архиве).

---

## Шаг 5. Запусти сборку

1. В репозитории открой вкладку **Actions**.
2. Слева выбери **Build FinAble APK**.
3. Справа кнопка **Run workflow** → ветка `main` → **Run workflow**.
4. Появится жёлтый/серый job — кликни по нему, смотри лог.

Первая сборка обычно **30–90 минут**. Не закрывай вкладку обязательно — можно уйти, сборка идёт на серверах GitHub.

---

## Шаг 6. Скачай APK

1. Когда job станет зелёным (**success**):
2. Открой этот run → внизу блок **Artifacts**.
3. Скачай **finable-apk** (zip).
4. Распакуй — внутри файл вида:

```text
finable-1.0.0-arm64-v8a-debug.apk
```

5. Перекинь на телефон и установи (разрешить неизвестные источники).

Артефакт хранится ~14 дней, потом можно перезапустить workflow.

---

## Шаг 7. Если сборка упала (красный крест)

1. Открой failed job → раскрой шаг **Build debug APK**.
2. Пролистай в **конец** лога — там обычно реальная ошибка.
3. Частые причины:
   - нет `buildozer.spec` в корне
   - нет `main.py` в корне
   - опечатка в `requirements`
   - таймаут / нехватка места (редко на ubuntu-latest)

Перезапуск: Actions → тот же workflow → **Re-run all jobs**.

---

## Что менять после правок кода

1. Обнови файлы в репозитории (upload / commit + push).
2. Снова **Actions → Run workflow**.
3. Скачай новый APK из Artifacts.

---

## Ограничения бесплатного GitHub

- Для студенческого Private-репо обычно хватает минут CI.
- Если лимит исчерпан — подожди или сделай репо Public на время сборки.
- Debug APK без своей подписи — для учёбы и установки «с файла» этого достаточно.

---

## Мини-чеклист

- [ ] Репозиторий создан  
- [ ] Залиты `main.py`, `buildozer.spec`, `ui/`, `assets/`, `.github/workflows/build-apk.yml`  
- [ ] Actions → Build FinAble APK → Run workflow  
- [ ] Дождаться зелёного статуса  
- [ ] Artifacts → finable-apk → установить на телефон  

Готово. WSL и локальный Buildozer не нужны.
