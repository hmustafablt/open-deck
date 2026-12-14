Set WshShell = CreateObject("WScript.Shell")
WshShell.CurrentDirectory = "C:\Users\user\Desktop\open-deck"
WshShell.Run "cmd /c venv\Scripts\python.exe server/main.py", 0, False