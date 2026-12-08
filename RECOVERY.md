# Recovery — Select-to-copy

Источник истины — Git-репозиторий и тег релиза, а не папка на рабочем диске.

## Источник

- Recovery-репозиторий: `https://github.com/Frommer-droid/Select-to-copy-recovery.git`
- Тег релиза: `v<X.Y.Z>`
- Точка восстановления: commit `<COMMIT_SHA>`

## Восстановление

```powershell
git clone https://github.com/Frommer-droid/Select-to-copy-recovery.git <папка восстановления>
cd <папка восстановления>
git checkout v<X.Y.Z>
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m PyInstaller .\Build_Tools\Select-to-Copy.spec --noconfirm --distpath .\Build_Tools\dist --workpath .\Build_Tools\build; .\.venv\Scripts\python.exe .\Build_Tools\post_build.py
```

Ожидаемый результат:

```text
<папка восстановления>\Select-to-Copy\Select-to-Copy.exe
<папка восстановления>\Select-to-Copy\VERSION
```

Проверка:

```powershell
Get-Content .\Select-to-Copy\VERSION
Test-Path .\Select-to-Copy\Select-to-Copy.exe
```

`post_build.py` сохраняет пользовательские данные и заменяет программную часть.
В чистом клоне пользовательских данных нет, поэтому сборка создаёт чистую папку.

## Installer

Installer не входит в recovery build. Он собирается отдельным проектным скриптом
из чистой staging-копии после проверки сборки.

## Личные данные

В Git не хранятся `settings.json`, логи, кэш, история и другие пользовательские
файлы. После восстановления приложение стартует с настройками по умолчанию.
Личные настройки восстанавливаются отдельно из backup.
