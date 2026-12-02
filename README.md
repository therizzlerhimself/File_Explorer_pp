# File_Explorer_pp
Tired of windows file explorer not helping you find what you need? With File explorer++ you can find any file or folder you want!

File Explorer ++

A fast, simple search tool for Windows that finds files and folders by name, with filters, highlighted matches, and a dark mode.

What it does

Type part of a file or folder name and File Explorer ++ lists everything that matches.

Flexible matching. Capital letters don't matter, and word order doesn't matter. Searching report 2024 finds 2024_final_report.pdf.
Highlighted matches. The parts of each result that match your search are highlighted.
File type filters. Tick Images, Videos, Audio, Documents, Code, Programs, Archives, or Folders to narrow the results. If you tick several, you get any of those types. If you tick none, everything is searched.
Choose where to search. By default it searches your whole PC (every drive). Click Choose folder... to search only one folder, which is much faster. Click Whole PC to switch back.
Max results limit. The default is 1000. Change the number and click Apply. Higher limits can slow down searches.
Live search timer. While searching, it shows how many seconds have passed. When it's done, it shows how many results were found and how long it took.
Click to open. Click any result to open the file or folder with its default program.
Dark mode. Tick the box in the top-right corner. The app remembers your choice next time.
How to open it
Download FileExplorerPP.exe (if you received it as a zip, extract it first).
Double-click it.
If Windows shows "Windows protected your PC", click More info, then Run anyway. See the note below about why this appears.
Type something in the search bar, then press Enter or click Search.

No installation is needed. The first launch may take a few seconds.

Tips
Searching a single folder is much faster than searching the whole PC.
Use specific words to get fewer, more relevant results.
Starting a new search stops the previous one.
Good to know
It searches names only, not what's inside files.
Some folders are skipped automatically when Windows doesn't allow access to them.
Whole PC searches can include system files, such as Windows icons and program files.
It doesn't change your files. It only reads names and opens a file when you click it. It never deletes, moves, or renames anything.
It doesn't use the internet and doesn't collect or send any data.
One small settings file is saved in your user folder (.file_explorer_pp_settings.json) to remember dark mode. Delete it to reset the app to light mode.
About the Windows security warning

Windows shows that warning for apps that aren't digitally signed and haven't been downloaded by many people yet. Signing costs money, so small personal projects usually skip it. The warning doesn't mean the app is harmful, but you should only run it if you got it from someone you trust. Some antivirus programs also flag apps built with PyInstaller by mistake.

Requirements
Windows 10 or 11
No Python or other software needed
Built with

Python and tkinter, packaged into an exe with PyInstaller.
