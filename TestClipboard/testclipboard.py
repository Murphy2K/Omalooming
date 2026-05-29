import tkinter as tk

# Teksti lõikelauale panemine
def copy_to_clipboard(text):
    r = tk.Tk()
    r.withdraw()  # Peidab tühja Tk akna
    r.clipboard_clear()
    r.clipboard_append(text)
    r.update()  # Vajalik lõikelaua uuendamiseks
    r.destroy()

# Teksti lõikelaualt lugemine
def paste_from_clipboard():
    r = tk.Tk()
    r.withdraw()
    result = r.clipboard_get()
    r.destroy()
    return result

# Näide kasutusest
text_to_copy = "See on test tekst"
copy_to_clipboard(text_to_copy)
print("Tekst on lõikelauale pandud.")

copied_text = paste_from_clipboard()
print("Lõikelaualt saadud tekst:", copied_text)
