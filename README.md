# To-Do List Manager

SE2 · IT – Advanced Programming Tools  
Sandy Hany, Heba Hesham, Belal Hossam, Adam Eslam

## Run the program

Extract the ZIP somewhere you can save files, open a terminal beside `main.py`, and run `python main.py` (or `py main.py` on Windows). Requires Python 3.10+ with Tkinter and SQLite (no extra pip packages).

## Try a task

1. Type “Lab report” in Quick Add and press Enter. Leave the deadline empty or use a date like `2028-02-29`.
2. Click Edit on the card, add “Bring diagrams”, and save.
3. Search for “diagrams” to confirm matching works on descriptions too.
4. Click the circle to mark it done; to undo, open Completed and click the check mark.

If a card looks missing, filters are probably hiding it—clear search and reset both filters to All.

## Data and export

First launch creates `data/tasks.db` inside the project folder. Close the app before copying that file. **Export current view** writes a CSV containing only the currently filtered tasks.
