copy /Y "%LOCALAPPDATA%\Microsoft\Edge\User Data\Default\Bookmarks" "%CD%\bookmarks.json"
.\.venv\Scripts\python.exe .\check.py
pause