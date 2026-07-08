# Railway Fix

This version fixes `ModuleNotFoundError: No module named 'app'`.

The main `bot.py` is now self-contained at the project root and imports root-level modules:
- config.py
- database.py
- keyboards.py
- moderation.py

Railway start command:

```bash
python bot.py
```

Important: delete old files from GitHub before uploading this version. Do not keep an older `bot.py` that imports `from app.bot import main`.
