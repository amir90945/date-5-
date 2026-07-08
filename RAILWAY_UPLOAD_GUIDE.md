# Railway / GitHub upload fix

This package is prepared with the project files at the ZIP root.
After extracting, upload **all files and folders together** to GitHub.
The `app` folder must be beside `bot.py` like this:

```
bot.py
app/
  bot.py
  database.py
  keyboards.py
Procfile
requirements.txt
runtime.txt
```

The previous error `ModuleNotFoundError: No module named 'app'` happens when `bot.py` is uploaded without the `app` folder or when the project is inside an extra nested folder.
