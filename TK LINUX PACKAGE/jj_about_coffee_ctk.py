"""JJ About + Coffee window (CustomTkinter), a template for any JELLY-JAZZ app.

One Help > About window with the coffee support built in (Adrian, 4 Nov 2026: in the
earlier apps, About and "Buy us a coffee" were two dialogs). Made for the Subtitle
Toolbox; it needs only customtkinter and Pillow, and uses the JJ Stylish Dashboard
colours (from jj_stylish_dashboard_ctk when it's beside it, or the same values here).

    import jj_about_coffee_ctk as about
    help_menu.add_command(label=f"About {APP_NAME}  ☕…", command=lambda: about.show_about(
        root, app_name=APP_NAME, version=APP_VERSION, build=BUILD_DATE,
        blurb="What the app does, in a sentence.",
        art=art_path("My App Icon.png"), cup=art_path("cup-of-coffee.png")))

An app with an About window of its own can add just the card to it instead:
    about.add_coffee_card(outer, APP_NAME, cup=art_path("cup-of-coffee.png")).pack(fill="x")

The art and cup are paths to PNGs (transparent corners are fine); either may be left
out or missing and the words still show. In a PyInstaller EXE, pack both PNGs with
--add-data and pass paths under sys._MEIPASS: see resource_path() below.
"""

import os
import sys
import webbrowser

import customtkinter as ctk
from PIL import Image

try:
    from jj_stylish_dashboard_ctk import AMBER, BORDER, CARD_2, LINK, MUTED, TEXT
except ImportError:     # the JJ Stylish Dashboard palette
    AMBER, BORDER, CARD_2, LINK, MUTED, TEXT = "#fbbf24", "#2a3458", "#1b2442", "#8fb8ff", "#8b93b5", "#e6e9f5"

COFFEE = "#f57c00"      # the coffee orange: the heading, and links when hovered
DONATE_URL = "https://paypal.me/jellyjazzsoftware"
COMPANY = "JELLY-JAZZ SOFTWARE"
# Little Freddy's support words (31 Oct 2026). {app} is the app's name.
SUPPORT_WORDS = ("{app} is free and open source, brought to you by JELLY JAZZ.\n\n"
                 "If it's useful to you, you can buy us a coffee - any amount, any time, "
                 "entirely optional. It helps keep the music and the app going.")


def resource_path(*parts, dev_folder=""):
    """A file packed into the EXE (beside it in sys._MEIPASS), or, from the script, in the
    script's own folder (or its dev_folder, such as "ARTWORK")."""
    if hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, *parts)
    return os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])), dev_folder, *parts)


def make_link(parent, text, url, size=11, color=LINK, bold=False):
    """A clickable underlined link that turns coffee orange on hover (as in Little Freddy)."""
    link = ctk.CTkLabel(parent, text=text, text_color=color, cursor="hand2",
                        font=ctk.CTkFont(size=size, underline=True, weight="bold" if bold else "normal"))
    link.bind("<Button-1>", lambda _e: webbrowser.open(url))
    link.bind("<Enter>", lambda _e: link.configure(text_color=COFFEE))
    link.bind("<Leave>", lambda _e: link.configure(text_color=color))
    return link


def _picture(parent, path, height):
    """A label showing the PNG at this height (its own shape kept), or None if it can't be read."""
    if not path:
        return None
    try:
        img = Image.open(path).convert("RGBA")
    except OSError:
        return None
    size = (round(img.width * height / img.height), height)
    return ctk.CTkLabel(parent, text="", image=ctk.CTkImage(img, size=size))


def add_coffee_card(parent, app_name, cup=None, donate_url=DONATE_URL, support_words=SUPPORT_WORDS,
                    wraplength=360):
    """Just the coffee card, for an app that keeps an About window of its own (Little
    Freddy's, with Freddy playing in it). Returns the card unpacked: pack or grid it.
    The cup sits beside the words; clicking it opens the link too."""
    card = ctk.CTkFrame(parent, fg_color=CARD_2, corner_radius=12, border_width=1, border_color=BORDER)
    inside = ctk.CTkFrame(card, fg_color="transparent")
    inside.pack(fill="x", padx=20, pady=(14, 16))
    cup_label = _picture(inside, cup, 96)
    if cup_label:
        cup_label.pack(side="left", anchor="n", padx=(0, 18), pady=(4, 0))
        cup_label.configure(cursor="hand2")
        cup_label.bind("<Button-1>", lambda _e: webbrowser.open(donate_url))
    text = ctk.CTkFrame(inside, fg_color="transparent")
    text.pack(side="left", fill="both", expand=True)
    ctk.CTkLabel(text, text="Buy us a coffee", text_color=COFFEE,
                 font=ctk.CTkFont(size=18, weight="bold")).pack(anchor="w")
    ctk.CTkLabel(text, text=support_words.format(app=app_name), wraplength=wraplength if cup_label else wraplength + 110,
                 text_color=TEXT, justify="left").pack(anchor="w", pady=(8, 12))
    ctk.CTkLabel(text, text="Click the link to open our PayPal page:", text_color=MUTED).pack(anchor="w")
    make_link(text, donate_url.replace("https://", ""), donate_url, size=16, bold=True).pack(anchor="w", pady=(2, 0))
    ctk.CTkLabel(text, text="(opens in your web browser)", text_color=MUTED,
                 font=ctk.CTkFont(size=11)).pack(anchor="w", pady=(2, 0))
    return card


def show_about(parent, app_name, version, build="", blurb="", art=None, cup=None,
               donate_url=DONATE_URL, company=COMPANY, support_words=SUPPORT_WORDS):
    """Open the About window over parent, centred, modal; Esc, Enter or Close shut it."""
    dialog = ctk.CTkToplevel(parent)
    dialog.title(f"About {app_name}")
    dialog.resizable(False, False)
    dialog.withdraw()
    outer = ctk.CTkFrame(dialog, fg_color="transparent")
    outer.pack(fill="both", expand=True, padx=26, pady=(22, 20))

    # The app: its artwork beside its name.
    top = ctk.CTkFrame(outer, fg_color="transparent")
    top.pack(fill="x")
    picture = _picture(top, art, 150)
    if picture:
        picture.pack(side="left", anchor="n", padx=(0, 22))
    words = ctk.CTkFrame(top, fg_color="transparent")
    words.pack(side="left", fill="both", expand=True)
    ctk.CTkLabel(words, text=app_name, text_color="#ffffff",
                 font=ctk.CTkFont(size=26, weight="bold")).pack(anchor="w")
    ctk.CTkLabel(words, text=f"Version {version}" + (f"   ·   build {build}" if build else ""),
                 text_color=MUTED, font=ctk.CTkFont(size=12)).pack(anchor="w", pady=(0, 10))
    if blurb:
        ctk.CTkLabel(words, text=blurb, wraplength=330, text_color=TEXT, justify="left").pack(anchor="w")
    ctk.CTkLabel(words, text=company, text_color=AMBER,
                 font=ctk.CTkFont(size=13, weight="bold")).pack(anchor="w", pady=(12, 0))

    # The coffee support, in a card of its own under it.
    add_coffee_card(outer, app_name, cup, donate_url, support_words).pack(fill="x", pady=(20, 0))

    close = ctk.CTkButton(outer, text="Close", width=90, command=dialog.destroy)
    close.pack(anchor="e", pady=(18, 0))
    dialog.update_idletasks()
    width, height = dialog.winfo_reqwidth(), dialog.winfo_reqheight()
    x = parent.winfo_rootx() + (parent.winfo_width() - width) // 2
    y = parent.winfo_rooty() + (parent.winfo_height() - height) // 2
    dialog.geometry(f"+{max(x, 0)}+{max(y, 0)}")
    dialog.deiconify()
    dialog.bind("<Escape>", lambda _e: dialog.destroy())
    dialog.bind("<Return>", lambda _e: dialog.destroy())
    dialog.transient(parent)
    dialog.after(50, dialog.grab_set)
    dialog.after(60, lambda: (dialog.lift(), dialog.focus_force(), close.focus_set()))
    return dialog


if __name__ == "__main__":      # a quick look: python jj_about_coffee_ctk.py
    ctk.set_appearance_mode("dark")
    root = ctk.CTk()
    root.geometry("900x600")
    cup = resource_path("cup-of-coffee.png")    # beside this file (the styles collection),
    if not os.path.exists(cup):                 # or in an app's ARTWORK folder
        cup = resource_path("cup-of-coffee.png", dev_folder="ARTWORK")
    ctk.CTkButton(root, text="About...", command=lambda: show_about(
        root, app_name="Demo App", version="1.0", build="today",
        blurb="A demonstration of the JJ About + Coffee window.", cup=cup)).pack(pady=40)
    root.mainloop()
