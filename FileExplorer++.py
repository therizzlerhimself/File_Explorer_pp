#----------------IMPORTS----------------
import tkinter as tk  #GUI library for python
from pathlib import Path #library that helps with working with folders/files and their paths
import os #lets the program talk to the operating system (open files, etc.)
import sys #opening folders or files for other operative systems
import subprocess
import threading      #Lets the program run code in the background
import queue          #a safe way to pass the data between threads
import time           #for displaying time taken to find answers
import json           #to remember dark mode or light mode
from tkinter import filedialog   #for "pick a folder" popup window


#----------------WINDOW SETUP-----------
window = tk.Tk() #creates the main window
window.title("File Explorer ++") #text in the title bar
window.geometry("1500x950") #window size: width x height in pixels

#---------------SETTINGS----------------
search_root = None    #None = whole PC, otherwise the folder the user picked
MAX_RESULTS = 1000


#---------------SEARCH STATE---------------
results_queue = queue.Queue()       #information is put here, then the windows reads it
stop_flag = threading.Event()       #when "set", the running search stops
search_id = 0                       #Which search is current (ignores leftovers from old searches)

searching = False 
start_time = 0


#File taps for filtering 
FILE_TYPES = {
    "Images":    [".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp"],
    "Videos":    [".mp4", ".mov", ".avi", ".mkv"],
    "Audio":     [".mp3", ".wav", ".ogg", ".flac"],
    "Documents": [".pdf", ".docx", ".txt", ".pptx", ".xlsx"],
    "Code":      [".py", ".js", ".html", ".css", ".cpp", ".h"],
    "Programs":  [".exe", ".msi", ".bat", ".lnk"],
    "Archives":  [".zip",".rar",".7z"],
}

#-----------------TITLE--------------------
# A label is just a piece of text shown in the window
title_label = tk.Label(  
    window,                               #which window is in 
    text = "File Explorer ++",            #text to show
    font =("Segoe UI", 35, "bold"),       #(font name, size, style)
    fg ="black"                        # fg = foreground = text color
)
title_label.pack(pady=20) #pack () places it in the window; pady = vertical space


#--------------HIGHLIGHT FUNCTION------------------
#Colors every search word inside the text that was just inserted 
def highlight_words(starts_index,text,words):
    lower_text = text.lower()                       #compare in lowercase, so capitals still match

    for word in words:                              
        pos = 0                                     #where to start looking in the text 
        while True:
            found = lower_text.find(word, pos)       #find the word, starting from pos 
            if found == -1:                         #-1 means "not found anymore"
                break


            #Turn the position in the string into a position in the Text widget
            tag_start = f"{starts_index}+{found}c"                      #start + found characters
            tag_end =f"{starts_index}+{found+len(word)}c"               #End of the word

            results_box.tag_add("highlight", tag_start, tag_end)
            pos = found + len(word)                                     #continue searching after this match


            
#-------------SEARCHER FUNCTION------------------
def the_searcher(my_id, words, active, roots):
    count = 0
    limit_reached = False

    for root in roots:
        if limit_reached:
            break
        try:
            for item in root.rglob("*"):
                if my_id != search_id:
                    return

                name = item.name.lower()
                if all(word in name for word in words):
                    is_folder = item.is_dir()

                    if active:
                        allowed = False
                        if is_folder and "Folders" in active:
                            allowed = True
                        elif not is_folder:
                            ext = item.suffix.lower()
                            for type_name in active:
                                if type_name in FILE_TYPES and ext in FILE_TYPES[type_name]:
                                    allowed = True
                        if not allowed:
                            continue

                    kind = "[Folder]" if is_folder else "[File]"
                    results_queue.put((my_id, "result", f"{kind} {item}\n", words))
                    count += 1

                    if count >= MAX_RESULTS:
                        limit_reached = True
                        break
        except (PermissionError, OSError):
            pass            #this drive/folder had a problem, move on to the next one

    results_queue.put((my_id, "done", count, words))


#------------------------ CHECK QUEUE (runs on the main thread) ------------------------------
def check_queue():
    global searching
    results_box.config(state="normal")

    while not results_queue.empty():
        my_id, kind, data, words = results_queue.get()

        if my_id != search_id:
            continue

        if kind == "result":
            line_start = results_box.index("end-1c")
            results_box.insert(tk.END, data, "card")         #"card" = the box style
            highlight_words(line_start, data, words)
            results_box.insert(tk.END, "\n", "gap")          #small gap between cards
        elif kind == "done":
            took = time.time() -start_time
            results_box.insert("1.0", f"Found {data} results in {took:.1f} seconds\n\n")
            searching = False

    results_box.config(state="disabled")
    window.after(40, check_queue)

#----------------------ANIMATED DOTS------------------------------
#Runs every 200ms. Shows "Searching (seconds)..." with 1-3 dots
def animate_dots():
    if searching:
        elapsed = time.time() - start_time
        dots = int(elapsed * 2.5) % 3 + 1
        searching_label.config(text=f"Searching ({elapsed:.1f} seconds){'.' * dots}")
    else:
        searching_label.config(text="")
    window.after(50, animate_dots)

#---------------------SEARCH FUNCTION (button/ Enter)----------------------------
def do_search():
    global search_id, searching, start_time

    words = search_entry.get().lower().split()

    stop_flag.set()
    search_id += 1
    my_id = search_id

    results_box.config(state="normal")
    results_box.delete("1.0",tk.END)

    if not words:
        searching = False
        results_box.insert(tk.END, "Type something to search.\n")
        results_box.config(state="disabled")
        return

    results_box.config(state="disabled")

    active = [name for name, var in filter_vars.items() if var.get()]

    stop_flag.clear()
    searching = True
    start_time = time.time()
    roots = get_roots()                            #read the choice here, on the main thread
    threading.Thread(target=the_searcher, args=(my_id, words, active, roots), daemon=True).start()


#------------------- OPEN FUNCTION -----------------------
#Runs when you click a result card
def open_results(event):
    index = results_box.index(f"@{event.x},{event.y}")
    line = results_box.get(f"{index} linestart", f"{index} lineend")

    if line.startswith("[File] "):
        path = line[len("[File] "):]
    elif line.startswith("[Folder] "):
        path = line[len("[Folder] "):]
    else:
        return "break"              #clicked the "Found X results" line or a gap

    try:
        if sys.platform == "win32":
            os.startfile(path)
        elif sys.platform == "darwin":
            subprocess.run(["open", path])
        else:
            subprocess.run(["xdg-open", path])
    except OSError as error:
        print("Could not open:", error)
    
    return "break"                  #stops tkinter from selecting text on click



#------------------- HOVER FUNCTIONS -----------------------
#Runs every time the mouse moves over the results box
def on_hover(event):
    results_box.tag_remove("hover", "1.0", tk.END)       #un-hover everything first
    index = results_box.index(f"@{event.x},{event.y}")   #which line is the mouse on?
    line = results_box.get(f"{index} linestart", f"{index} lineend")

    if line.startswith("[File] ") or line.startswith("[Folder] "):
        #lineend+1c includes the newline, so the colour covers the full width
        results_box.tag_add("hover", f"{index} linestart", f"{index} lineend+1c")

#Runs when the mouse leaves the results box
def clear_hover(event):
    results_box.tag_remove("hover", "1.0", tk.END)


#-------------------------APPLY LIMIT FUNCTION---------------------------
#Runs when you click apply or press enter in the limit box
def apply_limit():
    global MAX_RESULTS

    try:
        new_limit = int(limit_entry.get())
        if new_limit <1:
            raise ValueError
    except ValueError:
        limit_entry.delete(0,tk.END)
        limit_entry.insert(0,str(MAX_RESULTS))
        limit_note.config(text=f"Enter a whole number, 1 or higher", fg="red")
        return
    MAX_RESULTS = new_limit
    limit_note.config(text=f"Limit set to {MAX_RESULTS}. Higher limits can slow down searches, use with caution", fg="gray")

#------------------------ THEMES ---------------------------
THEMES = {
    "light": {"bg": "#f0f0f0", "fg": "black", "entry_bg": "white", "button_bg": "#e1e1e1",
              "card": "#e8e8e8", "hover": "darkgray", "hl_bg": "darkblue", "hl_fg": "white"},
    "dark":  {"bg": "#1e1e1e", "fg": "#f0f0f0", "entry_bg": "#2d2d2d", "button_bg": "#3a3a3a",
              "card": "#2b2b2b", "hover": "#4a4a4a", "hl_bg": "#1f6feb", "hl_fg": "white"},
}
current_theme = "light"

#Where the choice is saved: a small file in the user's home folder
SETTINGS_FILE = Path.home() / ".file_explorer_pp_settings.json"

#Reads the saved theme. Falls back to light if there is no file yet.
def load_theme():
    try:
        data = json.loads(SETTINGS_FILE.read_text())
        return "dark" if data.get("theme") == "dark" else "light"
    except Exception:
        return "light"

#Writes the chosen theme to the file
def save_theme(name):
    try:
        SETTINGS_FILE.write_text(json.dumps({"theme": name}))
    except OSError:
        pass

#Repaints every widget with the chosen theme
def apply_theme(name):
    global current_theme
    current_theme = name
    t = THEMES[name]

    window.config(bg=t["bg"])

    for frame in (top_row,search_frame, limit_frame, limit_row, filters_frame, results_frame, folder_frame):
        frame.config(bg=t["bg"])

    for label in (title_label, limit_label, folder_title, folder_label):
        label.config(bg=t["bg"], fg=t["fg"])
    limit_note.config(bg=t["bg"])
    searching_label.config(bg=t["bg"])

    for entry in (search_entry, limit_entry):
        entry.config(bg=t["entry_bg"], fg=t["fg"], insertbackground=t["fg"])

    for button in (search_button, apply_button, choose_button, whole_button):
        button.config(bg=t["button_bg"], fg=t["fg"],
                      activebackground=t["hover"], activeforeground=t["fg"])

    for box in check_boxes + [theme_check]:
        box.config(bg=t["bg"], fg=t["fg"], selectcolor=t["entry_bg"],
                   activebackground=t["bg"], activeforeground=t["fg"])

    results_box.config(bg=t["entry_bg"], fg=t["fg"])
    results_box.tag_configure("card", background=t["card"], foreground=t["fg"])
    results_box.tag_configure("hover", background=t["hover"], foreground=t["fg"])
    results_box.tag_configure("highlight", background=t["hl_bg"], foreground=t["hl_fg"])

#Runs when the Dark mode tick box is clicked
def toggle_theme():
    name = "dark" if dark_var.get() else "light"
    apply_theme(name)
    save_theme(name)


#-------------------- FOLDER CHOOSING -----------------------
#Returns the list of places to search
def get_roots():
    if search_root is not None:
        return [search_root]                       #only the chosen folder

    if os.name == "nt":                            #Windows: every drive that exists (C:, D:, ...)
        letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        return [Path(f"{l}:/") for l in letters if os.path.exists(f"{l}:/")]
    return [Path("/")]                             #Mac/Linux: the top of the file system

#Opens the folder picker popup
def choose_folder():
    global search_root
    chosen = filedialog.askdirectory(title="Choose a folder to search")
    if chosen:                                     #empty if the user pressed Cancel
        search_root = Path(chosen)
        shown = str(search_root)
        if len(shown) > 30:
            shown = "..." + shown[-25:]            #shorten very long paths
        folder_label.config(text=shown)

#Goes back to searching the whole PC
def reset_folder():
    global search_root
    search_root = None
    folder_label.config(text="Whole PC")

#------------TOP ROW (folder | search bar | limit box)------------
#Frames placed with side="left" line up left to right in the order they are created
top_row = tk.Frame(window)
top_row.pack(pady=10)

#-------------------- FOLDER COLUMN (left) -----------------------------
folder_frame = tk.Frame(top_row)
folder_frame.pack(side="left", padx=(0, 250))

folder_title = tk.Label(folder_frame, text="Search in:", font=("Segoe UI", 15))
folder_title.pack()

folder_label = tk.Label(folder_frame, text="Whole PC", font=("Segoe UI", 15, "bold"))
folder_label.pack(pady=2)

choose_button = tk.Button(folder_frame, text="Choose folder...", font=("Segoe UI", 12), command=choose_folder)
choose_button.pack(pady=2)

whole_button = tk.Button(folder_frame, text="Whole PC", font=("Segoe UI", 12), command=reset_folder)
whole_button.pack(pady=2)

#-------------------- SEARCH COLUMN (middle) -----------------------------
search_frame = tk.Frame(top_row)
search_frame.pack(side="left")

search_entry = tk.Entry(search_frame, font=("Segoe UI", 18), width=30)
search_entry.pack(side="left", padx=(0, 10))
search_entry.bind("<Return>", lambda event: do_search())

search_button = tk.Button(search_frame, text="Search", font=("Segoe UI", 12), command=do_search)
search_button.pack(side="left")

#-------------------- LIMIT BOX (right) -----------------------------
limit_frame = tk.Frame(top_row)
limit_frame.pack(side="left", padx=(250, 0))

limit_row = tk.Frame(limit_frame)
limit_row.pack()

limit_label = tk.Label(limit_row, text="Max results:", font=("Segoe UI", 15))
limit_label.pack(side="left", padx=(0, 8))

limit_entry = tk.Entry(limit_row, font=("Segoe UI", 16), width=7)
limit_entry.insert(0, str(MAX_RESULTS))
limit_entry.pack(side="left", padx=(0, 5))
limit_entry.bind("<Return>", lambda event: apply_limit())

apply_button = tk.Button(limit_row, text="Apply", font=("Segoe UI", 14), command=apply_limit)
apply_button.pack(side="left")

#wraplength makes long notes wrap onto a second line instead of stretching the row
limit_note = tk.Label(limit_frame, text="Higher limits can slow down searches.",
                      font=("Segoe UI", 12), fg="gray", wraplength=280)
limit_note.pack()


#-------------------- FILTERS ROW-----------------------------
#Creates filter boxes
filters_frame = tk.Frame(window)
filters_frame.pack(pady=5)

#Checkboxes logic for the filter boxes
check_boxes = []
filter_vars = {}
for name in list(FILE_TYPES) + ["Folders"]:
    var = tk.BooleanVar()
    box = tk.Checkbutton(filters_frame, text=name, variable=var, font=("Segoe UI",15))
    box.pack(side="left",padx=12)
    filter_vars[name] = var
    check_boxes.append(box)


#--------------------SEARCHING LABEL--------------------------------
searching_label = tk.Label(window, text="", font=("Segoe UI", 20), fg="gray")
searching_label.pack()




#---------------- RESULTS AREA-------------------
#A frame to hold the results box and its scrollbar side by side
results_frame = tk.Frame(window)
results_frame.pack (fill="both", expand = True, padx=20, pady=20)

#the scrollbar goes on the right
scrollbar = tk.Scrollbar(results_frame)
scrollbar.pack(side="right", fill = "y")

#The text widget is where results will be shown 
results_box = tk.Text(
    results_frame,
    font= ("Segoe UI", 18),
    yscrollcommand=scrollbar.set, #box tells the scrollbar how far it scrolled
    state = "disabled"           #locks, user cant type
)
#Normal pointer instead of the text-editing I-beam
results_box.config(cursor="arrow")

#The order matters: tags created later win when styles clash
results_box.tag_configure("card", background="#e8e8e8", relief="solid", borderwidth=1, lmargin1=10, lmargin2=10)
results_box.tag_configure("gap", font=("Segoe UI", 4))                      #tiny line = small space
results_box.tag_configure("hover", background="darkgray", foreground="black")
results_box.tag_configure("highlight", background="darkblue", foreground="white")

results_box.pack(side="left", fill="both", expand=True)

results_box.bind("<Button-1>", open_results)          #single click opens (no more double click)
results_box.bind("<B1-Motion>", lambda e: "break")    #stops drag-selecting text
results_box.bind("<Motion>", on_hover)
results_box.bind("<Leave>", clear_hover)


scrollbar.config(command=results_box.yview)  #Scrollbar tells boxes to move when dragged



#---------------DARK MODE TICK BOX (top right corner)-------------------
dark_var = tk.BooleanVar(value=(load_theme() == "dark"))

theme_check = tk.Checkbutton(window, text="Dark mode", variable=dark_var,
                             font=("Segoe UI", 14), command=toggle_theme)
theme_check.place(relx=1.0, x=-15, y=15, anchor="ne")

apply_theme(load_theme())                                   #start with the saved theme

#---------------START THE APP -------------------
check_queue()
animate_dots()
window.mainloop()