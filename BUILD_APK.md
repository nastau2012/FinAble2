# Как собрать APK FinAble для Android

Сборка делается через **Buildozer** в **Linux** (на Windows — через **WSL2**).
PyCharm на Windows используй для кода; APK собирай в Ubuntu (WSL).

---

## 0. Что должно быть в проекте

- `main.py` в корне
- папка `assets/fonts/` со шрифтами Nunito
- `buildozer.spec` (уже лежит в архиве)
- приложение без ошибок запускается на ПК

---

## 1. Установка WSL2 (Windows, один раз)

1. Открой **PowerShell от имени администратора**:

```powershell
wsl --install
```

2. Перезагрузи ПК.
3. Запусти **Ubuntu** из меню Пуск, задай логин и пароль Linux.

Проверка:

```bash
wsl -l -v
```

Должна быть Ubuntu со STATE = Running, VERSION = 2.

---

## 2. Пакеты внутри Ubuntu

Открой Ubuntu и выполни:

```bash
sudo apt update
sudo apt upgrade -y

sudo apt install -y \
  git zip unzip openjdk-17-jdk python3-pip python3-venv \
  autoconf libtool pkg-config zlib1g-dev \
  libncurses5-dev libncursesw5-dev libtinfo5 \
  cmake libffi-dev libssl-dev \
  build-essential ccache

pip3 install --user --upgrade pip
pip3 install --user buildozer cython virtualenv
```

Добавь `~/.local/bin` в PATH (если ещё нет):

```bash
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
source ~/.bashrc
```

Проверка:

```bash
buildozer --version
java -version
```

---

## 3. Скопируй проект в Linux

Лучше **без пробелов и кириллицы** в пути.

Пример: проект на диске D в папке `D:\3 курс\FinAble`

```bash
mkdir -p ~/projects
cp -r "/mnt/d/3 курс/FinAble" ~/projects/FinAble
cd ~/projects/FinAble
ls
```

Должны быть видны: `main.py`, `buildozer.spec`, `ui/`, `assets/`, `finable/`.

Если копируешь ZIP:

```bash
cd ~/projects
unzip FinAble_updated.zip
cd FinAble
```

---

## 4. Первая сборка (debug APK)

```bash
cd ~/projects/FinAble
buildozer android debug
```

**Первый запуск очень долгий** (часто 40–120 минут):
качает Android SDK, NDK, компилирует зависимости.

Не закрывай окно. Нужно **свободно ~12+ ГБ** на диске.

Если спросит лицензии SDK — согласись (`y` / accept).

---

## 5. Где лежит APK

После успешной сборки:

```text
~/projects/FinAble/bin/finable-1.0.0-arm64-v8a-debug.apk
```

Скопировать на Windows, например на Desktop:

```bash
cp bin/*.apk /mnt/c/Users/Ксения/Desktop/
```

(подставь своё имя пользователя Windows)

Или из Проводника: `\\wsl$\Ubuntu\home\<linux-user>\projects\FinAble\bin\`

---

## 6. Установка на телефон

1. Перекинь APK на телефон (USB, Telegram, Google Drive).
2. На Android: **Настройки → Безопасность → неизвестные источники** (разрешить для файлового менеджера / Chrome).
3. Открой APK → Установить.

Телефон должен быть **arm64** (почти все современные).  
Минимум Android **8.0** (API 26).

---

## 7. Если менял код — пересборка

В Ubuntu:

```bash
cd ~/projects/FinAble
# если правил код на Windows — скопируй файлы заново или правь прямо здесь
buildozer android debug
```

Быстрее, чем в первый раз (SDK уже скачан).

Полностью с нуля (если всё сломалось):

```bash
buildozer android clean
rm -rf .buildozer
buildozer android debug
```

---

## 8. Частые ошибки

### `command not found: buildozer`
```bash
pip3 install --user buildozer
export PATH="$HOME/.local/bin:$PATH"
```

### Не хватает места / падает download
Освободи диск, повтори. Можно удалить `~/.buildozer` и кэш.

### Ошибка с NDK / SDK
```bash
buildozer android clean
buildozer android debug
```

### Шрифты не отображаются в APK
Проверь, что в `assets/fonts/` есть `Nunito-*.ttf` и в `buildozer.spec`:
```ini
source.include_exts = py,png,jpg,jpeg,ttf,txt,md,json,csv
```

### Приложение сразу закрывается на телефоне
Смотри лог:
```bash
# телефон по USB, включена отладка
adb logcat | grep -i python
```
На Windows `adb` ставится с platform-tools. В WSL тоже можно поставить `adb`.

### Долго «висит» на downloading
Первый раз нормально. Интернет должен быть стабильный.

---

## 9. Связка с PyCharm

1. Пишешь и тестируешь код в **PyCharm (Windows)**.
2. Копируешь обновлённые файлы в `~/projects/FinAble` (или работаешь с папкой через `\\wsl$\...`).
3. В терминале Ubuntu (можно External Tool / Terminal profile WSL в PyCharm):

```bash
cd ~/projects/FinAble && buildozer android debug
```

4. Берёшь APK из `bin/`.

---

## 10. Release (по желанию, для «чистой» подписи)

Для учёбы обычно хватает **debug.apk**.

Для release нужен keystore:

```bash
keytool -genkey -v -keystore finable.keystore -alias finable -keyalg RSA -keysize 2048 -validity 10000
```

Пропиши путь в `buildozer.spec` (секция android) и:

```bash
buildozer android release
```

---

## Краткий чеклист

1. WSL2 + Ubuntu установлены  
2. `buildozer`, Java 17 установлены  
3. Проект в `~/projects/FinAble` без кириллицы в пути  
4. `buildozer android debug`  
5. APK из `bin/` → на телефон  

Удачи со сборкой. Если упадёт на конкретной ошибке — пришли последние 30–40 строк лога.
