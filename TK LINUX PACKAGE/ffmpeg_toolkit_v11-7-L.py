import os
import sys
import io
import re
import math
import time
import json
import base64
import shutil
import pathlib
import subprocess
import tempfile
import threading
import queue
import ctypes
import ctypes.util
import webbrowser
import tkinter as tk
import customtkinter as ctk
from tkinter import filedialog, messagebox, Menu, ttk
from PIL import Image as PilImage, ImageChops, ImageDraw, ImageTk
import jj_about_coffee_ctk as about

# Drag and drop (a file dropped on an input box opens it) needs the tkinterdnd2
# add-on; without it the Toolkit works as before, just without drops.
try:
    from tkinterdnd2 import TkinterDnD, DND_FILES
except ImportError:
    TkinterDnD = DND_FILES = None


APP_VERSION = "11.7-L"
BUILD_DATE = "9 December 2026"

# ---------------------------------------------------------------- dashboard look
# Palette from JJ's Battery Health Analyser (ui_theme.py), so the apps match.
BG = "#0b1020"          # window background
CARD = "#151c33"        # panels ("cards")
CARD_2 = "#1b2442"      # raised items inside cards: buttons, headers
INSET = "#0f1529"       # sunken areas: log boxes
BORDER = "#2a3458"
TEXT = "#e6e9f5"
MUTED = "#8b93b5"
DISABLED = "#566086"
BLUE = "#3d8bff"
BLUE_HOVER = "#5a9dff"
PURPLE = "#8b5cf6"
GREEN = "#34d399"
AMBER = "#fbbf24"
RED = "#f87171"
SELECTED = "#223b6c"    # blue tint on CARD: selected sidebar item, dropdown hover
HOVER = "#24305a"
SCROLL = "#353c56"
SCROLL_HOVER = "#4c5370"
ABORT = "#b4234a"
ABORT_HOVER = "#db2777"
WARN_FILL = "#3e3930"   # amber tint on CARD, for warning buttons
WARN_HOVER = "#554a33"
FAINT = "#6b7599"       # small print (credits, trademark lines)
LINK = "#8fb8ff"        # links and hint text
PROGRESS = "#f57c00"    # progress bar while processing (orange, as in Little Freddy)
TIP_BG = "#fde68a"      # hover tooltips: soft yellow with black text, easy to read
TIP_TEXT = "#000000"
TIP_BORDER = "#d4a017"
TRIM_PANEL = "#007838"    # Clip & Track Editor's Trim Video panel (as in Little Freddy)
TRIM_BRIGHT = "#4ac600"   # its buttons, and the part of the video being kept
TRIM_HOVER = "#5cd914"
TRIM_DARK = "#04592a"     # the Clear button, and the trim bar before a video is open
TRIM_CUT = "#ffdd00"      # the parts being cut away, on the trim bar: yellow with
TRIM_STRIPE = "#000000"   # black hazard stripes
TRIM_TEXT = "#0b2a06"     # dark text on the bright green
# UI_FONT, MONO_FONT and TEXT_EDITOR_NAME are set per platform below.


def apply_dashboard_theme():
    """Load CustomTkinter's dark-blue theme, then recolour it with the dashboard
    palette. Every widget made afterwards picks it up, so all tools share the look
    without each one being edited. Must run before the main window is created."""
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("dark-blue")
    theme = ctk.ThemeManager.theme

    def put(widget, **values):
        for key, value in values.items():
            theme[widget][key] = [value, value] if isinstance(value, str) and value != "transparent" else value

    put("CTk", fg_color=BG)
    put("CTkToplevel", fg_color=BG)
    put("CTkFrame", corner_radius=12, fg_color=CARD, top_fg_color=CARD_2, border_color=BORDER)
    put("CTkButton", corner_radius=8, border_width=1, fg_color=CARD_2, hover_color=HOVER,
        border_color=BORDER, text_color=TEXT, text_color_disabled=DISABLED)
    put("CTkLabel", text_color=TEXT)
    put("CTkEntry", corner_radius=8, border_width=1, fg_color=CARD, border_color=BORDER,
        text_color=TEXT, placeholder_text_color=MUTED)
    put("CTkCheckBox", corner_radius=5, border_width=2, fg_color=BLUE, border_color=MUTED,
        hover_color=BLUE_HOVER, checkmark_color="#ffffff", text_color=TEXT, text_color_disabled=DISABLED)
    put("CTkSwitch", fg_color=BORDER, progress_color=BLUE, button_color=TEXT,
        button_hover_color="#ffffff", text_color=TEXT, text_color_disabled=DISABLED)
    put("CTkRadioButton", fg_color=BLUE, border_color=MUTED, hover_color=BLUE_HOVER,
        text_color=TEXT, text_color_disabled=DISABLED)
    put("CTkProgressBar", fg_color=CARD_2, progress_color=BLUE, border_color=BORDER)
    put("CTkSlider", fg_color=CARD_2, progress_color=BLUE, button_color=BLUE, button_hover_color=BLUE_HOVER)
    put("CTkOptionMenu", corner_radius=8, fg_color=CARD_2, button_color=CARD_2, button_hover_color=HOVER,
        text_color=TEXT, text_color_disabled=DISABLED)
    put("CTkComboBox", corner_radius=8, border_width=1, fg_color=CARD, border_color=BORDER,
        button_color=BORDER, button_hover_color=MUTED, text_color=TEXT, text_color_disabled=DISABLED)
    put("CTkScrollbar", button_color=SCROLL, button_hover_color=SCROLL_HOVER)
    put("CTkSegmentedButton", corner_radius=8, border_width=2, fg_color=CARD_2, selected_color=BLUE,
        selected_hover_color=BLUE_HOVER, unselected_color=CARD_2, unselected_hover_color=HOVER,
        text_color=TEXT, text_color_disabled=DISABLED)
    put("CTkTextbox", corner_radius=10, border_width=1, fg_color=INSET, border_color=BORDER, text_color=TEXT,
        scrollbar_button_color=SCROLL, scrollbar_button_hover_color=SCROLL_HOVER)
    put("CTkScrollableFrame", label_fg_color=CARD_2)
    put("DropdownMenu", fg_color=CARD_2, hover_color=SELECTED, text_color=TEXT)
    if UI_FONT:
        theme["CTkFont"]["family"] = UI_FONT


def dashboard_card(parent, title=None, **pack):
    """A rounded dark panel like the Battery Monitor's cards. Returns (card, body):
    put widgets in body. The card is packed with `pack` (default: fill x)."""
    card = ctk.CTkFrame(parent, fg_color=CARD, border_width=1, border_color=BORDER, corner_radius=14)
    card.pack(**(pack or {"fill": "x", "pady": (0, 10)}))
    body = ctk.CTkFrame(card, fg_color="transparent")
    body.pack(fill="both", expand=True, padx=16, pady=(10 if title else 12, 12))
    if title:
        ctk.CTkLabel(body, text=title, font=ctk.CTkFont(size=14, weight="bold"),
                     anchor="w").pack(fill="x", pady=(0, 6))
    return card, body


def status_chip(parent):
    """Pill holding a status dot and its text (e.g. "ffmpeg found"). Returns (dot, label)."""
    chip = ctk.CTkFrame(parent, fg_color=CARD, border_width=1, border_color=BORDER, corner_radius=12)
    chip.pack(side="left", padx=(8, 0))
    dot = ctk.CTkLabel(chip, text="\u25cf", font=ctk.CTkFont(size=12), width=14)
    dot.pack(side="left", padx=(10, 4), pady=2)
    label = ctk.CTkLabel(chip, text="", font=ctk.CTkFont(size=12), text_color=MUTED)
    label.pack(side="left", padx=(0, 12), pady=2)
    return dot, label


class ActivityBar(ctk.CTkProgressBar):
    """Indeterminate progress bar that is invisible while idle: at rest a CTk
    indeterminate bar still shows a bright segment, which looks like activity."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._idle()

    def _idle(self):
        # Only an idle *indeterminate* bar is hidden; a determinate one shows its %.
        if self.cget("mode") == "indeterminate":
            super().configure(progress_color=self.cget("fg_color"))
        else:
            super().configure(progress_color=PROGRESS)

    def configure(self, require_redraw=False, **kwargs):
        super().configure(require_redraw=require_redraw, **kwargs)
        if "mode" in kwargs:
            self._idle()

    def start(self):
        super().configure(progress_color=PROGRESS)
        super().start()

    def stop(self):
        super().stop()
        self._idle()


class AccentButton(ctk.CTkButton):
    """Coloured action button (Run = blue, Abort = crimson) that turns dark
    while disabled, like the Battery Monitor's buttons, so it doesn't look
    clickable when it isn't."""

    COLOURS = {"primary": (BLUE, BLUE_HOVER), "danger": (ABORT, ABORT_HOVER)}

    def __init__(self, *args, kind="primary", **kwargs):
        self._accent, hover = self.COLOURS[kind]
        kwargs.setdefault("font", ctk.CTkFont(size=14, weight="bold"))
        kwargs.setdefault("height", 36)
        super().__init__(*args, hover_color=hover, border_width=0, text_color="#ffffff",
                         text_color_disabled=DISABLED, **kwargs)
        self._apply_state()

    def _apply_state(self):
        disabled = self.cget("state") == "disabled"
        super().configure(fg_color="#232b4a" if disabled else self._accent)

    def configure(self, require_redraw=False, **kwargs):
        super().configure(require_redraw=require_redraw, **kwargs)
        if "state" in kwargs:
            self._apply_state()


MIN_RECOMMENDED_FFMPEG_MAJOR = 4
OLD_FFMPEG_ERROR_SIGNATURES = ("Unrecognized option", "Option not found", "Unrecognised option")

# Standard window-suppression flags for Windows compiled GUI EXEs (e.g. PyInstaller --noconsole)
SUBPROCESS_WINDOW_KWARGS = {}
if sys.platform == "win32":
    _startupinfo = subprocess.STARTUPINFO()
    _startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    _startupinfo.wShowWindow = 0  # SW_HIDE
    SUBPROCESS_WINDOW_KWARGS = {
        "startupinfo": _startupinfo,
        "creationflags": getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000),
    }


def full_speed(proc):
    """Windows 11 can treat a hidden FFmpeg as background work ("power
    throttling" / EcoQoS) and keep it on the slow efficiency cores of
    chips like Intel's 12th gen and later, leaving the fast cores idle:
    with the app's window behind another, a job on an i7-12700F used 4 of
    its 20 threads. This tells Windows not to (ControlMask = execution
    speed, StateMask = off). Does nothing elsewhere, or if Windows refuses.
    Returns True when Windows accepted it (None where it doesn't apply).
    (From Little Freddy 2.0.)"""
    if sys.platform != "win32" or proc is None:
        return None
    try:
        import ctypes
        from ctypes import wintypes

        class PowerThrottlingState(ctypes.Structure):
            _fields_ = [("Version", wintypes.ULONG), ("ControlMask", wintypes.ULONG),
                        ("StateMask", wintypes.ULONG)]

        kernel32 = ctypes.windll.kernel32
        kernel32.SetProcessInformation.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p,
                                                   wintypes.DWORD]
        state = PowerThrottlingState(1, 0x1, 0x0)  # PROCESS_POWER_THROTTLING_EXECUTION_SPEED, off
        return bool(kernel32.SetProcessInformation(wintypes.HANDLE(int(proc._handle)), 4,  # ProcessPowerThrottling
                                                   ctypes.byref(state), ctypes.sizeof(state)))
    except Exception:
        return False


def ffmpeg_threads():
    """How many threads FFmpeg may use while "Keep the PC quick" is ticked: 60% of
    the PC's, rounded up, never fewer than 2 (a 2-thread PC keeps both). 20 -> 12,
    16 -> 10, 8 -> 5, 4 -> 3. (From Little Freddy 2.6, 14 Nov 2026: measured on an
    i7-12700F, a heavy x264 job ran at full speed down to 10 threads, a plain 720p
    one at 82% on 12, and other programs were about 56-63% slower while it ran,
    against 75-80% with no limit.)"""
    total = os.cpu_count() or 2
    return total if total <= 2 else max(2, math.ceil(total * 0.6))


def cap_threads(cmd, n):
    """cmd with FFmpeg's thread options set to n, so it uses about n threads in all:
    reading each input (-threads before every -i), the filters (-filter_threads,
    -filter_complex_threads) and the encoder (-threads after the last input; for
    x265, its thread pool, pools=n: -threads would set its frame threads instead,
    which can cost a little quality). (From Little Freddy 2.6.)"""
    n = str(n)
    out = [cmd[0], "-filter_threads", n, "-filter_complex_threads", n]
    last_input = None
    i = 1
    while i < len(cmd):
        if cmd[i] == "-i" and i + 1 < len(cmd):
            out += ["-threads", n, "-i", cmd[i + 1]]
            last_input = len(out)
            i += 2
            continue
        out.append(cmd[i])
        i += 1
    if last_input is None:
        return list(cmd)
    if "libx265" not in out:
        return out[:last_input] + ["-threads", n] + out[last_input:]
    if "-x265-params" in out:
        p = out.index("-x265-params") + 1
        out[p] = f"{out[p]}:pools={n}" if out[p] else f"pools={n}"
        return out
    return out[:last_input] + ["-x265-params", f"pools={n}"] + out[last_input:]


def quick_pc(cmd, kwargs, on):
    """With Keep the PC quick (Settings) on: cmd with the thread cap, run at below
    normal priority (nice on Linux), so other programs stay quicker. Returns (cmd, kwargs)."""
    if not on or not isinstance(cmd, (list, tuple)) or not cmd:
        return cmd, kwargs
    cmd, kwargs = cap_threads(list(cmd), ffmpeg_threads()), dict(kwargs)
    if sys.platform == "win32":
        kwargs["creationflags"] = kwargs.get("creationflags", 0) | 0x00004000  # BELOW_NORMAL
    elif shutil.which("nice"):
        cmd = ["nice", "-n", "10", *cmd]
    return cmd, kwargs

# ffplay needs its own SDL window to actually be visible (unlike the hidden
# background ffmpeg calls above). CREATE_NO_WINDOW alone only suppresses the
# text console -- it does not hide windows the process creates itself -- so
# omit the STARTUPINFO/SW_HIDE override used for silent conversions.
PLAYER_SUBPROCESS_KWARGS = {}
if sys.platform == "win32":
    PLAYER_SUBPROCESS_KWARGS = {
        "creationflags": getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000),
    }

class _XKeyEvent(ctypes.Structure):
    _fields_ = [
        ("type", ctypes.c_int), ("serial", ctypes.c_ulong),
        ("send_event", ctypes.c_int), ("display", ctypes.c_void_p),
        ("window", ctypes.c_ulong), ("root", ctypes.c_ulong),
        ("subwindow", ctypes.c_ulong), ("time", ctypes.c_ulong),
        ("x", ctypes.c_int), ("y", ctypes.c_int),
        ("x_root", ctypes.c_int), ("y_root", ctypes.c_int),
        ("state", ctypes.c_uint), ("keycode", ctypes.c_uint),
        ("same_screen", ctypes.c_int),
    ]


class _XEvent(ctypes.Union):
    _fields_ = [("xkey", _XKeyEvent), ("pad", ctypes.c_long * 24)]


class _XWindowAttributes(ctypes.Structure):
    _fields_ = [
        ("x", ctypes.c_int), ("y", ctypes.c_int),
        ("width", ctypes.c_int), ("height", ctypes.c_int),
        ("border_width", ctypes.c_int), ("depth", ctypes.c_int),
        ("visual", ctypes.c_void_p), ("root", ctypes.c_ulong),
        ("class_", ctypes.c_int), ("bit_gravity", ctypes.c_int),
        ("win_gravity", ctypes.c_int), ("backing_store", ctypes.c_int),
        ("backing_planes", ctypes.c_ulong), ("backing_pixel", ctypes.c_ulong),
        ("save_under", ctypes.c_int), ("colormap", ctypes.c_ulong),
        ("map_installed", ctypes.c_int), ("map_state", ctypes.c_int),
        ("all_event_masks", ctypes.c_long), ("your_event_mask", ctypes.c_long),
        ("do_not_propagate_mask", ctypes.c_long),
        ("override_redirect", ctypes.c_int), ("screen", ctypes.c_void_p),
    ]


class X11Windows:
    """Just enough of libX11 (through ctypes, so nothing extra to install) to do
    on Linux what user32 does on Windows for the clip preview: find ffplay's
    window by its title, embed it in a Tk frame, pop it back out, and send it
    key presses. Works on X11 and XWayland. Every call quietly returns
    None/False when it can't, so the caller falls back to a separate window."""

    def __init__(self):
        self._lock = threading.Lock()
        self._lib = None
        self._display = None
        self._tried = False
        self._error_handler = None

    def _connect(self):
        """Open our own X connection on first use. False if there's no X."""
        if self._display:
            return True
        if self._tried:
            return False
        self._tried = True
        try:
            lib = ctypes.cdll.LoadLibrary(ctypes.util.find_library("X11") or "libX11.so.6")
            vp, ul, c_int = ctypes.c_void_p, ctypes.c_ulong, ctypes.c_int
            lib.XOpenDisplay.restype = vp
            lib.XOpenDisplay.argtypes = [ctypes.c_char_p]
            lib.XDefaultRootWindow.restype = ul
            lib.XDefaultRootWindow.argtypes = [vp]
            lib.XInternAtom.restype = ul
            lib.XInternAtom.argtypes = [vp, ctypes.c_char_p, c_int]
            lib.XQueryTree.argtypes = [
                vp, ul, ctypes.POINTER(ul), ctypes.POINTER(ul),
                ctypes.POINTER(ctypes.POINTER(ul)), ctypes.POINTER(ctypes.c_uint),
            ]
            lib.XGetWindowProperty.argtypes = [
                vp, ul, ul, ctypes.c_long, ctypes.c_long, c_int, ul,
                ctypes.POINTER(ul), ctypes.POINTER(c_int), ctypes.POINTER(ul),
                ctypes.POINTER(ul), ctypes.POINTER(ctypes.POINTER(ctypes.c_ubyte)),
            ]
            lib.XFree.argtypes = [vp]
            for name in ("XUnmapWindow", "XMapWindow", "XRaiseWindow"):
                getattr(lib, name).argtypes = [vp, ul]
            lib.XReparentWindow.argtypes = [vp, ul, ul, c_int, c_int]
            lib.XMoveResizeWindow.argtypes = [vp, ul, c_int, c_int, ctypes.c_uint, ctypes.c_uint]
            lib.XSync.argtypes = [vp, c_int]
            lib.XGrabServer.argtypes = [vp]
            lib.XUngrabServer.argtypes = [vp]
            lib.XGetWindowAttributes.argtypes = [vp, ul, ctypes.POINTER(_XWindowAttributes)]
            lib.XKeysymToKeycode.restype = ctypes.c_ubyte
            lib.XKeysymToKeycode.argtypes = [vp, ul]
            lib.XSendEvent.argtypes = [vp, ul, c_int, ctypes.c_long, ctypes.POINTER(_XEvent)]
            lib.XSetErrorHandler.restype = vp
            lib.XSetErrorHandler.argtypes = [vp]

            display = lib.XOpenDisplay(None)
            if not display:
                return False

            # Xlib's default error handler exits the whole app, and ffplay's
            # window can vanish mid-call when a clip ends. Ignore errors on our
            # own connection; pass anything else on to Tk's handler.
            handler_type = ctypes.CFUNCTYPE(c_int, vp, vp)
            previous = []

            def on_error(err_display, event):
                if err_display == display:
                    return 0
                return previous[0](err_display, event) if previous else 0

            self._error_handler = handler_type(on_error)
            old = lib.XSetErrorHandler(ctypes.cast(self._error_handler, vp))
            if old:
                previous.append(handler_type(old))
            self._lib, self._display = lib, display
            return True
        except Exception:
            return False

    def _text_property(self, window, atom):
        lib, d = self._lib, self._display
        actual_type, actual_format = ctypes.c_ulong(), ctypes.c_int()
        nitems, after = ctypes.c_ulong(), ctypes.c_ulong()
        data = ctypes.POINTER(ctypes.c_ubyte)()
        status = lib.XGetWindowProperty(
            d, window, atom, 0, 1024, False, 0, ctypes.byref(actual_type),
            ctypes.byref(actual_format), ctypes.byref(nitems), ctypes.byref(after),
            ctypes.byref(data),
        )
        if status != 0 or not data:
            return None
        try:
            if actual_format.value != 8:
                return None
            return ctypes.string_at(data, nitems.value).decode("utf-8", "replace")
        finally:
            lib.XFree(data)

    def _cardinal_property(self, window, atom):
        """First number of a 32-bit property such as _NET_WM_PID, or None."""
        lib, d = self._lib, self._display
        actual_type, actual_format = ctypes.c_ulong(), ctypes.c_int()
        nitems, after = ctypes.c_ulong(), ctypes.c_ulong()
        data = ctypes.POINTER(ctypes.c_ubyte)()
        status = lib.XGetWindowProperty(
            d, window, atom, 0, 1, False, 0, ctypes.byref(actual_type),
            ctypes.byref(actual_format), ctypes.byref(nitems), ctypes.byref(after),
            ctypes.byref(data),
        )
        if status != 0 or not data:
            return None
        try:
            if actual_format.value != 32 or nitems.value < 1:
                return None
            return ctypes.cast(data, ctypes.POINTER(ctypes.c_ulong))[0]
        finally:
            lib.XFree(data)

    def _tree(self, window):
        """(parent, [children]) of a window, or (None, []) if it's gone."""
        lib, d = self._lib, self._display
        root, parent = ctypes.c_ulong(), ctypes.c_ulong()
        children = ctypes.POINTER(ctypes.c_ulong)()
        count = ctypes.c_uint()
        if not lib.XQueryTree(d, window, ctypes.byref(root), ctypes.byref(parent),
                              ctypes.byref(children), ctypes.byref(count)):
            return None, []
        kids = [children[i] for i in range(count.value)]
        if children:
            lib.XFree(children)
        return parent.value, kids

    def find_window(self, title, pid=None, deep=True):
        """Find ffplay's window. With `pid`, first look for a top-level window
        owned by that process: that's quick, and it finds the window while
        ffplay still has it hidden (before its title is set). With `deep`,
        then search the whole tree for the deepest window owned by `pid` or
        titled `title` (a window manager's frame can carry the same name)."""
        if not title and not pid:
            return None
        with self._lock:
            if not self._connect():
                return None
            try:
                lib, d = self._lib, self._display
                root = lib.XDefaultRootWindow(d)
                pid_atom = lib.XInternAtom(d, b"_NET_WM_PID", False)
                if pid:
                    for window in self._tree(root)[1]:
                        if self._cardinal_property(window, pid_atom) == pid:
                            return window
                if not deep:
                    return None
                atoms = (lib.XInternAtom(d, b"_NET_WM_NAME", False), 39)  # 39 = WM_NAME
                best, best_depth = None, -1
                stack = [(root, 0)]
                while stack:
                    window, depth = stack.pop()
                    if depth > best_depth:
                        if pid and self._cardinal_property(window, pid_atom) == pid:
                            best, best_depth = window, depth
                        elif title:
                            for atom in atoms:
                                name = self._text_property(window, atom)
                                if name and name.startswith(title):
                                    best, best_depth = window, depth
                                    break
                    stack.extend((child, depth + 1) for child in self._tree(window)[1])
                return best
            except Exception:
                return None

    def claim_hidden(self, window, parent, width, height):
        """If the window hasn't been shown yet, move it into `parent` now, so
        when ffplay shows it, it appears straight inside the preview panel
        and the window manager never sees it. False if it's already showing.
        The server is grabbed so ffplay can't show it halfway through."""
        with self._lock:
            if not self._connect():
                return False
            lib, d = self._lib, self._display
            root = lib.XDefaultRootWindow(d)
            lib.XGrabServer(d)
            try:
                attrs = _XWindowAttributes()
                ok = lib.XGetWindowAttributes(d, window, ctypes.byref(attrs))
                if not ok or attrs.map_state != 0 or self._tree(window)[0] != root:
                    return False  # 0 = IsUnmapped; a frame parent means it's managed
                lib.XReparentWindow(d, window, parent, 0, 0)
                lib.XMoveResizeWindow(d, window, 0, 0, max(width, 1), max(height, 1))
                return True
            finally:
                lib.XUngrabServer(d)
                lib.XSync(d, False)

    def release_from_wm(self, window, timeout=1.5):
        """Hide the window and wait for the window manager to let go of it.
        Otherwise the WM can grab it back moments after it's embedded.
        Blocks, so call it from a worker thread."""
        with self._lock:
            if not self._connect():
                return False
            lib, d = self._lib, self._display
            root = lib.XDefaultRootWindow(d)
            lib.XUnmapWindow(d, window)
            lib.XSync(d, False)
        deadline = time.time() + timeout
        while time.time() < deadline:
            time.sleep(0.05)
            with self._lock:
                parent, _ = self._tree(window)
            if parent is None:
                return False
            if parent == root:
                time.sleep(0.05)  # let the WM finish tidying its frame away
                return True
        return True  # no window manager frame (or a slow WM): carry on anyway

    def embed(self, window, parent, width, height):
        with self._lock:
            if not self._connect():
                return False
            lib, d = self._lib, self._display
            current_parent, _ = self._tree(window)
            if current_parent is None:
                return False
            if current_parent != parent:
                lib.XReparentWindow(d, window, parent, 0, 0)
            lib.XMoveResizeWindow(d, window, 0, 0, max(width, 1), max(height, 1))
            lib.XMapWindow(d, window)
            lib.XSync(d, False)
            return True

    def unembed(self, window):
        """Hand the window back to the desktop as a normal window."""
        with self._lock:
            if not self._connect():
                return False
            lib, d = self._lib, self._display
            lib.XUnmapWindow(d, window)
            lib.XReparentWindow(d, window, lib.XDefaultRootWindow(d), 100, 100)
            lib.XMoveResizeWindow(d, window, 100, 100, 960, 600)
            lib.XMapWindow(d, window)
            lib.XRaiseWindow(d, window)
            lib.XSync(d, False)
            return True

    def move_resize(self, window, x, y, width, height):
        with self._lock:
            if not self._connect():
                return False
            lib, d = self._lib, self._display
            lib.XMoveResizeWindow(d, window, x, y, max(width, 1), max(height, 1))
            lib.XSync(d, False)
            return True

    def raise_window(self, window):
        with self._lock:
            if not self._connect():
                return False
            lib, d = self._lib, self._display
            lib.XMapWindow(d, window)
            lib.XRaiseWindow(d, window)
            lib.XSync(d, False)
            return True

    def send_key(self, window, keysym):
        with self._lock:
            if not self._connect():
                return False
            lib, d = self._lib, self._display
            keycode = lib.XKeysymToKeycode(d, keysym)
            if not keycode:
                return False
            event = _XEvent()
            key = event.xkey
            key.display, key.window = d, window
            key.root = lib.XDefaultRootWindow(d)
            key.keycode, key.same_screen = keycode, 1
            key.x = key.y = key.x_root = key.y_root = 1
            for event_type, mask in ((2, 1), (3, 2)):  # KeyPress, KeyRelease
                key.type = event_type
                lib.XSendEvent(d, window, True, mask, ctypes.byref(event))
            lib.XSync(d, False)
            return True


X11 = X11Windows()

ASPECT_RATIO_STANDARDS = {
    1.0: "1:1 (Square)",
    1.333: "4:3 (Legacy / Academy)",
    1.5: "3:2 (Photography)",
    1.6: "16:10 (Widescreen Monitor)",
    1.778: "16:9 (Standard Widescreen / HD)",
    1.85: "1.85:1 (Theatrical Widescreen)",
    2.35: "2.35:1 (Cinemascope)",
    2.39: "2.39:1 (Theatrical Anamorphic)",
    2.4: "2.40:1 (Anamorphic Widescreen)",
    3.556: "32:9 (Ultra-Ultrawide)",
    0.562: "9:16 (Vertical Video / Shorts)",
    0.75: "3:4 (Vertical Multi-image)",
}


def calculate_aspect_ratio(width, height, tolerance=0.015, near_tolerance=0.06):
    gcd = math.gcd(width, height)
    raw_ratio_str = f"{width // gcd}:{height // gcd}" if gcd else "N/A"
    decimal_ratio = width / height if height else 0

    closest_match = "Unknown Custom Ratio"
    smallest_difference = tolerance
    nearest_label = None
    nearest_difference = None

    for standard_decimal, label in ASPECT_RATIO_STANDARDS.items():
        difference = abs(decimal_ratio - standard_decimal)
        if nearest_difference is None or difference < nearest_difference:
            nearest_difference = difference
            nearest_label = label
        if difference < smallest_difference:
            smallest_difference = difference
            closest_match = label

    near_miss_standard = None
    if (
        closest_match == "Unknown Custom Ratio"
        and nearest_difference is not None
        and nearest_difference < near_tolerance
    ):
        near_miss_standard = nearest_label

    return {
        "dimensions": f"{width}x{height}",
        "raw_mathematical_ratio": raw_ratio_str,
        "industry_standard_match": closest_match,
        "near_miss_standard": near_miss_standard,
    }


FFMPEG_BINARY_NAME = "ffmpeg.exe" if sys.platform == "win32" else "ffmpeg"
FFPROBE_BINARY_NAME = "ffprobe.exe" if sys.platform == "win32" else "ffprobe"
FFPLAY_BINARY_NAME = "ffplay.exe" if sys.platform == "win32" else "ffplay"
EASTER_EGG_VIDEO = "Ffffreddy.mp4"  # loose file shipped next to the app
# 11.7: the "Buy us a coffee" card in Help > About is the JJ About and Coffee
# component (jj_about_coffee_ctk.py, beside this script).
COFFEE = "#f57c00"      # links turn this orange when hovered


def coffee_cup_path():
    """cup-of-coffee.png: packed into the EXE, or (from the script) in the
    ARTWORK folder here, or the assets folder in the GitHub copy, or beside
    the script (the Linux package)."""
    for folder in ("", "ARTWORK", "assets"):
        path = about.resource_path("cup-of-coffee.png", dev_folder=folder)
        if os.path.isfile(path):
            return path
    return None


# Fonts and the log viewer's name differ by platform: Consolas / Segoe UI and
# Notepad only exist on Windows, and Tk silently swaps a missing font for a
# proportional one (which breaks the column-aligned log output).
if sys.platform == "win32":
    MONO_FONT, UI_FONT, TEXT_EDITOR_NAME = "Consolas", "Segoe UI", "Notepad"
elif sys.platform == "darwin":
    MONO_FONT, UI_FONT, TEXT_EDITOR_NAME = "Menlo", "Helvetica Neue", "TextEdit"
else:
    MONO_FONT, UI_FONT, TEXT_EDITOR_NAME = "DejaVu Sans Mono", "DejaVu Sans", "Text Editor"

VIDEO_FILTERS = [
    ("Video files", "*.mp4 *.mov *.mkv *.avi *.mxf *.m4v *.wmv"),
    ("All files", "*.*"),
]

# Friendlier labels for the common ffprobe subtitle codec names.
SUBTITLE_CODEC_NAMES = {
    "subrip": "SRT", "ass": "ASS", "ssa": "SSA", "webvtt": "WebVTT",
    "mov_text": "mov_text", "hdmv_pgs_subtitle": "PGS",
    "dvd_subtitle": "VobSub", "dvb_subtitle": "DVB",
}
# Subtitles stored as pictures rather than text.
PICTURE_SUBTITLE_CODECS = {"hdmv_pgs_subtitle", "dvd_subtitle", "dvb_subtitle", "xsub"}

# Names for the ISO 639-2 language codes most often found in video files.
LANGUAGE_NAMES = {
    "eng": "English", "fre": "French", "fra": "French", "ger": "German",
    "deu": "German", "spa": "Spanish", "ita": "Italian", "por": "Portuguese",
    "dut": "Dutch", "nld": "Dutch", "swe": "Swedish", "nor": "Norwegian",
    "nob": "Norwegian", "dan": "Danish", "fin": "Finnish", "pol": "Polish",
    "cze": "Czech", "ces": "Czech", "hun": "Hungarian", "gre": "Greek",
    "ell": "Greek", "tur": "Turkish", "rus": "Russian", "ukr": "Ukrainian",
    "ara": "Arabic", "heb": "Hebrew", "hin": "Hindi", "jpn": "Japanese",
    "kor": "Korean", "chi": "Chinese", "zho": "Chinese", "tha": "Thai",
    "vie": "Vietnamese", "ind": "Indonesian", "may": "Malay", "msa": "Malay",
    "rum": "Romanian", "ron": "Romanian", "bul": "Bulgarian", "hrv": "Croatian",
    "srp": "Serbian", "slv": "Slovenian", "slo": "Slovak", "slk": "Slovak",
    "est": "Estonian", "lav": "Latvian", "lit": "Lithuanian", "ice": "Icelandic",
    "isl": "Icelandic", "per": "Persian", "fas": "Persian", "und": "Undefined",
}


class CTkRangeSlider(ctk.CTkFrame):
    def __init__(
        self,
        master,
        min_val=0.0,
        max_val=100.0,
        start_val=None,
        end_val=None,
        command=None,
        width=400,
        height=36,
        track_color=BORDER,
        range_color=BLUE,
        handle_color="#ffffff",
        handle_radius=9,
        **kwargs,
    ):
        super().__init__(master, width=width, height=height, fg_color="transparent", **kwargs)

        self.min_val = float(min_val)
        self.max_val = float(max_val)
        self.start_val = float(start_val if start_val is not None else min_val)
        self.end_val = float(end_val if end_val is not None else max_val)
        self.command = command
        self.width = width
        self.height = height
        self.radius = handle_radius
        self.padding = self.radius + 4
        self.track_color = track_color
        self.range_color = range_color
        self.handle_color = handle_color
        self.enabled = True

        canvas_color = self._apply_appearance_mode(master.cget("fg_color"))
        if canvas_color == "transparent":
            canvas_color = self._apply_appearance_mode(
                ctk.ThemeManager.theme["CTkFrame"]["fg_color"]
            )
        self.canvas = tk.Canvas(
            self, width=width, height=height, bg=canvas_color, highlightthickness=0
        )
        self.canvas.pack(fill="both", expand=True)
        self.active_handle = None
        self.canvas.bind("<Configure>", self._on_resize)
        self.canvas.bind("<ButtonPress-1>", self._on_press)
        self.canvas.bind("<B1-Motion>", self._on_drag)
        self.canvas.bind("<ButtonRelease-1>", self._on_release)

    def _value_to_x(self, value):
        usable_width = max(1, self.width - 2 * self.padding)
        ratio = ((value - self.min_val) / (self.max_val - self.min_val)) if self.max_val > self.min_val else 0
        return self.padding + ratio * usable_width

    def _x_to_value(self, x):
        usable_width = max(1, self.width - 2 * self.padding)
        ratio = max(0.0, min(1.0, (x - self.padding) / usable_width))
        return self.min_val + ratio * (self.max_val - self.min_val)

    def _draw_slider(self):
        self.canvas.delete("all")
        center_y = self.height // 2
        track_height = 6
        start_x = self._value_to_x(self.start_val)
        end_x = self._value_to_x(self.end_val)
        self.canvas.create_line(
            self.padding, center_y, self.width - self.padding, center_y,
            width=track_height, fill=self.track_color, capstyle="round",
        )
        self.canvas.create_line(
            start_x, center_y, end_x, center_y,
            width=track_height, fill=self.range_color, capstyle="round",
        )
        for x in (start_x, end_x):
            self.canvas.create_oval(
                x - self.radius, center_y - self.radius,
                x + self.radius, center_y + self.radius,
                fill=self.handle_color, outline=self.range_color, width=2,
            )

    def _on_resize(self, event):
        self.width = max(1, event.width)
        self.height = max(1, event.height)
        self._draw_slider()

    def _on_press(self, event):
        if not self.enabled:
            return
        start_x = self._value_to_x(self.start_val)
        end_x = self._value_to_x(self.end_val)
        start_distance = abs(event.x - start_x)
        end_distance = abs(event.x - end_x)
        if start_distance < end_distance and start_distance <= self.radius * 2.5:
            self.active_handle = "start"
        elif end_distance <= self.radius * 2.5:
            self.active_handle = "end"
        else:
            self.active_handle = None

    def _on_drag(self, event):
        if not self.enabled or not self.active_handle:
            return
        minimum_gap = min(0.1, max(0.001, (self.max_val - self.min_val) / 1000))
        new_value = self._x_to_value(event.x)
        if self.active_handle == "start":
            self.start_val = max(self.min_val, min(new_value, self.end_val - minimum_gap))
        else:
            self.end_val = min(self.max_val, max(new_value, self.start_val + minimum_gap))
        self._draw_slider()
        if self.command:
            self.command(self.start_val, self.end_val)

    def _on_release(self, _event):
        self.active_handle = None

    def get_range(self):
        return self.start_val, self.end_val

    def set_range(self, start, end):
        if self.max_val < self.min_val:
            self.max_val = self.min_val
        self.start_val = max(self.min_val, min(float(start), self.max_val))
        self.end_val = max(self.start_val, min(float(end), self.max_val))
        self._draw_slider()


# Baked-in base64 copy of icon_source.jpg -- used for the splash-screen
# logo so it's always present in the compiled EXE, with no dependency on
# a loose file being shipped alongside it.
ICON_SOURCE_JPG_B64 = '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ZWN0VG9wbG9uZwAAAAAAOEJJTQPtAAAAAAAQAF/8kgABAAIAX/ySAAEAAjhCSU0EJgAAAAAADgAAAAAAAAAAAAA/gAAAOEJJTQQNAAAAAAAEAAAAWjhCSU0EGQAAAAAABAAAAB44QklNA/MAAAAAAAkAAAAAAAAAAAEAOEJJTScQAAAAAAAKAAEAAAAAAAAAAjhCSU0D9QAAAAAASAAvZmYAAQBsZmYABgAAAAAAAQAvZmYAAQChmZoABgAAAAAAAQAyAAAAAQBaAAAABgAAAAAAAQA1AAAAAQAtAAAABgAAAAAAAThCSU0D+AAAAAAAcAAA/////////////////////////////wPoAAAAAP////////////////////////////8D6AAAAAD/////////////////////////////A+gAAAAA/////////////////////////////wPoAAA4QklNBAAAAAAAAAIAADhCSU0EAgAAAAAAAgAAOEJJTQQwAAAAAAABAQA4QklNBC0AAAAAAAYAAQAAACg4QklNBAgAAAAAABAAAAABAAACQAAAAkAAAAAAOEJJTQQeAAAAAAAEAAAAADhCSU0EGgAAAAADSwAAAAYAAAAAAAAAAAAAAfQAAAH0AAAACwBpAGMAbwBuAF8AcwBvAHUAcgBjAGUAAAABAAAAAAAAAAAAAAAAAAAAAAAAAAEAAAAAAAAAAAAAAfQAAAH0AAAAAAAAAAAAAAAAAAAAAAEAAAAAAAAAAAAAAAAAAAAAAAAAEAAAAAEAAAAAAABudWxsAAAAAgAAAAZib3VuZHNPYmpjAAAAAQAAAAAAAFJjdDEAAAAEAAAAAFRvcCBsb25nAAAAAAAAAABMZWZ0bG9uZwAAAAAAAAAAQnRvbWxvbmcAAAH0AAAAAFJnaHRsb25nAAAB9AAAAAZzbGljZXNWbExzAAAAAU9iamMAAAABAAAAAAAFc2xpY2UAAAASAAAAB3NsaWNlSURsb25nAAAAAAAAAAdncm91cElEbG9uZwAAAAAAAAAGb3JpZ2luZW51bQAAAAxFU2xpY2VPcmlnaW4AAAANYXV0b0dlbmVyYXRlZAAAAABUeXBlZW51bQAAAApFU2xpY2VUeXBlAAAAAEltZyAAAAAGYm91bmRzT2JqYwAAAAEAAAAAAABSY3QxAAAABAAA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rsPDfe+os9Xa1u1nrepsQ+i/UP6rdDyBlYOE37S36N9rnWub/wAV6pcyp38utvqJKa/+Lj6vX9A+q9OPlAsysp7srIrM+x1ga1lR3Bu17KaqvVb/AKb1F1CSSSn/2QA4QklNBCEAAAAAAFcAAAABAQAAAA8AQQBkAG8AYgBlACAAUABoAG8AdABvAHMAaABvAHAAAAAUAEEAZABvAGIAZQAgAFAAaABvAHQAbwBzAGgAbwBwACAAMgAwADIAMQAAAAEAOEJJTQQGAAAAAAAHAAIBAQABAQD/4RKRaHR0cDovL25zLmFkb2JlLmNvbS94YXAvMS4wLwA8P3hwYWNrZXQgYmVnaW49Iu+7vyIgaWQ9Ilc1TTBNcENlaGlIenJlU3pOVGN6a2M5ZCI/PiA8eDp4bXBtZXRhIHhtbG5zOng9ImFkb2JlOm5zOm1ldGEvIiB4OnhtcHRrPSJBZG9iZSBYTVAgQ29yZSA2LjAtYzAwMyA3OS4xNjQ1MjcsIDIwMjAvMTAvMTUtMTc6NDg6MzIgICAgICAgICI+IDxyZGY6UkRGIHhtbG5zOnJkZj0iaHR0cDovL3d3dy53My5vcmcvMTk5OS8wMi8yMi1yZGYtc3ludGF4LW5zIyI+IDxyZGY6RGVzY3JpcHRpb24gcmRmOmFib3V0PSIiIHhtbG5zOnhtcD0iaHR0cDovL25zLmFkb2JlLmNvbS94YXAvMS4wLyIgeG1sbnM6cGhvdG9zaG9wPSJodHRwOi8vbnMuYWRvYmUuY29tL3Bob3Rvc2hvcC8xLjAvIiB4bWxuczpkYz0iaHR0cDovL3B1cmwub3JnL2RjL2VsZW1lbnRzLzEuMS8iIHhtbG5zOnhtcE1NPSJodHRwOi8vbnMuYWRvYmUuY29tL3hhcC8xLjAvbW0vIiB4bWxuczpzdEV2dD0iaHR0cDovL25zLmFkb2JlLmNvbS94YXAvMS4wL3NUeXBlL1Jlc291cmNlRXZlbnQjIiB4bWxuczpzdFJlZj0iaHR0cDovL25zLmFkb2JlLmNvbS94YXAvMS4wL3NUeXBlL1Jlc291cmNlUmVmIyIgeG1wOkNyZWF0b3JUb29sPSJBZG9iZSBQaG90b3Nob3AgMjIuMSAoV2luZG93cykiIHhtcDpDcmVhdGVEYXRlPSIyMDI2LTA4LTI2VDE1OjM4OjU2KzEwOjAwIiB4bXA6TWV0YWRhdGFEYXRlPSIyMDI2LTA5LTIzVDE2OjM4OjU1KzEwOjAwIiB4bXA6TW9kaWZ5RGF0ZT0iMjAyNi0wOS0yM1QxNjozODo1NSsxMDowMCIgcGhvdG9zaG9wOkxlZ2FjeUlQVENEaWdlc3Q9IkU4RjE1Q0YzMkZDMTE4QTFBMjdCNjdBREM1NjRENUJBIiBwaG90b3Nob3A6Q29sb3JNb2RlPSIzIiBwaG90b3Nob3A6SUNDUHJvZmlsZT0iIiBkYzpmb3JtYXQ9ImltYWdlL2pwZWciIHhtcE1NOkluc3RhbmNlSUQ9InhtcC5paWQ6YTQxYjI2ZGQtODQ4Yi03ZDQwLWJjN2UtOWY1NjU3Mzc3ZTRmIiB4bXBNTTpEb2N1bWVudElEPSJhZG9iZTpkb2NpZDpwaG90b3Nob3A6ZTM1NjBjNTctN2ZmOC0yNDQ3LWJkOTEtNjhhOTNjNjQwYjIwIiB4bXBNTTpPcmlnaW5hbERvY3VtZW50SUQ9InhtcC5kaWQ6MDQyYzdkYzQtMDgwNi04NDQwLTk3YTgtOTU5MjBlNjE1YWY5Ij4gPHhtcE1NOkhpc3Rvcnk+IDxyZGY6U2VxPiA8cmRmOmxpIHN0RXZ0OmFjdGlvbj0iY3JlYXRlZCIgc3RFdnQ6aW5zdGFuY2VJRD0ieG1wLmlpZDowNDJjN2RjNC0wODA2LTg0NDAtOTdhOC05NTkyMGU2MTVhZjkiIHN0RXZ0OndoZW49IjIwMjYtMDgtMjZUMTU6Mzg6NTYrMTA6MDAiIHN0RXZ0OnNvZnR3YXJlQWdlbnQ9IkFkb2JlIFBob3Rvc2hvcCAyMi4xIChXaW5kb3dzKSIvPiA8cmRmOmxpIHN0RXZ0OmFjdGlvbj0ic2F2ZWQiIHN0RXZ0Omluc3RhbmNlSUQ9InhtcC5paWQ6MjkxNTc3MzctZGIxMS0xYzQ2LTgwNWYtZDgwNTk5OTJhMmE0IiBzdEV2dDp3aGVuPSIyMDI2LTA4LTI3VDE1OjAyOjU1KzEwOjAwIiBzdEV2dDpzb2Z0d2FyZUFnZW50PSJBZG9iZSBQaG90b3Nob3AgMjIuMSAoV2luZG93cykiIHN0RXZ0OmNoYW5nZWQ9Ii8iLz4gPHJkZjpsaSBzdEV2dDphY3Rpb249InNhdmVkIiBzdEV2dDppbnN0YW5jZUlEPSJ4bXAuaWlkOjQ2ZWIwYzkzLWEwY2EtMTk0My04YmY0LWE2OWEwZWUyNjQ4ZiIgc3RFdnQ6d2hlbj0iMjAyNi0wOS0xMVQxMDoyODozMSsxMDowMCIgc3RFdnQ6c29mdHdhcmVBZ2VudD0iQWRvYmUgUGhvdG9zaG9wIDIyLjEgKFdpbmRvd3MpIiBzdEV2dDpjaGFuZ2VkPSIvIi8+IDxyZGY6bGkgc3RFdnQ6YWN0aW9uPSJjb252ZXJ0ZWQiIHN0RXZ0OnBhcmFtZXRlcnM9ImZyb20gYXBwbGljYXRpb24vdm5kLmFkb2JlLnBob3Rvc2hvcCB0byBpbWFnZS9qcGVnIi8+IDxyZGY6bGkgc3RFdnQ6YWN0aW9uPSJkZXJpdmVkIiBzdEV2dDpwYXJhbWV0ZXJzPSJjb252ZXJ0ZWQgZnJvbSBhcHBsaWNhdGlvbi92bmQuYWRvYmUucGhvdG9zaG9wIHRvIGltYWdlL2pwZWciLz4gPHJkZjpsaSBzdEV2dDphY3Rpb249InNhdmVkIiBzdEV2dDppbnN0YW5jZUlEPSJ4bXAuaWlkOjM2ZDZjNzdkLTU1Y2ItYmU0NS05MTg2LTNjY2FiY2MwNTI4YSIgc3RFdnQ6d2hlbj0iMjAyNi0wOS0xMVQxMDoyODozMSsxMDowMCIgc3RFdnQ6c29mdHdhcmVBZ2VudD0iQWRvYmUgUGhvdG9zaG9wIDIyLjEgKFdpbmRvd3MpIiBzdEV2dDpjaGFuZ2VkPSIvIi8+IDxyZGY6bGkgc3RFdnQ6YWN0aW9uPSJzYXZlZCIgc3RFdnQ6aW5zdGFuY2VJRD0ieG1wLmlpZDphNDFiMjZkZC04NDhiLTdkNDAtYmM3ZS05ZjU2NTczNzdlNGYiIHN0RXZ0OndoZW49IjIwMjYtMDktMjNUMTY6Mzg6NTUrMTA6MDAiIHN0RXZ0OnNvZnR3YXJlQWdlbnQ9IkFkb2JlIFBob3Rvc2hvcCAyMi4xIChXaW5kb3dzKSIgc3RFdnQ6Y2hhbmdlZD0iLyIvPiA8L3JkZjpTZXE+IDwveG1wTU06SGlzdG9yeT4gPHhtcE1NOkRlcml2ZWRGcm9tIHN0UmVmOmluc3RhbmNlSUQ9InhtcC5paWQ6NDZlYjBjOTMtYTBjYS0xOTQzLThiZjQtYTY5YTBlZTI2NDhmIiBzdFJlZjpkb2N1bWVudElEPSJhZG9iZTpkb2NpZDpwaG90b3Nob3A6YTZmNWJjMTYtZTNmZS03MjRjLWExNzktMzdjMTk1NTczZTczIiBzdFJlZjpvcmlnaW5hbERvY3VtZW50SUQ9InhtcC5kaWQ6MDQyYzdkYzQtMDgwNi04NDQwLTk3YTgtOTU5MjBlNjE1YWY5Ii8+IDwvcmRmOkRlc2NyaXB0aW9uPiA8L3JkZjpSREY+IDwveDp4bXBtZXRhPiAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgIDw/eHBhY2tldCBlbmQ9InciPz7/7gAhQWRvYmUAZIAAAAABAwAQAwIDBgAAAAAAAAAAAAAAAP/bAIQACAYGBgYGCAYGCAwIBwgMDgoICAoOEA0NDg0NEBEMDAwMDAwRDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAEJCAgJCgkLCQkLDgsNCw4RDg4ODhERDAwMDAwREQwMDAwMDBEMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwM/8IAEQgB9AH0AwEiAAIRAQMRAf/EAPsAAQACAgMBAAAAAAAAAAAAAAAHCAUGAQIEAwEBAAIDAQEAAAAAAAAAAAAAAAQGAgUHAwEQAAAFAgUCBAYCAwEBAAAAAAIDBAUGAQcAECAwNkAWMxU1CFAREhM0FzEycIAhIiMRAAIBAgIEBgoLDQgDAQEAAAECAxEEEgUAITETIDAiMkIGQEFRUmJy0rN0NRBQYXGCoiMzUxSUgZGhsZJDY5PThKS0FcGywnODoyQ0cEQl0WQSAAIAAwIHCgsHAwQDAAAAAAECABEDEgQgMCExkbFyEEBBUXEiMpJzNGHBQlJigrITM7N0gaHRosLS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'


# Baked-in base64 copies of generic-info.png and multi-language.png --
# same reasoning as ICON_SOURCE_JPG_B64 above: guarantees these icons
# exist in the compiled EXE with no loose files to forget to ship.
GENERIC_INFO_PNG_B64 = 'iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAYAAACqaXHeAAAAAXNSR0IArs4c6QAAAARnQU1BAACxjwv8YQUAAAAJcEhZcwAADsMAAA7DAcdvqGQAAAU0SURBVHhe7VtdbFRFFD6PPvLoo4888ugbPNDd7u7dbcEghgSjUQhEQEIK2oS47Ha79+6WoiDpQ4MJyK9AVAwEJYYfE6MxGhJ5IPBAbCKRH9uytkJDH8Z8c3Olc+623Z+ZO7fQL/le9s7OnXNm5sz5mUu0iEVEg5X5VylR7KaOwh7JjPsTOd51hcGzjuIblOxbwbtYWFief0kK4rhnqLP0mF77ZJzWDT2iraeF5EffCypcVhk8e3O4Rq8fGKdk3zQ57gXZz/L8Ev6KeAKz7LiXKdX/RAqy67ygj38TdPD35rn/uqDei75CUqUpuWo6im/xV8YDWOJYxpjl3d/5g+cCtUusmrc/m6CMe4cSfZ18CHaQzL8iZxxLHMuYD9oE+38QtPbguFQ4FG8NjreXHG9CzjgfZBSEwqH4rPeltDmRAS/Lut/S5hMToUHZ4M5vnlKueoPS+Zf5UPUDL8lWb9MH55+GBmKTxauCuvaOUEd+GR+yPqDz3MBfcg/yAcSB1Z8Frd73N2Wqa/jQ2weMzap9D2jwl/CLW+KIuCJU/PHrrTrtmiROHxjIdGU9F6F1wNJ3D941KXwAbUpYs/+hnhNCGrzqba3L/lKNyz0DNdHD27dCTBa2a9uG0fGuUe9FvQZvLgWM3RedvH2rhGHE6dDyEZmrDNGWL/4Jddw2b4lDY1xyH1cu8bZtEkck/ISmAYvfPfgo1KFG9tyZKfqUOHQq3EYL4Z4jRmkKcG9teXi6CfuF+KFhwHrCxeQdLWSuHx5r/GiEtnRa/TgQp0LaHZ3fIGKvYM/wDp4Hbjg6SelyDxdZBULMqMLaqAlXOVV+yEV+BqSdUuVJI8kMhbMdgwZPgoC5gRol8ku56D6QbkLGhf9JOy0q4L1T05TsK3HRfSABiRwc/5N2WlQAvMOMd5OL7vv8SGQaX/6gRQWAyGIhwFOAJCPCSN7YCC0r4J3D/9LKwiZVAfgBD3hjI7SsgPfPCkqWBlQFoCKDogRvbISWFYBaBQo2CvADHvDGRmhZAfBz4O8oQNUFhQfe2AgtK8D7UVC6fJcrIEL/37ICUKpDvVJBqr+mL+c3Hy0rAEwUhaoALAksDd7QCC0rAL4OKs8KIg2CLCugblD0wp8CcAzgIPDGRmhZAYh3EPcoSBS208ZjU6HGRmhZATu+whYYUhWAayi4icEbG6FlBWw+MU2JwoeqAmQypPRirACk++tWkSM7CSwqoO4JECAyO2BRAXX3fwB538d7vlNi/vW7Oe4gRhITWFJA3RiAA3lz5M/5n7XSkgK2n52mtDvMRVaB3CAqKEYDIwsKgP+f8WqN3RcwvgosKGDb6SfkeAe4qLPDqC2IWAEN1wVnwmiNMGIFNFQTrIfIHCODRI4jWxlpbvYDwD3OVv6U3hPveCEQx17XwINwEaQZoJC4avBey1febXJep6dR5Co5WvvpaOgFceaGz2uUKfdyUVoHOnv3sIEbYwa44+vHlK2c5CK0D6faT+uGRmO9HTDzXdVzfOj6gIvIsAlxM4yYFOx5rct+NsAw4nSIyxGJow6TosXgNQockfATcKPEaNwwBzHrm45PynN+1msvpoFrNXAzMZCobAMCG/j2aXecMu6e1pwcncAAMBAMCCGnKUVAcNQuENUhsIndt4QYEOJtJB1gkHrO+Tk4LkgzxPZCP4hL/A8pzzQW0toGDJJTPiITkMjCIhWNfFzwlWi9u0jBMwiMyxq4rouiLfpp+rJznIAUNPLwSEYG3wljNlGhncn/vyMuH5E3VrR88bGIOfEfNzM3Xr0DPioAAAAASUVORK5CYII='
MULTI_LANGUAGE_PNG_B64 = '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'
# Arrow keys for the Basic Video Editor tool (artwork: images/cursor-*.png, 60x60 shown at 30x30).
CURSOR_UP_PNG_B64 = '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'
CURSOR_DOWN_PNG_B64 = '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'
CURSOR_LEFT_PNG_B64 = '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'
CURSOR_RIGHT_PNG_B64 = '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'
# Icons for the Basic Video Editor's Basics sliders (artwork: images/SLIDERS/Basics-Sliders.png, 48x48 shown at 20x20).
ICON_BRIGHTNESS_PNG_B64 = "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"
ICON_CONTRAST_PNG_B64 = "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"
ICON_SATURATION_PNG_B64 = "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"


class CTkToolTip:
    """Small hover tooltip -- a borderless Toplevel that tracks the cursor
    over `widget` and shows a single line of `text` after a short delay."""

    def __init__(self, widget, text, delay_ms=400):
        self.widget = widget
        self.text = text
        self.delay_ms = delay_ms
        self._after_id = None
        self._tip_window = None
        widget.bind("<Enter>", self._schedule, add="+")
        widget.bind("<Leave>", self._hide, add="+")
        widget.bind("<ButtonPress>", self._hide, add="+")

    def _schedule(self, _event=None):
        self._cancel()
        self._after_id = self.widget.after(self.delay_ms, self._show)

    def _cancel(self):
        if self._after_id is not None:
            try:
                self.widget.after_cancel(self._after_id)
            except Exception:
                pass
            self._after_id = None

    def _show(self):
        if self._tip_window is not None or not self.text:
            return
        x = self.widget.winfo_rootx() + self.widget.winfo_width() // 2
        widget_top = self.widget.winfo_rooty()

        tw = tk.Toplevel(self.widget)
        tw.wm_overrideredirect(True)
        try:
            tw.attributes("-topmost", True)
        except Exception:
            pass

        label = tk.Label(
            tw, text=self.text, justify="left",
            background=TIP_BG, foreground=TIP_TEXT,
            relief="flat", borderwidth=0, highlightthickness=1,
            highlightbackground=TIP_BORDER, highlightcolor=TIP_BORDER,
            font=(UI_FONT, 9), padx=8, pady=4,
        )
        label.pack()

        tw.update_idletasks()
        x -= tw.winfo_width() // 2
        # Positioned above the widget (rather than below) so the cursor,
        # which sits over the widget to trigger the hover, doesn't obscure it.
        y = widget_top - tw.winfo_height() - 6
        tw.wm_geometry(f"+{max(0, x)}+{max(0, y)}")
        self._tip_window = tw

    def _hide(self, _event=None):
        self._cancel()
        if self._tip_window is not None:
            self._tip_window.destroy()
            self._tip_window = None


class FFmpegToolkit(ctk.CTk, *((TkinterDnD.DnDWrapper,) if TkinterDnD else ())):
    def __init__(self):
        # Linux taskbars label the window by its WM_CLASS, which Tk otherwise
        # sets to "Tk". Tk turns this into "Ffmpeg-toolkit", which the desktop
        # matches to install.sh's ffmpeg-toolkit.desktop for the name and icon.
        super().__init__(className="ffmpeg-toolkit")
        self._dnd_ok = False
        if TkinterDnD is not None:
            try:
                TkinterDnD._require(self)  # loads tkdnd into this window's Tcl
                self._dnd_ok = True
            except Exception:
                pass  # no drops, everything else as normal

        self.title(f"FFmpeg Toolkit - (ver: {APP_VERSION} - build: {BUILD_DATE})")

        # The .exe carries its own copy of the icon (build.bat bundles it with
        # --add-data), unpacked to sys._MEIPASS; a loose app_icon.ico next to
        # the .exe is still used if the bundled one is missing.
        if getattr(sys, "frozen", False):
            icon_path = pathlib.Path(getattr(sys, "_MEIPASS", "")) / "app_icon.ico"
            if not icon_path.exists():
                icon_path = pathlib.Path(sys.executable).parent / "app_icon.ico"
        else:
            icon_path = pathlib.Path(__file__).parent / "app_icon.ico"
        if sys.platform == "win32":
            if icon_path.exists():
                self._use_icon_for_all_windows(str(icon_path))
        else:
            # Tk on Linux/macOS can't read .ico files (iconbitmap raises), so
            # use the built-in logo image as the window icon instead.
            try:
                logo = PilImage.open(io.BytesIO(base64.b64decode(ICON_SOURCE_JPG_B64)))
                self._window_icon = ImageTk.PhotoImage(logo.resize((128, 128)))
                self.iconphoto(True, self._window_icon)
            except Exception:
                pass

        # Big enough for the Basic Video Editor (preview, crop keys and colour
        # sliders side by side) and a few lines of log, but never taller than the
        # screen (allowing for the taskbar and title bar, and for display
        # scaling, which CTk applies on top).
        scaling = ctk.ScalingTracker.get_window_scaling(self) or 1.0
        screen_w = int(self.winfo_screenwidth() / scaling)
        screen_h = int(self.winfo_screenheight() / scaling)
        width, height = min(1400, screen_w - 40), max(600, min(880, screen_h - 100))
        # Centred, and kept above the taskbar (about 50 px) with room for the
        # title bar (about 30 px) -- a tall window left where the system puts
        # it can open partly hidden behind the taskbar.
        x = max(0, (screen_w - width) // 2)
        y = max(0, (screen_h - 50 - (height + 30)) // 2)
        self.geometry(f"{width}x{height}+{x}+{y}")
        # The Basic Video Editor's preview, key pad and colour sliders need about 1320.
        self.minsize(min(1320, screen_w - 40), 600)

        # The dashboard theme is applied before this window is created (see __main__).

        if getattr(sys, "frozen", False):
            self._app_dir = os.path.dirname(sys.executable)
        else:
            self._app_dir = os.path.dirname(os.path.abspath(__file__))
        self._settings_path = os.path.join(self._app_dir, "FFT-settings.json")

        self._info_icon_pil = None
        self._info_icon_image = None
        self._info_icon_image_lg = None
        self._inline_icon_refs = []
        try:
            info_pil = PilImage.open(io.BytesIO(base64.b64decode(GENERIC_INFO_PNG_B64)))
            self._info_icon_pil = info_pil
            self._info_icon_image = ctk.CTkImage(
                light_image=info_pil, dark_image=info_pil, size=(20, 20)
            )
            self._info_icon_image_lg = ctk.CTkImage(
                light_image=info_pil, dark_image=info_pil, size=(40, 40)
            )
        except Exception:
            self._info_icon_pil = None
            self._info_icon_image = None
            self._info_icon_image_lg = None

        self._multi_lang_icon_image = None
        try:
            multi_lang_pil = PilImage.open(io.BytesIO(base64.b64decode(MULTI_LANGUAGE_PNG_B64)))
            icon_h = 28
            icon_w = round(multi_lang_pil.width * icon_h / multi_lang_pil.height)
            self._multi_lang_icon_image = ctk.CTkImage(
                light_image=multi_lang_pil, dark_image=multi_lang_pil, size=(icon_w, icon_h)
            )
        except Exception:
            self._multi_lang_icon_image = None

        self._app_logo_image = None
        try:
            logo_pil = PilImage.open(io.BytesIO(base64.b64decode(ICON_SOURCE_JPG_B64)))
            self._app_logo_image = ctk.CTkImage(
                light_image=logo_pil, dark_image=logo_pil, size=(110, 110)
            )
        except Exception:
            self._app_logo_image = None

        self._settings = self._load_settings()

        # Shared by the splash-screen checkbox and the Settings tab checkbox,
        # so both always agree; either one saves the choice immediately.
        self._show_splash_var = ctk.BooleanVar(value=self._settings.get("show_splash", True))

        def _save_show_splash(*_args):
            self._settings["show_splash"] = self._show_splash_var.get()
            self._save_settings()

        self._show_splash_var.trace_add("write", _save_show_splash)

        self._ffmpeg_path = self._resolve_ffmpeg_path()
        self._ffprobe_path = self._resolve_ffprobe_path()
        self._ffplay_path = self._resolve_ffplay_path()
        self._active_process = None
        self._temp_covers = set()  # cover pictures copied out for MKV saves (removed at close)
        self._trim_play_process = None
        self._trim_play_window_title = None
        self._trim_play_hwnd = None
        self._abort_event = threading.Event()
        # Worker threads must never touch Tk widgets directly (on Linux/X11
        # that crashes the app). They queue callables here instead, and
        # _pump_ui_queue runs them on the main thread.
        self._ui_queue = queue.Queue()
        self._operation_running = False
        self._scopes = None          # the Scopes window's widgets, while it's open
        self._scope_job = None
        self._scope_source = None    # (PIL image, name) the Scopes measure
        self._scope_anchor = None    # the preview the Scopes window opens over
        self._scopes_var = None      # Basic Video Editor's "Show scopes" tick box
        self._gpu_codecs = None      # the NVIDIA GPU Codec choices that work here (None = not checked yet)
        self._codec_menus = []       # (menu, variable) for every H.264/H.265 Codec menu
        self._old_ffmpeg_warning_shown = False
        self._last_run_suspected_old_ffmpeg = False

        self._build_ui()
        self.protocol("WM_DELETE_WINDOW", self._on_app_close)
        self._pump_job = self.after(30, self._pump_ui_queue)
        self._detect_gpu()

    # NVIDIA GPU encoding (NVENC): about 3x faster than the CPU, but bigger
    # files at the same quality. Offered only when _detect_gpu finds it works.
    _GPU_H264, _GPU_H265 = "H.264 (NVIDIA GPU)", "H.265 (NVIDIA GPU)"
    _GPU_ENCODERS = {_GPU_H264: "h264_nvenc", _GPU_H265: "hevc_nvenc"}
    _NVENC_PRESETS = {"ultrafast": "p1", "superfast": "p1", "veryfast": "p2", "faster": "p3",
                      "fast": "p4", "medium": "p5", "slow": "p6", "slower": "p7", "veryslow": "p7"}
    _CODECS = ("H.264", "H.265", _GPU_H264, _GPU_H265)

    def _detect_gpu(self):
        """Checks in the background whether this PC can encode on an NVIDIA
        GPU (NVENC), with a tiny test encode for each encoder. The GPU Codec
        choices only appear when it works."""
        ffmpeg = self._ffmpeg_path

        def worker():
            found = set()
            if ffmpeg and os.path.isfile(ffmpeg):
                for codec, encoder in self._GPU_ENCODERS.items():
                    try:
                        result = subprocess.run(
                            [ffmpeg, "-hide_banner", "-v", "error", "-f", "lavfi",
                             "-i", "color=black:s=256x256:d=0.2", "-c:v", encoder, "-f", "null", "-"],
                            capture_output=True, timeout=20, **SUBPROCESS_WINDOW_KWARGS)
                        if result.returncode == 0:
                            found.add(codec)
                    except (OSError, subprocess.SubprocessError):
                        pass
            self._run_on_main(lambda: self._gpu_detected(found))

        threading.Thread(target=worker, daemon=True).start()

    def _codec_choices(self):
        gpu = self._gpu_codecs or ()
        return [c for c in self._CODECS if c not in self._GPU_ENCODERS or c in gpu]

    def _gpu_detected(self, found):
        self._gpu_codecs = found
        for menu, variable in self._codec_menus:
            try:
                menu.configure(values=self._codec_choices())
            except tk.TclError:
                continue
            if variable.get() in self._GPU_ENCODERS and variable.get() not in found:
                # Another FFmpeg without GPU encoding: the same format on the CPU.
                variable.set("H.265" if variable.get() == self._GPU_H265 else "H.264")

    def _codec_menu(self, parent, variable, width):
        """An H.264 / H.265 Codec menu; the NVIDIA GPU choices are added by
        _gpu_detected, if this PC has them."""
        menu = ctk.CTkOptionMenu(parent, variable=variable, values=self._codec_choices(), width=width)
        self._codec_menus.append((menu, variable))
        CTkToolTip(menu, "H.264 plays everywhere; H.265 makes smaller files. The NVIDIA GPU choices "
                         "(shown only when this PC has a GPU FFmpeg can use) are about 3x faster, "
                         "but make bigger files at the same quality.")
        return menu

    @classmethod
    def _is_h264(cls, choice):
        return choice in ("H.264", cls._GPU_H264)

    def _video_encoder_args(self, choice, crf, preset):
        """-c:v and its quality settings for a Codec choice. A GPU choice this
        PC can't use falls back to the CPU encoder for the same format."""
        gpu = self._gpu_codecs or ()
        if choice in self._GPU_ENCODERS and choice in gpu:
            # Constant quality on the GPU: -cq plays the part of CRF.
            return ["-c:v", self._GPU_ENCODERS[choice], "-rc", "vbr", "-cq", str(crf), "-b:v", "0",
                    "-preset", self._NVENC_PRESETS.get(preset, "p5")]
        encoder = "libx264" if self._is_h264(choice) else "libx265"
        return ["-c:v", encoder, "-crf", str(crf), "-preset", preset]

    def _use_icon_for_all_windows(self, ico_path):
        """Windows: give the main window AND every pop-up the app icon.
        default= covers plain Tk windows; CTkToplevel swaps in CustomTkinter's
        own icon 200 ms after it opens, so that step is redirected to ours.
        (Linux needs none of this: iconphoto(True, ...) covers every window.)"""
        self.iconbitmap(ico_path)
        try:
            self.iconbitmap(default=ico_path)
        except tk.TclError:
            pass

        def set_app_icon(toplevel):
            try:
                toplevel.iconbitmap(ico_path)
            except Exception:
                pass

        ctk.CTkToplevel._windows_set_titlebar_icon = set_app_icon

    def _run_on_main(self, fn):
        """Thread-safe way to run fn on the Tk main thread."""
        self._ui_queue.put(fn)

    def _pump_ui_queue(self):
        # Cap the work per tick so a flood of ffmpeg output can't freeze the UI.
        for _ in range(500):
            try:
                fn = self._ui_queue.get_nowait()
            except queue.Empty:
                break
            try:
                fn()
            except Exception as exc:
                print(f"UI callback error: {exc}", file=sys.stderr)
        self._pump_job = self.after(30, self._pump_ui_queue)

    def _on_app_close(self):
        """Closing (the window's X or File > Exit) asks first while a job is
        still running, since closing stops it and leaves its file incomplete."""
        if self._operation_running:
            title = "Close FFmpeg Toolkit?"
            self._center_next_messagebox(title)
            if not messagebox.askyesno(
                    title, "A job is still running.\n\nClosing now stops it, and the file it is "
                           "making will be incomplete.\n\nClose anyway?", icon="warning", parent=self):
                return
            self._abort_event.set()
            process = self._active_process
            if process is not None and process.poll() is None:
                try:
                    process.kill()
                    process.wait(timeout=5)
                except Exception:
                    pass
        self._stop_trim_playback()
        self._close_scopes()
        for path in list(getattr(self, "_temp_covers", ())):
            try:
                os.remove(path)
            except OSError:
                pass
        try:
            self.after_cancel(self._pump_job)
        except (AttributeError, tk.TclError):
            pass
        self.destroy()

    def _stop_trim_playback(self):
        """Terminate any ffplay range-preview process that is still running."""
        process = self._trim_play_process
        self._trim_play_process = None
        self._trim_play_window_title = None
        self._trim_play_hwnd = None
        if process and process.poll() is None:
            try:
                process.terminate()
            except Exception:
                pass

            def wait_and_kill():
                try:
                    process.wait(timeout=2)
                except Exception:
                    try:
                        process.kill()
                    except Exception:
                        pass

            threading.Thread(target=wait_and_kill, daemon=True).start()

    # The preview helpers below take a window handle: an HWND on Windows, an X
    # window id on Linux (see X11Windows). Elsewhere they do nothing.

    def _find_ffplay_hwnd(self, window_title, pid=None, deep=True):
        if sys.platform.startswith("linux"):
            return X11.find_window(window_title, pid, deep)
        if not window_title:
            return None
        if sys.platform != "win32":
            return None
        try:
            import ctypes

            user32 = ctypes.windll.user32
            hwnd = user32.FindWindowW(None, window_title)
            if hwnd:
                return hwnd
            found = []

            @ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_int, ctypes.c_int)
            def enum_handler(candidate, _lparam):
                length = user32.GetWindowTextLengthW(candidate)
                if length > 0:
                    buf = ctypes.create_unicode_buffer(length + 1)
                    user32.GetWindowTextW(candidate, buf, length + 1)
                    if buf.value.startswith(window_title):
                        found.append(candidate)
                return True

            user32.EnumWindows(enum_handler, 0)
            return found[0] if found else None
        except Exception:
            return None

    def _prepare_embed(self, hwnd, host_id=None, width=0, height=0):
        """Groundwork before embedding; run from a worker thread. On Linux,
        a window caught while still hidden goes straight into the host frame;
        one already on screen must first be let go by the window manager."""
        if sys.platform.startswith("linux") and hwnd:
            if host_id and X11.claim_hidden(hwnd, host_id, width, height):
                return
            X11.release_from_wm(hwnd)

    def _embed_external_window(self, hwnd, container):
        """Reparent an external top-level window (ffplay's SDL window) into a
        Tk widget so it renders inside our own preview area."""
        if sys.platform.startswith("linux"):
            try:
                return X11.embed(
                    hwnd, container.winfo_id(),
                    container.winfo_width(), container.winfo_height(),
                )
            except Exception:
                return False
        if sys.platform != "win32":
            return False
        try:
            import ctypes

            user32 = ctypes.windll.user32
            GWL_STYLE = -16
            WS_CHILD = 0x40000000
            WS_POPUP = 0x80000000
            WS_CAPTION = 0x00C00000
            WS_THICKFRAME = 0x00040000
            WS_BORDER = 0x00800000
            WS_DLGFRAME = 0x00400000
            SWP_FRAMECHANGED = 0x0020
            SWP_NOZORDER = 0x0004
            SWP_SHOWWINDOW = 0x0040

            style = user32.GetWindowLongW(hwnd, GWL_STYLE)
            style &= ~(WS_POPUP | WS_CAPTION | WS_THICKFRAME | WS_BORDER | WS_DLGFRAME)
            style |= WS_CHILD
            user32.SetWindowLongW(hwnd, GWL_STYLE, style)

            container_hwnd = container.winfo_id()
            user32.SetParent(hwnd, container_hwnd)

            width = max(container.winfo_width(), 1)
            height = max(container.winfo_height(), 1)
            user32.SetWindowPos(
                hwnd, 0, 0, 0, width, height,
                SWP_FRAMECHANGED | SWP_NOZORDER | SWP_SHOWWINDOW,
            )
            return True
        except Exception:
            return False

    def _move_embedded_window(self, hwnd, width, height):
        """Fit an embedded preview window to its host frame."""
        if not hwnd:
            return
        if sys.platform.startswith("linux"):
            X11.move_resize(hwnd, 0, 0, width, height)
        elif sys.platform == "win32":
            try:
                import ctypes
                ctypes.windll.user32.MoveWindow(hwnd, 0, 0, width, height, True)
            except Exception:
                pass

    def _bring_ffplay_to_front(self, window_title, attempts=10):
        """Show a preview window that couldn't be embedded. ffplay starts it
        off-screen (see start_playback), so it is moved into view as well."""
        if sys.platform != "win32" and not sys.platform.startswith("linux"):
            return

        def worker():
            for _ in range(attempts):
                hwnd = self._find_ffplay_hwnd(window_title)
                if hwnd:
                    if sys.platform.startswith("linux"):
                        X11.move_resize(hwnd, 100, 100, 960, 600)
                        X11.raise_window(hwnd)
                        return
                    try:
                        import ctypes

                        user32 = ctypes.windll.user32
                        SW_RESTORE = 9
                        SWP_NOSIZE = 0x0001
                        SWP_NOZORDER = 0x0004
                        user32.ShowWindow(hwnd, SW_RESTORE)
                        user32.SetWindowPos(hwnd, 0, 100, 100, 0, 0, SWP_NOSIZE | SWP_NOZORDER)
                        user32.SetForegroundWindow(hwnd)
                    except Exception:
                        pass
                    return
                time.sleep(0.2)

        threading.Thread(target=worker, daemon=True).start()

    def _send_ffplay_pause_toggle(self, hwnd):
        """Best-effort: send a Spacebar keypress to the ffplay preview window
        to toggle play/pause; returns False if it can't be done.
        Takes the hwnd directly rather than searching by title, because once
        a window is embedded (reparented as a child) it's no longer a
        top-level window and FindWindow/EnumWindows can no longer see it."""
        return self._send_ffplay_key(hwnd, 0x20)  # VK_SPACE

    def _send_ffplay_key(self, hwnd, vk_code):
        """Send a key press to the given window. Takes a Windows virtual-key
        code; on Linux it's turned into the matching X keysym."""
        if not hwnd:
            return False
        if sys.platform.startswith("linux"):
            # Letters: VK 'M' (0x4D) -> XK_m (0x6d). Space is 0x20 in both.
            keysym = vk_code + 0x20 if 0x41 <= vk_code <= 0x5A else vk_code
            return X11.send_key(hwnd, keysym)
        if sys.platform != "win32":
            return False
        try:
            import ctypes

            user32 = ctypes.windll.user32
            WM_KEYDOWN = 0x0100
            WM_KEYUP = 0x0101
            MAPVK_VK_TO_VSC = 0
            scan_code = user32.MapVirtualKeyW(vk_code, MAPVK_VK_TO_VSC)
            lparam_down = 1 | (scan_code << 16)
            lparam_up = 1 | (scan_code << 16) | (1 << 30) | (1 << 31)
            user32.PostMessageW(hwnd, WM_KEYDOWN, vk_code, lparam_down)
            user32.PostMessageW(hwnd, WM_KEYUP, vk_code, lparam_up)
            return True
        except Exception:
            return False

    def _unembed_window(self, hwnd):
        """Reverse of _embed_external_window: restore the window as a normal,
        bordered top-level window and bring it to the front."""
        if not hwnd:
            return False
        if sys.platform.startswith("linux"):
            return X11.unembed(hwnd)
        if sys.platform != "win32":
            return False
        try:
            import ctypes

            user32 = ctypes.windll.user32
            GWL_STYLE = -16
            WS_CHILD = 0x40000000
            WS_POPUP = 0x80000000
            WS_CAPTION = 0x00C00000
            WS_THICKFRAME = 0x00040000
            WS_SYSMENU = 0x00080000
            WS_MINIMIZEBOX = 0x00020000
            WS_MAXIMIZEBOX = 0x00010000
            SWP_FRAMECHANGED = 0x0020
            SWP_NOZORDER = 0x0004
            SWP_SHOWWINDOW = 0x0040
            SW_RESTORE = 9

            style = user32.GetWindowLongW(hwnd, GWL_STYLE)
            style &= ~WS_CHILD
            style |= (
                WS_POPUP | WS_CAPTION | WS_THICKFRAME
                | WS_SYSMENU | WS_MINIMIZEBOX | WS_MAXIMIZEBOX
            )
            user32.SetWindowLongW(hwnd, GWL_STYLE, style)
            user32.SetParent(hwnd, None)
            user32.SetWindowPos(
                hwnd, 0, 100, 100, 960, 600,
                SWP_FRAMECHANGED | SWP_NOZORDER | SWP_SHOWWINDOW,
            )
            user32.ShowWindow(hwnd, SW_RESTORE)
            user32.SetForegroundWindow(hwnd)
            return True
        except Exception:
            return False

    def _resolve_ffmpeg_path(self):
        self._pending_ffmpeg_confirm = None
        same_folder = os.path.join(self._app_dir, FFMPEG_BINARY_NAME)
        if os.path.isfile(same_folder):
            if self._settings.get("ffmpeg_path") != same_folder:
                self._settings["ffmpeg_path"] = same_folder
                self._save_settings()
            return same_folder

        saved_path = self._settings.get("ffmpeg_path", "")
        if saved_path and os.path.isfile(saved_path):
            return saved_path

        on_path = shutil.which("ffmpeg")
        if on_path:
            declined = self._settings.get("ffmpeg_declined_paths", [])
            if on_path not in declined:
                self._pending_ffmpeg_confirm = on_path
            return on_path

        return None

    def _resolve_ffprobe_path(self):
        candidates = [os.path.join(self._app_dir, FFPROBE_BINARY_NAME)]
        if self._ffmpeg_path:
            candidates.append(os.path.join(os.path.dirname(self._ffmpeg_path), FFPROBE_BINARY_NAME))
        saved_path = self._settings.get("ffprobe_path", "")
        if saved_path:
            candidates.append(saved_path)
        for candidate in candidates:
            if os.path.isfile(candidate):
                return candidate
        return shutil.which("ffprobe")

    def _resolve_ffplay_path(self):
        candidates = [os.path.join(self._app_dir, FFPLAY_BINARY_NAME)]
        if self._ffmpeg_path:
            candidates.append(os.path.join(os.path.dirname(self._ffmpeg_path), FFPLAY_BINARY_NAME))
        saved_path = self._settings.get("ffplay_path", "")
        if saved_path:
            candidates.append(saved_path)
        for candidate in candidates:
            if os.path.isfile(candidate):
                return candidate
        return shutil.which("ffplay")

    def _get_ffmpeg_version(self, path):
        try:
            result = subprocess.run(
                [path, "-version"],
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                universal_newlines=True,
                errors="replace", timeout=5,
                **SUBPROCESS_WINDOW_KWARGS
            )
            first_line = result.stdout.splitlines()[0] if result.stdout else ""
            match = re.search(r"ffmpeg version (\S+)", first_line)
            return match.group(1) if match else "unknown"
        except Exception:
            return "unknown"

    def _maybe_prompt_alt_ffmpeg(self):
        path = getattr(self, "_pending_ffmpeg_confirm", None)
        if not path:
            self._check_ffmpeg_version_and_warn()
            return
        self._pending_ffmpeg_confirm = None

        version = self._get_ffmpeg_version(path)
        message = (
            "Local copy not found.\n\n"
            f"Alternate copy found at:\n{path}\n\n"
            f"Version: {version}\n\n"
            "Do you wish to set & employ this alternate copy?"
        )
        accepted = messagebox.askyesno("FFmpeg Not Found Locally", message)

        declined = self._settings.get("ffmpeg_declined_paths", [])
        if accepted:
            self._settings["ffmpeg_path"] = path
            if path in declined:
                declined.remove(path)
                self._settings["ffmpeg_declined_paths"] = declined
        else:
            if path not in declined:
                declined.append(path)
                self._settings["ffmpeg_declined_paths"] = declined
        self._save_settings()

        self._set_ffmpeg_status(True)
        self._refresh_settings_ffmpeg_display()
        self._check_ffmpeg_version_and_warn()

    def _check_ffmpeg_version_and_warn(self):
        if not self._ffmpeg_path or not os.path.isfile(self._ffmpeg_path):
            return
        version_str = self._get_ffmpeg_version(self._ffmpeg_path)
        match = re.match(r"(\d+)\.(\d+)", version_str)
        if not match:
            return
        if int(match.group(1)) < MIN_RECOMMENDED_FFMPEG_MAJOR:
            self._show_old_ffmpeg_warning(f"Detected version: {version_str}")

    def _show_old_ffmpeg_warning(self, detail=None):
        if self._old_ffmpeg_warning_shown:
            return
        self._old_ffmpeg_warning_shown = True

        dialog = ctk.CTkToplevel(self)
        dialog.title("Old FFmpeg Version Detected")
        dialog.resizable(False, False)

        ctk.CTkLabel(dialog, text="\u26A0\uFE0F", font=ctk.CTkFont(size=32)).pack(pady=(20, 5))
        ctk.CTkLabel(
            dialog,
            text=(
                "It seems you're running an old version of FFmpeg, which is "
                "incompatible with some operations in the Toolkit."
            ),
            wraplength=380, justify="center",
        ).pack(padx=25, pady=(0, 8))

        if detail:
            ctk.CTkLabel(
                dialog, text=detail, wraplength=380, justify="center",
                font=ctk.CTkFont(size=11), text_color=MUTED,
            ).pack(padx=25, pady=(0, 10))

        ctk.CTkButton(
            dialog, text="Download the latest FFmpeg (ffmpeg.org)",
            command=lambda: webbrowser.open("https://www.ffmpeg.org")
        ).pack(padx=25, pady=(5, 5), fill="x")

        ctk.CTkButton(
            dialog, text="Dismiss", fg_color="transparent", border_width=1,
            command=dialog.destroy
        ).pack(padx=25, pady=(0, 20), fill="x")

        dialog.transient(self)
        dialog.after(10, lambda: self._bring_to_front(dialog))
        dialog.grab_set()

    def _refresh_settings_ffmpeg_display(self):
        entry = getattr(self, "_settings_ffmpeg_entry", None)
        status_label = getattr(self, "_settings_ffmpeg_status_label", None)
        if entry is None or status_label is None:
            return

        entry.delete(0, "end")
        if self._settings.get("ffmpeg_path"):
            entry.insert(0, self._settings["ffmpeg_path"])

        resolved = self._ffmpeg_path if (self._ffmpeg_path and os.path.isfile(self._ffmpeg_path)) else None
        status_label.configure(
            text=(f"Currently using: {resolved}" if resolved
                  else "Not found -- checked app folder, then system PATH, then this setting."),
            text_color=MUTED if resolved else AMBER,
        )

    def _set_ffmpeg_status(self, found):
        self._ffmpeg_ok = found
        if found:
            self._status_dot.configure(text_color=GREEN)
            self._status_label.configure(text="ffmpeg found")
        else:
            self._status_label.configure(text="ffmpeg not found -- set it in Settings")
            self._blink_status_dot()
        self._set_sidebar_enabled(found)

    def _set_ffprobe_status(self, found):
        if found:
            self._ffprobe_status_dot.configure(text_color=GREEN)
            self._ffprobe_status_label.configure(text="ffprobe found")
        else:
            self._ffprobe_status_dot.configure(text_color=AMBER)
            self._ffprobe_status_label.configure(text="ffprobe not found")

    def _set_sidebar_enabled(self, enabled):
        if not hasattr(self, "_nav_buttons"):
            return
        for name, btn in self._nav_buttons.items():
            if name == "Settings":
                continue
            btn.configure(state="normal" if enabled else "disabled")

    def _set_operation_running(self, running):
        self._operation_running = running
        for button in getattr(self, "_files_buttons", ()):
            button.configure(state="disabled" if running else "normal")
        if running:
            for btn in self._nav_buttons.values():
                btn.configure(state="disabled")
        else:
            self._set_sidebar_enabled(getattr(self, "_ffmpeg_ok", False))
            self._close_abort_popup()

    def _show_abort_popup(self):
        if getattr(self, "_abort_popup", None) is not None:
            return

        try:
            popup = ctk.CTkToplevel(self)
            popup.title("Please Wait")
            popup.geometry("320x140")
            popup.resizable(False, False)

            self.update_idletasks()
            parent_x = self.winfo_x()
            parent_y = self.winfo_y()
            parent_w = self.winfo_width()
            parent_h = self.winfo_height()
            pos_x = parent_x + (parent_w - 320) // 2
            pos_y = parent_y + (parent_h - 140) // 2
            popup.geometry(f"320x140+{max(0, pos_x)}+{max(0, pos_y)}")

            popup.transient(self)
            popup.protocol("WM_DELETE_WINDOW", lambda: None)

            # On Linux, grab_set() fails on a window that isn't mapped yet,
            # which used to leave this popup orphaned. Grab once it's visible.
            def safe_grab():
                try:
                    if popup.winfo_exists():
                        popup.grab_set()
                except tk.TclError:
                    pass
            popup.after(100, safe_grab)

            lbl = ctk.CTkLabel(
                popup,
                text="Aborting operation...\nPlease wait.",
                font=ctk.CTkFont(size=14, weight="bold"),
                text_color="#ffffff",
            )
            lbl.pack(pady=(20, 10))

            progress = ctk.CTkProgressBar(popup, mode="indeterminate", width=240)
            progress.pack(pady=(0, 15))
            progress.start()

            self._abort_popup = popup
            self.update_idletasks()
        except Exception:
            self._abort_popup = None

    def _close_abort_popup(self):
        popup = getattr(self, "_abort_popup", None)
        if popup is not None:
            try:
                popup.grab_release()
                popup.destroy()
            except Exception:
                pass
            self._abort_popup = None

    def _abort_current_operation(self):
        if not self._operation_running:
            return

        self._abort_event.set()
        self._show_abort_popup()

        def kill_worker():
            process = self._active_process
            if process is not None and process.poll() is None:
                try:
                    if sys.platform == "win32":
                        subprocess.run(
                            ["taskkill", "/f", "/t", "/pid", str(process.pid)],
                            stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL,
                            check=False,
                            **SUBPROCESS_WINDOW_KWARGS
                        )
                    else:
                        process.terminate()
                        try:
                            process.wait(timeout=2)
                        except subprocess.TimeoutExpired:
                            process.kill()
                except Exception:
                    try:
                        process.kill()
                    except Exception:
                        pass

            start_time = time.time()
            while self._operation_running and (time.time() - start_time < 5.0):
                time.sleep(0.05)

            self._run_on_main(self._close_abort_popup)

        threading.Thread(target=kill_worker, daemon=True).start()

    def _blink_status_dot(self):
        if getattr(self, "_ffmpeg_ok", False):
            return
        self._blink_on = not getattr(self, "_blink_on", False)
        self._status_dot.configure(text_color=RED if self._blink_on else "#4a1a28")
        self.after(600, self._blink_status_dot)

    def _load_settings(self):
        defaults = {
            "default_output_folder": "",
            "remember_last_folder": True,
            "show_scopes": False,
            "last_input_folder": "",
            "ffmpeg_path": "",
            "ffprobe_path": "",
            "ffmpeg_declined_paths": [],
            "keep_pc_quick": True,  # 11.5: low priority and the thread cap while FFmpeg works
        }
        if os.path.isfile(self._settings_path):
            try:
                with open(self._settings_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                defaults.update(data)
            except Exception:
                pass
        return defaults

    def _save_settings(self):
        try:
            with open(self._settings_path, "w", encoding="utf-8") as f:
                json.dump(self._settings, f, indent=2)
        except Exception:
            pass

    def _get_output_dir(self, input_path):
        if self._settings.get("default_output_folder") and os.path.isdir(
            self._settings["default_output_folder"]
        ):
            return self._settings["default_output_folder"]
        return os.path.dirname(input_path)

    def _get_initial_dir(self):
        if self._settings.get("remember_last_folder") and self._settings.get(
            "last_input_folder"
        ):
            folder = self._settings["last_input_folder"]
            if os.path.isdir(folder):
                return folder
        return ""

    def _remember_folder(self, path):
        if self._settings.get("remember_last_folder") and path:
            self._settings["last_input_folder"] = os.path.dirname(path)
            self._save_settings()

    def _dark_menu(self):
        """A drop-down / right-click menu in the dashboard colours."""
        return Menu(
            self, tearoff=0, bg=CARD_2, fg=TEXT, activebackground=SELECTED,
            activeforeground="#ffffff", disabledforeground=DISABLED,
            borderwidth=1, relief="flat", activeborderwidth=0,
            font=(UI_FONT or "TkMenuFont", 10),
        )

    def _build_menu_bar(self):
        # Windows draws the native menu bar itself, always light, so the menu
        # bar is a strip of buttons that open dark drop-down menus instead.
        strip = self._menu_strip

        def add_menu(label, menu, key):
            btn = ctk.CTkButton(
                strip, text=label, width=10, height=26, corner_radius=6,
                fg_color="transparent", hover_color=CARD_2, border_width=0,
                text_color=TEXT, font=ctk.CTkFont(size=13),
            )
            btn.pack(side="left", padx=(0, 2))

            def reset_highlight(_event=None):
                try:
                    btn.configure(fg_color="transparent")
                except tk.TclError:
                    pass  # the window was closed while the menu was open

            # On Linux tk_popup returns while the menu is still open, so the
            # highlight is cleared when the menu actually disappears.
            menu.bind("<Unmap>", reset_highlight, add="+")

            def open_menu(_event=None):
                btn.configure(fg_color=CARD_2)
                try:
                    menu.tk_popup(btn.winfo_rootx(), btn.winfo_rooty() + btn.winfo_height() + 2)
                    menu.grab_release()
                except tk.TclError:
                    pass  # the window was closed while the menu was open
                if sys.platform == "win32":
                    reset_highlight()
                return "break"

            btn.configure(command=open_menu)
            self.bind_all(f"<Alt-{key}>", open_menu)
            self.bind_all(f"<Alt-{key.upper()}>", open_menu)

        file_menu = self._dark_menu()
        # Close after the menu has finished closing, not from inside it.
        file_menu.add_command(label="Exit", command=lambda: self.after(10, self._on_app_close))
        add_menu("File", file_menu, "f")

        operations_menu = self._dark_menu()
        mnemonic_letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        item_index = 0
        for section_index, (_section_label, items) in enumerate(self._tool_sections):
            if section_index > 0:
                operations_menu.add_separator()
            for name, _icon, _builder in items:
                letter = mnemonic_letters[item_index % len(mnemonic_letters)]
                item_index += 1
                label = f"{letter}. {name}"
                operations_menu.add_command(
                    label=label, underline=0,
                    command=lambda n=name: self._show_panel(n)
                )
        add_menu("Operations", operations_menu, "o")

        help_menu = self._dark_menu()
        # 11.7: About and the coffee support are one window (JJ About and Coffee).
        help_menu.add_command(label="About FFmpeg Toolkit  ☕…", underline=0,
                              command=lambda: self.after(10, self._show_about_dialog))
        add_menu("Help", help_menu, "h")

    def _build_ui(self):
        self._menu_strip = ctk.CTkFrame(self, fg_color="transparent", corner_radius=0)
        self._menu_strip.pack(fill="x", padx=8, pady=(4, 0))

        top_frame = ctk.CTkFrame(self, fg_color="transparent")
        top_frame.pack(fill="x", padx=16, pady=(6, 10))

        self._add_title_icon(top_frame)

        title_label = ctk.CTkLabel(
            top_frame,
            text="FFmpeg Toolkit",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        title_label.pack(side="left")

        version_label = ctk.CTkLabel(
            top_frame,
            text=f"  {APP_VERSION} - {BUILD_DATE}",
            font=ctk.CTkFont(size=12),
            text_color=MUTED,
        )
        version_label.pack(side="left", anchor="s", pady=(0, 3))

        status_frame = ctk.CTkFrame(top_frame, fg_color="transparent")
        status_frame.pack(side="right")

        self._status_dot, self._status_label = status_chip(status_frame)
        self._ffprobe_status_dot, self._ffprobe_status_label = status_chip(status_frame)

        body_frame = ctk.CTkFrame(self, fg_color="transparent")
        body_frame.pack(fill="both", expand=True, padx=0, pady=0)

        sidebar = ctk.CTkScrollableFrame(
            body_frame, width=205, corner_radius=14,
            fg_color=CARD, border_width=1, border_color=BORDER,
        )
        sidebar.pack(side="left", fill="y", padx=(12, 0), pady=(0, 12))

        self._content_panel = ctk.CTkFrame(body_frame, fg_color="transparent")
        self._content_panel.pack(side="left", fill="both", expand=True, padx=12, pady=(0, 12))

        self._panels = {}
        self._nav_buttons = {}

        # 11.6: one Files bar above every tool, instead of a pair of boxes per tool.
        self._build_global_files_bar(self._content_panel)

        def _build_panel(name, build_fn):
            frame = ctk.CTkFrame(self._content_panel, fg_color="transparent")
            self._building_panel = name  # tools register with the Files bar under this name
            build_fn(frame)
            self._building_panel = None
            self._panels[name] = frame

        def _show_panel(name):
            for panel in self._panels.values():
                panel.pack_forget()
            self._switch_files_bar(name)  # before the panel, so the bar packs above it
            self._panels[name].pack(fill="both", expand=True)
            self._restore_empty_help(self._panels[name])
            for btn_name, btn in self._nav_buttons.items():
                if btn_name == name:
                    btn.configure(fg_color=SELECTED, text_color="#ffffff")
                else:
                    btn.configure(fg_color="transparent", text_color=TEXT)
            self._scopes_follow_panel(name)

        self._show_panel = _show_panel

        self._tool_sections = [
            ("VIDEO", [
                ("Inspect File",        "\U0001F50D", self._build_inspect_tab),
                ("Remux to MP4",        "\U0001F3A5", self._build_remux_mp4_tab),
                ("Quick Fix",           "\U0001F527", lambda p: self._build_fix_tab(p, "quick")),
                ("Stubborn Fix",        "\U0001F528", lambda p: self._build_fix_tab(p, "stubborn")),
                ("Fix Timestamps",      "\u23F1",     self._build_fix_timestamps_tab),
                ("Proxy Creator",       "\U0001F4E6", self._build_proxy_tab),
                ("Video Scaler",        "\U0001F4D0", self._build_scaler_tab),
                ("Basic Video Editor", "\u2194",   self._build_crop_tab),
                ("Clip & Track Editor", "\u2702\uFE0F", self._build_trim_clip_tab),
                ("ProRes Export",       "\U0001F3AC", self._build_prores_tab),
                ("Batch ProRes Export", "\U0001F4C2", self._build_batch_prores_tab),
                ("Still Frame",         "\U0001F5BC", self._build_still_frame_tab),
            ]),
            ("AUDIO", [
                ("Extract Audio",       "\U0001F3B5", self._build_extract_audio_tab),
                ("Strip Audio",         "\U0001F507", self._build_strip_audio_tab),
                ("Audio Accessibility", "\u267F",     self._build_audio_accessibility_tab),
                ("Batch Audio Convert", "\U0001F4C2", self._build_batch_audio_tab),
            ]),
            ("SUBTITLES", [
                ("Subtitles Extractor", "\U0001F4AC", self._build_subtitles_extractor_tab),
            ]),
            ("TOOLS", [
                ("Custom Command",      "\u2328\uFE0F", self._build_custom_tab),
            ]),
        ]
        self._utility_items = [
            ("Settings", "\u2699\uFE0F", self._build_settings_tab),
        ]

        self._build_menu_bar()

        for _, items in self._tool_sections:
            for name, _icon, builder in items:
                _build_panel(name, builder)
        for name, _icon, builder in self._utility_items:
            _build_panel(name, builder)

        ctk.CTkLabel(sidebar, text="Tools",
                     font=ctk.CTkFont(size=14, weight="bold")).pack(pady=(10, 2), padx=10, anchor="w")

        def _add_nav_button(name, icon):
            btn = ctk.CTkButton(
                sidebar, text=f"  {icon}  {name}",
                font=ctk.CTkFont(size=12),
                anchor="w", width=180, height=32,
                corner_radius=8, border_width=0,
                fg_color="transparent",
                text_color=TEXT,
                hover_color=CARD_2,
                command=lambda n=name: _show_panel(n)
            )
            btn.pack(fill="x", padx=4, pady=1)
            self._nav_buttons[name] = btn

        for section_label, items in self._tool_sections:
            ctk.CTkLabel(sidebar, text=section_label,
                         font=ctk.CTkFont(size=10, weight="bold"),
                         text_color=MUTED, anchor="w").pack(
                         fill="x", padx=10, pady=(10, 2))
            for name, icon, _builder in items:
                _add_nav_button(name, icon)

        ctk.CTkFrame(sidebar, height=1, fg_color=BORDER, corner_radius=0).pack(
            fill="x", padx=10, pady=(10, 6))

        for name, icon, _builder in self._utility_items:
            _add_nav_button(name, icon)

        ffmpeg_found = bool(self._ffmpeg_path) and os.path.isfile(self._ffmpeg_path)
        self._set_ffmpeg_status(ffmpeg_found)
        self._set_ffprobe_status(
            bool(self._ffprobe_path) and os.path.isfile(self._ffprobe_path)
        )
        _show_panel("Quick Fix" if ffmpeg_found else "Settings")
        if self._show_splash_var.get():
            self._build_welcome_splash()
        else:
            # Dismissing the splash normally triggers this, so do it directly.
            self.after(150, self._maybe_prompt_alt_ffmpeg)

    def _add_title_icon(self, top_frame):
        try:
            mini_data = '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'
            mini_pil = PilImage.open(io.BytesIO(base64.b64decode(mini_data)))
            mini_img = ctk.CTkImage(light_image=mini_pil, dark_image=mini_pil, size=(28, 28))
            lbl_icon = ctk.CTkLabel(top_frame, image=mini_img, text="")
            lbl_icon.pack(side="left", padx=(0, 6))
            lbl_icon.bind("<Double-Button-1>", self._play_easter_egg)
        except Exception:
            pass

    def _play_easter_egg(self, event=None):
        """Easter egg: double-clicking the title-bar icon plays the loose
        EASTER_EGG_VIDEO file shipped next to the app in the system's default
        player. Silently does nothing if the file is missing or won't open."""
        try:
            path = os.path.join(self._app_dir, EASTER_EGG_VIDEO)
            if not os.path.isfile(path):
                return
            if sys.platform == "win32":
                os.startfile(path)
            elif sys.platform == "darwin":
                subprocess.Popen(["open", path])
            else:
                subprocess.Popen(["xdg-open", path])
        except Exception:
            pass

    def _build_welcome_splash(self, at_startup=True):
        """The welcome screen, overlaid on the whole window. Shown at startup
        (unless turned off). at_startup=False skips the startup ffmpeg checks
        when it's closed. Help > About uses the smaller _show_about_dialog."""
        existing = getattr(self, "_welcome_frame", None)
        if existing is not None and existing.winfo_exists():
            existing.lift()
            return

        welcome_frame = ctk.CTkFrame(self, fg_color=BG, corner_radius=0)
        welcome_frame.place(relx=0, rely=0, relwidth=1, relheight=1)
        welcome_frame.lift()
        self._welcome_frame = welcome_frame

        def _dismiss_welcome(event=None):
            if self._welcome_frame is None:
                return
            self._welcome_frame = None
            try:
                self.unbind("<Escape>")
                welcome_frame.destroy()
            except Exception:
                pass
            if at_startup:
                self.after(150, self._maybe_prompt_alt_ffmpeg)

        self.bind("<Escape>", _dismiss_welcome)
        # Clicks on the background count as "anywhere"; Tk doesn't pass clicks
        # on the checkbox or link up to their parents, so those stay usable.
        welcome_frame.bind("<Button-1>", _dismiss_welcome)

        inner = ctk.CTkFrame(welcome_frame, fg_color="transparent")
        inner.place(relx=0.5, rely=0.45, anchor="center")
        inner.bind("<Button-1>", _dismiss_welcome)
        verb = "begin" if at_startup else "continue"

        if self._app_logo_image is not None:
            lbl_logo = ctk.CTkLabel(inner, text="", image=self._app_logo_image)
            lbl_logo.pack(pady=(0, 10))
            lbl_logo.bind("<Button-1>", _dismiss_welcome)

        lbl_title = ctk.CTkLabel(inner, text="FFmpeg Toolkit",
            font=ctk.CTkFont(size=28, weight="bold"), text_color="#ffffff")
        lbl_title.pack()
        lbl_title.bind("<Button-1>", _dismiss_welcome)

        lbl_click = ctk.CTkLabel(inner, text=f"Click anywhere to {verb}",
            font=ctk.CTkFont(size=14), text_color=MUTED)
        lbl_click.pack(pady=(8, 0))
        lbl_click.bind("<Button-1>", _dismiss_welcome)

        ffmpeg_found = bool(self._ffmpeg_path) and os.path.isfile(self._ffmpeg_path)
        if not ffmpeg_found:
            lbl_warn = ctk.CTkLabel(inner,
                text="\u26A0\uFE0F  ffmpeg not found -- place it next to this app, add it to PATH, or set it in Settings",
                font=ctk.CTkFont(size=12), text_color=AMBER)
            lbl_warn.pack(pady=(12, 0))

        ctk.CTkButton(
            inner,
            text=f"Click here to {verb}  \u25B6",
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color=BLUE,
            hover_color=BLUE_HOVER,
            border_width=0,
            text_color="#ffffff",
            corner_radius=8,
            command=_dismiss_welcome
        ).pack(pady=(22, 0), ipadx=10, ipady=4)

        ctk.CTkLabel(
            inner,
            text=f"Version {APP_VERSION}  \u2022  Built {BUILD_DATE}",
            font=ctk.CTkFont(size=11),
            text_color=FAINT
        ).pack(pady=(14, 0))

        ctk.CTkLabel(
            inner,
            text="Developed by Adrian Newington  |  Optimized Build",
            font=ctk.CTkFont(size=11),
            text_color=FAINT
        ).pack(pady=(4, 0))

        ctk.CTkLabel(
            inner,
            text="JELLY-JAZZ SOFTWARE",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=FAINT
        ).pack(pady=(2, 0))

        # Acknowledgement: this app is a front end -- FFmpeg does the real work.
        powered = ctk.CTkFrame(inner, fg_color="transparent")
        powered.pack(pady=(20, 0))
        # Plain U+2665 heart: Tk can't draw the colour emoji version.
        ctk.CTkLabel(
            powered, text="♥", font=ctk.CTkFont(size=14), text_color=RED
        ).pack(side="left", padx=(0, 6))
        ctk.CTkLabel(
            powered,
            text="Powered by FFmpeg",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=MUTED
        ).pack(side="left")

        ctk.CTkLabel(
            inner,
            text="This toolkit is simply a wrapper. The real magic is the work of the FFmpeg\n"
                 "developers and community, whose generous open-source efforts have opened\n"
                 "doors for developers everywhere to build tools like this one. Thank you.",
            font=ctk.CTkFont(size=11),
            text_color=MUTED,
            justify="center"
        ).pack(pady=(4, 0))

        lbl_link = ctk.CTkLabel(
            inner,
            text="ffmpeg.org",
            font=ctk.CTkFont(size=11, underline=True),
            text_color=LINK,
            cursor="hand2"
        )
        lbl_link.pack(pady=(2, 0))
        lbl_link.bind("<Button-1>", lambda _e: webbrowser.open("https://ffmpeg.org"))

        ctk.CTkLabel(
            inner,
            text="FFmpeg is a trademark of Fabrice Bellard, originator of the FFmpeg project.",
            font=ctk.CTkFont(size=9),
            text_color=FAINT
        ).pack(pady=(2, 0))

        ctk.CTkCheckBox(
            inner,
            text="Show this screen at startup",
            variable=self._show_splash_var,
            font=ctk.CTkFont(size=11),
            text_color=MUTED,
            checkbox_width=16, checkbox_height=16,
        ).pack(pady=(18, 0))

    def _make_info_icon(self, parent, title, body_text):
        """A small (i) icon that shows a 'Click here for more info' tooltip
        on hover and opens a help dialog with `body_text` when clicked."""
        icon = ctk.CTkButton(
            parent,
            text="" if self._info_icon_image else "ℹ️",
            image=self._info_icon_image,
            width=26, height=26, corner_radius=13,
            fg_color="transparent", hover_color=HOVER, border_width=0,
            font=ctk.CTkFont(size=15),
            command=lambda: self._show_info_dialog(title, body_text),
        )
        CTkToolTip(icon, "Click here for more info")
        return icon

    def _center_next_messagebox(self, title, text_width=None):
        """Windows centres native message boxes on the screen, not the app.
        Call just before messagebox.show*(title, ...): a watcher thread finds
        the box by its title as soon as it opens and moves it over the app.

        Windows also wraps message box text at a fixed, narrow width, so long
        messages come out tall and skinny. Pass text_width (pixels) to widen
        the box so its text wraps at that width instead."""
        if sys.platform != "win32":
            return
        self.update_idletasks()
        cx = self.winfo_rootx() + self.winfo_width() // 2
        cy = self.winfo_rooty() + self.winfo_height() // 2

        def widen(ctypes, wintypes, user32, hwnd):
            gdi32 = ctypes.windll.gdi32
            user32.GetDlgItem.restype = wintypes.HWND
            user32.FindWindowExW.restype = wintypes.HWND
            user32.GetDC.restype = wintypes.HDC
            user32.ReleaseDC.argtypes = [wintypes.HWND, wintypes.HDC]
            user32.SendMessageW.restype = ctypes.c_ssize_t
            user32.DrawTextW.argtypes = [
                wintypes.HDC, wintypes.LPCWSTR, ctypes.c_int,
                ctypes.POINTER(wintypes.RECT), wintypes.UINT,
            ]
            gdi32.SelectObject.argtypes = [wintypes.HDC, wintypes.HGDIOBJ]
            gdi32.SelectObject.restype = wintypes.HGDIOBJ

            text = user32.GetDlgItem(hwnd, 0xFFFF)  # the message's static text
            if not text:
                return False

            def rect_in_dialog(ctl):
                r = wintypes.RECT()
                user32.GetWindowRect(ctl, ctypes.byref(r))
                user32.MapWindowPoints(None, hwnd, ctypes.byref(r), 2)
                return r

            old = rect_in_dialog(text)
            old_w = old.right - old.left
            if text_width <= old_w:
                return False

            length = user32.GetWindowTextLengthW(text)
            buf = ctypes.create_unicode_buffer(length + 1)
            user32.GetWindowTextW(text, buf, length + 1)
            hdc = user32.GetDC(text)
            font = user32.SendMessageW(text, 0x0031, 0, 0)  # WM_GETFONT
            prev = gdi32.SelectObject(hdc, font)

            def wrapped_height(width):
                r = wintypes.RECT(0, 0, width, 0)
                # DT_CALCRECT | DT_WORDBREAK | DT_EXPANDTABS | DT_NOPREFIX
                user32.DrawTextW(hdc, buf.value, -1, ctypes.byref(r), 0x400 | 0x10 | 0x40 | 0x800)
                return r.bottom - r.top

            dh = wrapped_height(text_width) - wrapped_height(old_w)
            gdi32.SelectObject(hdc, prev)
            user32.ReleaseDC(text, hdc)
            dw = text_width - old_w

            SWP_NOSIZE, SWP_NOZORDER, SWP_NOACTIVATE = 0x0001, 0x0004, 0x0010
            user32.SetWindowPos(
                text, 0, old.left, old.top, text_width, old.bottom - old.top + dh,
                SWP_NOZORDER | SWP_NOACTIVATE,
            )
            # Buttons sit bottom-right, so they shift by the full size change.
            button = user32.FindWindowExW(hwnd, None, "Button", None)
            while button:
                r = rect_in_dialog(button)
                user32.SetWindowPos(
                    button, 0, r.left + dw, r.top + dh, 0, 0,
                    SWP_NOSIZE | SWP_NOZORDER | SWP_NOACTIVATE,
                )
                button = user32.FindWindowExW(hwnd, button, "Button", None)

            rect = wintypes.RECT()
            user32.GetWindowRect(hwnd, ctypes.byref(rect))
            w = rect.right - rect.left + dw
            h = rect.bottom - rect.top + dh
            user32.SetWindowPos(
                hwnd, 0, max(cx - w // 2, 0), max(cy - h // 2, 0), w, h,
                SWP_NOZORDER | SWP_NOACTIVATE,
            )
            user32.InvalidateRect(hwnd, None, True)
            return True

        import ctypes
        from ctypes import wintypes
        user32 = ctypes.windll.user32
        user32.FindWindowExW.restype = wintypes.HWND

        def find_boxes():
            """Message boxes with this title that belong to this process.
            Matching by title alone could grab a box left open by another
            copy of the app."""
            boxes, hwnd = [], None
            while True:
                hwnd = user32.FindWindowExW(None, hwnd, "#32770", title)
                if not hwnd:
                    return boxes
                pid = wintypes.DWORD()
                user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
                if pid.value == os.getpid():
                    boxes.append(hwnd)

        already_open = set(find_boxes())

        def watcher():
            try:
                for _ in range(150):
                    hwnd = next(
                        (h for h in find_boxes() if h not in already_open), None
                    )
                    # Wait for the box to be shown: with long text Windows can
                    # create it before its final layout is in place.
                    if hwnd and not user32.IsWindowVisible(hwnd):
                        hwnd = None
                    if hwnd and text_width and widen(ctypes, wintypes, user32, hwnd):
                        return
                    if hwnd:
                        rect = wintypes.RECT()
                        user32.GetWindowRect(hwnd, ctypes.byref(rect))
                        w, h = rect.right - rect.left, rect.bottom - rect.top
                        # SWP_NOSIZE | SWP_NOZORDER | SWP_NOACTIVATE
                        user32.SetWindowPos(
                            hwnd, 0, max(cx - w // 2, 0), max(cy - h // 2, 0), 0, 0,
                            0x0001 | 0x0004 | 0x0010,
                        )
                        return
                    time.sleep(0.02)
            except Exception:
                pass

        threading.Thread(target=watcher, daemon=True).start()

    def _show_info_dialog(self, title, body_text):
        dialog = ctk.CTkToplevel(self)
        dialog.title(title)
        dialog.resizable(False, False)
        # Hidden until positioned, so it doesn't flash at the default spot first.
        dialog.withdraw()

        if self._info_icon_image_lg:
            ctk.CTkLabel(dialog, text="", image=self._info_icon_image_lg).pack(pady=(20, 5))
        else:
            ctk.CTkLabel(dialog, text="ℹ️", font=ctk.CTkFont(size=32)).pack(pady=(20, 5))
        ctk.CTkLabel(
            dialog, text=body_text, wraplength=380, justify="left",
        ).pack(padx=25, pady=(0, 15))

        ctk.CTkButton(
            dialog, text="Close", command=dialog.destroy
        ).pack(padx=25, pady=(0, 20), fill="x")

        # Centre over the main app window.
        dialog.update_idletasks()
        width, height = dialog.winfo_reqwidth(), dialog.winfo_reqheight()
        x = self.winfo_rootx() + (self.winfo_width() - width) // 2
        y = self.winfo_rooty() + (self.winfo_height() - height) // 2
        dialog.geometry(f"+{max(x, 0)}+{max(y, 0)}")
        dialog.deiconify()

        dialog.transient(self)
        dialog.after(10, lambda: self._bring_to_front(dialog))
        dialog.grab_set()

    def _open_small_dialog(self, title):
        """A fixed-size dark dialog, hidden until _finish_small_dialog has
        centred it over the app. Returns (dialog, body frame)."""
        dialog = ctk.CTkToplevel(self)
        dialog.title(title)
        dialog.resizable(False, False)
        dialog.withdraw()
        body = ctk.CTkFrame(dialog, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=26, pady=(18, 20))
        return dialog, body

    def _finish_small_dialog(self, dialog, close_button):
        dialog.update_idletasks()
        width, height = dialog.winfo_reqwidth(), dialog.winfo_reqheight()
        x = self.winfo_rootx() + (self.winfo_width() - width) // 2
        y = self.winfo_rooty() + (self.winfo_height() - height) // 2
        dialog.geometry(f"+{max(x, 0)}+{max(y, 0)}")
        dialog.deiconify()
        dialog.bind("<Escape>", lambda _e: dialog.destroy())
        dialog.bind("<Return>", lambda _e: dialog.destroy())
        dialog.transient(self)
        dialog.after(10, lambda: self._bring_to_front(dialog))
        dialog.after(20, close_button.focus_set)
        dialog.grab_set()

    def _make_link(self, parent, text, url, size=11, color=LINK, bold=False):
        """A clickable underlined link that turns orange on hover."""
        link = ctk.CTkLabel(
            parent, text=text, text_color=color, cursor="hand2",
            font=ctk.CTkFont(size=size, underline=True, weight="bold" if bold else "normal"),
        )
        link.bind("<Button-1>", lambda _e: webbrowser.open(url))
        link.bind("<Enter>", lambda _e: link.configure(text_color=COFFEE))
        link.bind("<Leave>", lambda _e: link.configure(text_color=color))
        return link

    @staticmethod
    def _bring_to_front(window):
        """Lift a dialog in front of the Scopes window. Windows can put a
        floating window back on top of a new dialog as it settles, so it's
        lifted again a moment later too. (From Little Freddy 2.0.)"""
        def again():
            # CustomTkinter hides each new window for a moment to recolour its title
            # bar; when two of those overlap it can leave the window hidden for good
            # (seen about 1 time in 2 in a test). Everything shown through here is
            # meant to be on screen, so show it again if so, then lift it.
            try:
                if window.winfo_exists():
                    if window.state() == "withdrawn":
                        window.deiconify()
                    window.lift()
            except tk.TclError:
                pass

        try:
            if window.winfo_exists():
                window.lift()
                window.after(250, again)
        except tk.TclError:
            pass

    def _show_about_dialog(self):
        """Help > About: a compact version of the welcome screen."""
        dialog, body = self._open_small_dialog("About FFmpeg Toolkit")

        header = ctk.CTkFrame(body, fg_color="transparent")
        header.pack(fill="x")
        if self._app_logo_image is not None:
            logo = ctk.CTkImage(
                light_image=self._app_logo_image.cget("light_image"),
                dark_image=self._app_logo_image.cget("dark_image"), size=(64, 64),
            )
            ctk.CTkLabel(header, text="", image=logo).pack(side="left", padx=(0, 14))
        titles = ctk.CTkFrame(header, fg_color="transparent")
        titles.pack(side="left", fill="y")
        ctk.CTkLabel(
            titles, text="FFmpeg Toolkit", text_color="#ffffff",
            font=ctk.CTkFont(size=22, weight="bold"),
        ).pack(anchor="w")
        ctk.CTkLabel(
            titles, text=f"Version {APP_VERSION}  •  Built {BUILD_DATE}",
            font=ctk.CTkFont(size=11), text_color=MUTED,
        ).pack(anchor="w")
        ctk.CTkLabel(
            titles, text="Developed by Adrian Newington  •  JELLY-JAZZ SOFTWARE",
            font=ctk.CTkFont(size=11), text_color=MUTED,
        ).pack(anchor="w")

        links = ctk.CTkFrame(body, fg_color="transparent")
        links.pack(fill="x", pady=(14, 0))
        self._make_link(
            links, "github.com/SunflowerGUY", "https://github.com/SunflowerGUY"
        ).pack(anchor="w")

        about.add_coffee_card(body, "FFmpeg Toolkit", cup=coffee_cup_path(),
                              wraplength=300).pack(fill="x", pady=(14, 0))

        ctk.CTkFrame(body, height=1, fg_color=BORDER).pack(fill="x", pady=14)

        powered = ctk.CTkFrame(body, fg_color="transparent")
        powered.pack(anchor="w")
        # Plain U+2665 heart: Tk can't draw the colour emoji version.
        ctk.CTkLabel(
            powered, text="♥", font=ctk.CTkFont(size=14), text_color=RED
        ).pack(side="left", padx=(0, 6))
        ctk.CTkLabel(
            powered, text="Powered by FFmpeg", text_color=MUTED,
            font=ctk.CTkFont(size=13, weight="bold"),
        ).pack(side="left")
        ctk.CTkLabel(
            body,
            text="This toolkit is simply a wrapper. The real magic is the work of the "
                 "FFmpeg developers and community, whose generous open-source efforts "
                 "have opened doors for developers everywhere to build tools like this "
                 "one. Thank you.",
            font=ctk.CTkFont(size=11), text_color=MUTED,
            wraplength=420, justify="left",
        ).pack(anchor="w", pady=(4, 0))
        self._make_link(body, "ffmpeg.org", "https://ffmpeg.org").pack(anchor="w", pady=(2, 0))
        ctk.CTkLabel(
            body,
            text="FFmpeg is a trademark of Fabrice Bellard, originator of the FFmpeg project.",
            font=ctk.CTkFont(size=9), text_color=FAINT,
        ).pack(anchor="w", pady=(2, 0))

        bottom = ctk.CTkFrame(body, fg_color="transparent")
        bottom.pack(fill="x", pady=(16, 0))
        ctk.CTkCheckBox(
            bottom, text="Show the welcome screen at startup",
            variable=self._show_splash_var, font=ctk.CTkFont(size=11),
            text_color=MUTED, checkbox_width=16, checkbox_height=16,
        ).pack(side="left")
        close = ctk.CTkButton(bottom, text="Close", width=90, command=dialog.destroy)
        close.pack(side="right")

        dialog._logo = self._app_logo_image  # keep the image alive with the dialog
        self._finish_small_dialog(dialog, close)

    def _embed_help_icon(self, log_box, index="1.0", size=16):
        """Embeds the generic-info.png icon directly into a log textbox at
        `index`, in place of a plain ℹ️ glyph -- no tooltip, no dialog."""
        if not self._info_icon_pil or log_box is None:
            return
        try:
            small = self._info_icon_pil.resize((size, size), PilImage.LANCZOS)
            photo = ImageTk.PhotoImage(small)
        except Exception:
            return
        self._inline_icon_refs.append(photo)

        was_disabled = str(log_box.cget("state")) == "disabled"
        log_box.configure(state="normal")
        log_box._textbox.image_create(index, image=photo)
        if was_disabled:
            log_box.configure(state="disabled")

    def _log_with_info_icon(self, log_box, text):
        """Like _log(), but every "ℹ️" marker in `text` (there may
        be several -- a leading header plus inline "FFmpeg command:" notes)
        is rendered as the real generic-info.png icon instead of the plain
        emoji glyph.

        The text is remembered as the box's help, so switching back to its
        panel after the log was cleared shows it again (_restore_empty_help)."""
        if not hasattr(self, "_log_help_texts"):
            self._log_help_texts = {}
        self._log_help_texts[log_box] = text
        parts = text.split("ℹ️")
        if len(parts) == 1:
            self._log(log_box, text)
            return

        log_box.configure(state="normal")
        log_box._textbox.insert("end", parts[0])
        for part in parts[1:]:
            self._embed_help_icon(log_box, index="end")
            log_box._textbox.insert("end", part)
        # Help text is read from the top; scrolling to the end hid its start
        # on tabs where the box is shorter than the text.
        log_box.see("1.0")
        log_box.configure(state="disabled")

    def _restore_empty_help(self, panel):
        """Re-show the help text in any of `panel`'s log boxes that are empty
        (cleared via Clear Logs, or by a run that produced nothing). Logs that
        still hold output are left alone."""
        prefix = str(panel) + "."
        for log_box, text in getattr(self, "_log_help_texts", {}).items():
            try:
                if str(log_box).startswith(prefix) and not log_box.get("1.0", "end-1c").strip():
                    self._log_with_info_icon(log_box, text)
            except tk.TclError:
                pass

    def _make_drop_target(self, entry, on_path, folder=False):
        """Let a file be dragged from Explorer onto an input box. The box's
        border turns blue while something is dragged over it; on a drop,
        on_path(path) runs with the first dropped file (or, with folder=True,
        the dropped folder, or the folder of a dropped file). Drops are refused
        while a job is running."""
        if not self._dnd_ok:
            return
        normal = entry.cget("border_color")

        def pick(event):
            for path in self.tk.splitlist(event.data):
                if folder and os.path.isdir(path):
                    return os.path.normpath(path)
                if os.path.isfile(path):
                    return os.path.dirname(os.path.normpath(path)) if folder else os.path.normpath(path)
            return None

        def enter(event):
            if self._operation_running:
                return "refuse_drop"
            entry.configure(border_color=BLUE)
            return event.action

        def leave(event):
            entry.configure(border_color=normal)
            return event.action

        def drop(event):
            leave(event)
            path = None if self._operation_running else pick(event)
            if path is None:
                return "refuse_drop"
            on_path(path)
            self.focus_force()  # the window was behind Explorer while dragging
            return event.action

        # The box is drawn by several Tk widgets; each needs registering.
        for widget in (entry, getattr(entry, "_entry", None), getattr(entry, "_canvas", None)):
            if widget is None:
                continue
            widget.drop_target_register(DND_FILES)
            widget.dnd_bind("<<DropEnter>>", enter)
            widget.dnd_bind("<<DropLeave>>", leave)
            widget.dnd_bind("<<Drop>>", drop)

    # ---- 11.6: the global Files bar ------------------------------------------
    # One Input File / Output File pair above every tool. Each tool registers
    # with the bar as it is built (see _register_files_tool):
    #   "file"   -- Input File + Output File; the output is re-named for each
    #               tool as you switch to it (a name you type or browse to stays
    #               while you stay on that tool, and its folder is kept for the
    #               next tool's name, for the same input file)
    #   "input"  -- Input File only (Inspect File)
    #   "folder" -- the two batch tools: the bar becomes Source Folder + Output
    #               Folder. The source starts as the input file's folder; the
    #               output defaults to the tool's subfolder (PRORES, CONVERTED).
    # Tools without a registration (Settings) hide the bar.

    def _build_global_files_bar(self, parent):
        self._file_tools = {}
        self._active_files_tool = None
        self._building_panel = None
        self._files_buttons = []
        self._files_input_seen = ""
        # A folder the user chose for the output (by browsing or typing), kept
        # for every tool's name while the input file stays the same.
        self._out_dir_choice = {"input": None, "dir": None}

        card, body = dashboard_card(parent)
        self._files_card = card
        self._files_title = ctk.CTkLabel(body, text="Files", font=ctk.CTkFont(size=14, weight="bold"),
                                         anchor="w")
        self._files_title.pack(fill="x", pady=(0, 6))

        def make_row(holder, label, placeholder, command):
            row = ctk.CTkFrame(holder, fg_color="transparent")
            row.pack(fill="x", pady=(0, 5))
            ctk.CTkLabel(row, text=label, width=100, anchor="w").pack(side="left", padx=(0, 5))
            entry = ctk.CTkEntry(row, placeholder_text=placeholder)
            entry.pack(side="left", fill="x", expand=True, padx=(0, 5))
            button = ctk.CTkButton(row, text="Browse", width=80, command=command)
            button.pack(side="left")
            self._files_buttons.append(button)
            return row, entry

        self._file_rows = ctk.CTkFrame(body, fg_color="transparent")
        self._file_input_row, self._global_input = make_row(
            self._file_rows, "Input File:", "Select or drop an input file...", self._browse_global_input)
        self._file_output_row, self._global_output = make_row(
            self._file_rows, "Output File:", "Auto-generated or browse...", self._browse_global_output)

        self._folder_rows = ctk.CTkFrame(body, fg_color="transparent")
        _row, self._global_folder = make_row(
            self._folder_rows, "Source Folder:", "Browse -- scans automatically...",
            self._browse_global_folder)
        _row, self._global_out_folder = make_row(
            self._folder_rows, "Output Folder:", "Defaults to a subfolder of the source folder",
            self._browse_global_out_folder)

        self._global_input.bind("<FocusOut>", self._global_input_changed)
        self._global_input.bind("<Return>", self._global_input_changed)
        self._global_output.bind("<FocusOut>", lambda _e: self._note_output_folder())
        self._global_folder.bind("<FocusOut>", lambda _e: self._global_folder_changed())
        self._global_folder.bind("<Return>", lambda _e: self._global_folder_changed(force=True))
        self._global_out_folder.bind("<FocusOut>", lambda _e: self._note_out_folder_choice())

        self._make_drop_target(self._global_input, self._set_global_input)
        self._make_drop_target(self._global_folder, self._set_global_folder, folder=True)

        def dropped_out_folder(path):
            self._set_entry(self._global_out_folder, path)
            self._note_out_folder_choice()

        self._make_drop_target(self._global_out_folder, dropped_out_folder, folder=True)

    @staticmethod
    def _set_entry(entry, text):
        entry.delete(0, "end")
        entry.insert(0, text)

    def _register_files_tool(self, kind, **details):
        """Called by a tool's builder: how the panel being built uses the Files
        bar. Returns the tool's record (shared with the bar)."""
        tool = {"kind": kind, **details}
        if kind == "file":
            tool.setdefault("callbacks", [])
            tool["auto"] = {"input": None, "name": None}
            tool["left_output"] = None
        elif kind == "folder":
            tool["scanned"] = None
            tool["out_choice"] = {"src": None, "dir": None}
        if self._building_panel:
            self._file_tools[self._building_panel] = tool
        return tool

    def _files_tool(self):
        return self._file_tools.get(self._active_files_tool)

    def _switch_files_bar(self, name):
        """Show the bar the way panel `name` uses it (or hide it)."""
        old = self._files_tool()
        if old is not None and old["kind"] == "file":
            self._note_output_folder()
            old["left_output"] = self._global_output.get().strip()
        elif old is not None and old["kind"] == "folder":
            self._note_out_folder_choice()

        self._active_files_tool = name
        tool = self._files_tool()
        if tool is None:
            self._files_card.pack_forget()
            return
        if not self._files_card.winfo_manager():
            self._files_card.pack(fill="x", pady=(0, 10))

        if tool["kind"] == "folder":
            self._files_title.configure(text="Folders")
            self._file_rows.pack_forget()
            self._folder_rows.pack(fill="x")
            if not self._global_folder.get().strip():
                folder = os.path.dirname(self._global_input.get().strip())
                if folder and os.path.isdir(folder):
                    self._set_entry(self._global_folder, os.path.normpath(folder))
            self._global_folder_changed()
            return

        self._files_title.configure(text="Files")
        self._folder_rows.pack_forget()
        self._file_rows.pack(fill="x")
        if tool["kind"] == "file":
            if not self._file_output_row.winfo_manager():
                self._file_output_row.pack(fill="x", pady=(0, 5))
            self._sync_file_tool(tool, from_switch=True)
        else:
            self._file_output_row.pack_forget()

    # -- file mode

    def _place_output(self, path, input_path):
        """A tool's generated output name, moved into the folder the user chose
        for this input file (if they chose one)."""
        choice = self._out_dir_choice
        if path and choice["dir"] and choice["input"] == input_path:
            return os.path.join(choice["dir"], os.path.basename(path))
        return path

    def _sync_file_tool(self, tool, keep_custom=True, from_switch=False):
        """Fill the Output File for `tool` and tell it about a new input file.
        Remembers the last generated name, so a name the user has typed or
        browsed to survives the Input box losing focus and pressing Run (only
        its extension may change). A new input file, or a changed option such
        as the LUFS target (keep_custom=False), re-asserts the generated name."""
        input_path = self._global_input.get().strip()
        if not input_path:
            return
        output = self._global_output
        state = tool["auto"]
        same_input = input_path == state["input"]
        new_path = self._place_output(tool["namer"](input_path), input_path)
        if from_switch:
            # Put back what this tool's Output box held when it was last shown.
            output.delete(0, "end")
            if same_input and tool["left_output"]:
                output.insert(0, tool["left_output"])
        current = output.get().strip()
        user_edited = bool(current) and current != state["name"]
        if not keep_custom or not same_input or not user_edited:
            self._set_entry(output, new_path)
        else:
            current_base, current_ext = os.path.splitext(current)
            new_ext = os.path.splitext(new_path)[1]
            if current_ext.lower() != new_ext.lower():
                self._set_entry(output, current_base + new_ext)
        state["input"] = input_path
        state["name"] = new_path
        # Switching back to a tool that already has this file loaded keeps its
        # state (trim points, preview) instead of loading the file again.
        if not (from_switch and same_input):
            for callback in tool["callbacks"]:
                callback(input_path)

    def _note_output_folder(self):
        """If the Output File is in a different folder from the generated name,
        keep that folder for the other tools' names (for this input file)."""
        tool = self._files_tool()
        out = self._global_output.get().strip()
        inp = self._global_input.get().strip()
        if tool is None or tool["kind"] != "file" or not out or not inp:
            return
        out_dir = os.path.dirname(os.path.abspath(out))
        auto_dir = os.path.dirname(os.path.abspath(tool["namer"](inp)))
        if os.path.normcase(out_dir) != os.path.normcase(auto_dir):
            self._out_dir_choice = {"input": inp, "dir": out_dir}
        elif self._out_dir_choice["input"] == inp:
            self._out_dir_choice = {"input": None, "dir": None}

    def _set_global_input(self, path):
        self._remember_folder(path)
        self._set_entry(self._global_input, path)
        self._global_input_changed()

    def _global_input_changed(self, _event=None):
        value = self._global_input.get().strip()
        if value == self._files_input_seen:
            return  # focus left the box without a change
        self._files_input_seen = value
        tool = self._files_tool()
        if tool is not None and tool["kind"] == "file":
            self._sync_file_tool(tool)

    def _browse_global_input(self):
        tool = self._files_tool() or {}
        init_dir = self._get_initial_dir()
        path = filedialog.askopenfilename(
            filetypes=tool.get("file_filters") or VIDEO_FILTERS,
            initialdir=init_dir if init_dir else None,
        )
        if path:
            self._set_global_input(os.path.normpath(path))

    def _browse_global_output(self):
        tool = self._files_tool() or {}
        current = self._global_output.get().strip()
        path = filedialog.asksaveasfilename(
            filetypes=tool.get("output_filetypes") or tool.get("file_filters") or VIDEO_FILTERS,
            initialdir=(os.path.dirname(current) or None) if current else None,
            initialfile=os.path.basename(current) if current else None,
        )
        if path:
            self._set_entry(self._global_output, os.path.normpath(path))
            self._note_output_folder()

    # -- folder mode (the two batch tools)

    def _set_global_folder(self, path):
        self._set_entry(self._global_folder, path)
        self._global_folder_changed()

    def _global_folder_changed(self, force=False):
        tool = self._files_tool()
        if tool is None or tool["kind"] != "folder":
            return
        folder = self._global_folder.get().strip()
        self._show_batch_out_folder(tool)
        if force or folder != tool["scanned"]:
            tool["scanned"] = folder
            self.after(150, tool["on_folder"])

    def _default_batch_out_folder(self, tool):
        folder = self._global_folder.get().strip()
        return os.path.join(folder, tool["subfolder"]) if folder else ""

    def _show_batch_out_folder(self, tool):
        choice = tool["out_choice"]
        folder = self._global_folder.get().strip()
        if choice["dir"] and choice["src"] == folder:
            self._set_entry(self._global_out_folder, choice["dir"])
        else:
            self._set_entry(self._global_out_folder, self._default_batch_out_folder(tool))

    def _note_out_folder_choice(self):
        tool = self._files_tool()
        if tool is None or tool["kind"] != "folder":
            return
        folder = self._global_folder.get().strip()
        out = self._global_out_folder.get().strip()
        default = self._default_batch_out_folder(tool)
        if out and folder and os.path.normcase(os.path.abspath(out)) != os.path.normcase(
                os.path.abspath(default)):
            tool["out_choice"] = {"src": folder, "dir": out}
        else:
            tool["out_choice"] = {"src": None, "dir": None}

    def _batch_output_dir(self):
        """Where the active batch tool saves its files."""
        self._note_out_folder_choice()
        tool = self._files_tool()
        out = self._global_out_folder.get().strip()
        return out or (self._default_batch_out_folder(tool) if tool else "")

    def _browse_global_folder(self):
        init_dir = (self._global_folder.get().strip()
                    or os.path.dirname(self._global_input.get().strip()) or None)
        path = self._ask_folder_with_preview(initial_dir=init_dir, title="Select Source Folder")
        if path:
            self._set_global_folder(path)

    def _browse_global_out_folder(self):
        init_dir = self._global_out_folder.get().strip() or self._global_folder.get().strip() or None
        if init_dir and not os.path.isdir(init_dir):
            init_dir = os.path.dirname(init_dir)
        path = self._ask_folder_with_preview(initial_dir=init_dir, title="Select Output Folder")
        if path:
            self._set_entry(self._global_out_folder, path)
            self._note_out_folder_choice()

    def _build_tool_panel(
        self,
        parent,
        *,
        help_text,
        cmd_builder,
        output_namer,
        options_builder=None,
        file_filters=None,
        output_filetypes=None,
        run_label="Run",
        validate=None,
        confirm=None,
        fallback_cmd_builder=None,
        on_success=None,
        pre_run=None,
        show_run_abort=True,
        save_label="Save",
        button_container=None,
        vertical_buttons=False,
        abort_first=False,
        label_width=80,
    ):
        file_filters = file_filters or VIDEO_FILTERS
        output_filetypes = output_filetypes or file_filters
        opts = {"_input_change_callbacks": []}

        # 11.6: the Input/Output File boxes are the global Files bar's.
        input_entry = self._global_input
        output_entry = self._global_output
        tool = self._register_files_tool(
            "file",
            namer=lambda inp: output_namer(inp, opts),
            callbacks=opts["_input_change_callbacks"],
            file_filters=file_filters,
            output_filetypes=output_filetypes,
        )

        def update_output(*_args, keep_custom=True):
            # The boxes are shared: only the tool on show may change them (a
            # probe finishing after the user moved on must not).
            if self._files_tool() is tool:
                self._sync_file_tool(tool, keep_custom=keep_custom)

        opts["input_entry"] = input_entry
        opts["output_entry"] = output_entry
        opts["_update_output"] = update_output

        if options_builder:
            _options_card, options_frame = dashboard_card(parent, "Options")
            def option_changed(*_args):
                update_output(keep_custom=False)

            options_builder(options_frame, opts, option_changed)

        if button_container is not None:
            action_frame = button_container() if callable(button_container) else button_container
        else:
            action_frame = ctk.CTkFrame(parent, fg_color="transparent")
            action_frame.pack(anchor="center", pady=(10, 5))

        run_btn = AccentButton(action_frame, text=run_label, width=150)

        abort_btn = AccentButton(
            action_frame, text="Abort", width=110, kind="danger", state="disabled",
            command=self._abort_current_operation
        )

        if show_run_abort:
            if vertical_buttons:
                run_btn.pack(side="top", fill="x", pady=(0, 6))
                abort_btn.pack(side="top", fill="x")
            elif abort_first:  # Abort on the left, Run on the right
                abort_btn.configure(width=150)
                abort_btn.pack(side="left", padx=(0, 10))
                run_btn.pack(side="left")
            else:
                run_btn.pack(side="left", padx=(0, 6))
                abort_btn.pack(side="left")
            primary_btn = run_btn
        else:
            save_btn = AccentButton(action_frame, text=save_label, width=150)
            if vertical_buttons:
                save_btn.pack(side="top", fill="x")
            else:
                save_btn.pack(side="left")
            primary_btn = save_btn

        progress = ActivityBar(parent, mode="indeterminate", height=6)
        progress.pack(fill="x", padx=4, pady=(2, 8))
        progress.set(0)

        log_box = ctk.CTkTextbox(parent, font=ctk.CTkFont(family=MONO_FONT, size=12))
        log_box.pack(fill="both", expand=True)
        log_box.configure(state="disabled")
        self._add_log_context_menu(log_box)
        self._log_with_info_icon(log_box, help_text)
        opts["_log_box"] = log_box

        def run_command():
            input_path = input_entry.get().strip()
            output_path = output_entry.get().strip()

            if not input_path:
                self._log(log_box, "Error: No input file selected.\n")
                return

            if not output_path:
                update_output()
                output_path = output_entry.get().strip()

            if validate:
                error = validate(input_path, opts)
                if error:
                    self._log(log_box, f"Error: {error}\n")
                    messagebox.showerror("Cannot Run", error)
                    return

            if confirm and not confirm(input_path, opts):
                self._log(log_box, "Cancelled.\n")
                return
            output_path = output_entry.get().strip() or output_path

            if not self._ffmpeg_path or not os.path.isfile(self._ffmpeg_path):
                self._log(log_box, "Error: ffmpeg not found. Set its location in Settings.\n")
                return

            self._set_operation_running(True)
            primary_btn.configure(state="disabled")
            abort_btn.configure(state="normal")
            cmd = cmd_builder(self._ffmpeg_path, input_path, output_path, opts)

            if fallback_cmd_builder:
                fallback_cmd = fallback_cmd_builder(self._ffmpeg_path, input_path, output_path, opts)
                self._run_ffmpeg_with_fallback(
                    cmd, fallback_cmd, log_box, primary_btn, progress, abort_btn
                )
            else:
                success_cb = (
                    (lambda: on_success(input_path, output_path, opts))
                    if on_success is not None else None
                )
                # Notes the cmd_builder left (e.g. what was done to the colours),
                # logged once the log has been cleared for the run.
                notes = opts.pop("_notes", None) or []

                def pre_process():
                    for text in notes:
                        self._log(log_box, text)
                    if pre_run is not None:
                        pre_run(opts)
                self._run_ffmpeg(
                    cmd, log_box, primary_btn, progress, abort_btn=abort_btn,
                    on_success=success_cb,
                    pre_process=pre_process if (notes or pre_run is not None) else None,
                )

        primary_btn.configure(command=run_command)

        return opts

    def _show_image_preview(self, image_path, log_box=None):
        if not image_path or not os.path.isfile(image_path):
            return
        try:
            img = PilImage.open(image_path)
            img.load()
        except Exception:
            return

        max_w, max_h = 640, 480
        width, height = img.size
        scale = min(max_w / width, max_h / height, 1.0)
        preview_size = (max(1, round(width * scale)), max(1, round(height * scale)))

        dialog = ctk.CTkToplevel(self)
        dialog.title("Still Frame Created")
        dialog.resizable(False, False)

        preview_image = ctk.CTkImage(light_image=img, dark_image=img, size=preview_size)
        image_label = ctk.CTkLabel(dialog, image=preview_image, text="")
        image_label.pack(padx=15, pady=(15, 10))

        ctk.CTkLabel(
            dialog, text=image_path, wraplength=max(preview_size[0], 400), justify="center"
        ).pack(padx=15, pady=(0, 15))

        button_row = ctk.CTkFrame(dialog, fg_color="transparent")
        button_row.pack(pady=(0, 15))

        if log_box is not None:
            ctk.CTkButton(
                button_row, text=f"Open Log in {TEXT_EDITOR_NAME}", width=170,
                command=lambda: self._open_log_in_notepad(log_box),
            ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(button_row, text="Close", width=100, command=dialog.destroy).pack(side="left")
        dialog.transient(self)
        dialog.after(10, lambda: self._bring_to_front(dialog))
        dialog.grab_set()

    def _list_windows_drives(self):
        """All mounted drive letters (C:\\, D:\\, ...) -- lets the folder
        picker below list every drive as a top-level tree root instead of
        being stuck on whichever drive the starting folder lives on."""
        if sys.platform != "win32":
            return []
        import string
        return [f"{letter}:\\" for letter in string.ascii_uppercase if os.path.exists(f"{letter}:\\")]

    @staticmethod
    def _explorer_icon_key(filename):
        """Classifies a filename into an icon bucket by extension --
        mirrors Modern_Treeview_file_explorer_#1.py's icon_key_for_filename."""
        suffix = os.path.splitext(filename)[1].lower()
        if suffix in {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".svg"}:
            return "image"
        if suffix in {".mp4", ".mkv", ".avi", ".mov", ".wmv", ".webm"}:
            return "video"
        if suffix in {".zip", ".7z", ".rar", ".tar", ".gz"}:
            return "archive"
        if suffix in {".exe", ".msi", ".bat", ".cmd", ".ps1"}:
            return "application"
        return "file"

    def _get_explorer_file_icons(self):
        """Small PIL-drawn, per-type coloured icons (folder/file/image/video/
        archive/application) for the folder picker's Treeview -- built once
        and cached, colors lifted from Modern_Treeview_file_explorer_#1.py."""
        if getattr(self, "_explorer_file_icons", None) is not None:
            return self._explorer_file_icons
        colors = {
            "folder": (245, 185, 55),
            "file": (148, 163, 184),
            "image": (45, 180, 145),
            "video": (217, 92, 92),
            "archive": (164, 125, 219),
            "application": (75, 145, 210),
        }
        icons = {}
        for key, color in colors.items():
            image = PilImage.new("RGBA", (20, 20), (0, 0, 0, 0))
            draw = ImageDraw.Draw(image)
            if key == "folder":
                draw.polygon([(2, 5), (8, 5), (10, 7), (18, 7), (18, 17), (2, 17)], fill=color)
                draw.line([(2, 5), (8, 5), (10, 7), (18, 7)], fill=(255, 220, 115), width=1)
            else:
                draw.polygon([(4, 2), (13, 2), (17, 6), (17, 18), (4, 18)], fill=color)
                draw.polygon([(13, 2), (13, 6), (17, 6)], fill=(226, 232, 240))
                draw.line([(7, 10), (14, 10)], fill=(255, 255, 255), width=1)
                draw.line([(7, 13), (14, 13)], fill=(255, 255, 255), width=1)
            icons[key] = ImageTk.PhotoImage(image)
        self._explorer_file_icons = icons
        return icons

    def _ask_folder_with_preview(self, initial_dir=None, title="Select Folder"):
        """Folder picker built on a ttk.Treeview (styled after
        Modern_Treeview_file_explorer_#1.py's dark, colour-coded file
        explorer) so the user can visually confirm they're in the right
        place -- every drive is a top-level root, subfolders lazy-expand,
        and picking a folder never requires clicking a file."""
        start_dir = initial_dir if initial_dir and os.path.isdir(initial_dir) else os.path.expanduser("~")
        result = {"path": None}
        current = {"path": None}
        folder_paths = {}
        loaded = set()
        icons = self._get_explorer_file_icons()

        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "FFTExplorer.Treeview",
            background=INSET, fieldbackground=INSET, foreground=TEXT,
            bordercolor=INSET, borderwidth=0, rowheight=24, font=(UI_FONT, 10),
        )
        style.map(
            "FFTExplorer.Treeview",
            background=[("selected", SELECTED)], foreground=[("selected", "#ffffff")],
        )
        style.configure(
            "FFTExplorer.Treeview.Heading",
            background=CARD_2, foreground=MUTED,
            font=(UI_FONT, 10, "bold"), relief="flat",
        )
        style.map("FFTExplorer.Treeview.Heading", background=[("active", CARD_2)])

        dialog = ctk.CTkToplevel(self)
        dialog.title(title)
        dialog.withdraw()
        dialog.transient(self)
        dialog.configure(fg_color=BG)

        top = ctk.CTkFrame(dialog, fg_color="transparent")
        top.pack(fill="x", padx=10, pady=(10, 5))
        path_var = ctk.StringVar(value=start_dir)
        path_entry = ctk.CTkEntry(top, textvariable=path_var)
        path_entry.pack(side="left", fill="x", expand=True, padx=(0, 5))

        tree_frame = tk.Frame(dialog, bg=INSET, highlightthickness=1,
                              highlightbackground=BORDER, highlightcolor=BORDER)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        tree = ttk.Treeview(
            tree_frame, columns=("size",), show="tree headings",
            style="FFTExplorer.Treeview",
        )
        tree.heading("#0", text="Name")
        tree.heading("size", text="Size")
        tree.column("#0", anchor="w", width=340, stretch=True)
        tree.column("size", anchor="e", width=100, stretch=False)
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        def insert_entries(parent_id, path):
            try:
                entries = sorted(
                    os.scandir(path),
                    key=lambda e: (not e.is_dir(follow_symlinks=False), e.name.lower()),
                )
            except (OSError, PermissionError) as exc:
                tree.insert(parent_id, "end", text=f"  Unable to read folder ({exc.strerror or exc})", values=("",))
                loaded.add(path)
                return
            for entry in entries:
                is_dir = entry.is_dir(follow_symlinks=False)
                if is_dir:
                    item_id = tree.insert(
                        parent_id, "end", text=f"  {entry.name}",
                        image=icons["folder"], values=("<DIR>",),
                    )
                    folder_paths[item_id] = entry.path
                    tree.insert(item_id, "end", text="")
                else:
                    try:
                        size_str = f"{entry.stat(follow_symlinks=False).st_size:,}"
                    except OSError:
                        size_str = "?"
                    tree.insert(
                        parent_id, "end", text=f"  {entry.name}",
                        image=icons[self._explorer_icon_key(entry.name)], values=(size_str,),
                    )
            loaded.add(path)

        def ensure_loaded(item_id, path):
            if path not in loaded:
                tree.delete(*tree.get_children(item_id))
                insert_entries(item_id, path)

        def on_open(_event=None):
            item_id = tree.focus()
            path = folder_paths.get(item_id)
            if path is not None:
                ensure_loaded(item_id, path)

        def on_select(_event=None):
            item_id = tree.focus()
            path = folder_paths.get(item_id)
            if path is not None:
                current["path"] = path
                path_var.set(path)

        tree.bind("<<TreeviewOpen>>", on_open)
        tree.bind("<<TreeviewSelect>>", on_select)

        # Linux/macOS have no drive letters: the single root is "/".
        for drive in self._list_windows_drives() or [os.sep]:
            item_id = tree.insert("", "end", text=f"  {drive}", image=icons["folder"], values=("<DIR>",))
            folder_paths[item_id] = drive
            tree.insert(item_id, "end", text="")

        def reveal_path(target):
            target = os.path.normpath(target)
            if not os.path.isdir(target):
                messagebox.showerror("Not found", f"No such folder:\n{target}", parent=dialog)
                return
            drive, rest = os.path.splitdrive(target)
            drive_root = os.path.normpath(drive + os.sep)

            item_id = None
            for iid, p in folder_paths.items():
                if tree.parent(iid) == "" and os.path.normpath(p).lower() == drive_root.lower():
                    item_id = iid
                    break
            if item_id is None:
                messagebox.showerror("Not found", f"Drive not found:\n{drive_root}", parent=dialog)
                return

            ensure_loaded(item_id, folder_paths[item_id])
            tree.item(item_id, open=True)

            walked = drive_root
            for part in rest.strip(os.sep).split(os.sep):
                if not part:
                    continue
                walked = os.path.join(walked, part)
                child_id = next(
                    (c for c in tree.get_children(item_id)
                     if folder_paths.get(c, "").lower() == os.path.normpath(walked).lower()),
                    None,
                )
                if child_id is None:
                    break
                item_id = child_id
                ensure_loaded(item_id, folder_paths[item_id])
                tree.item(item_id, open=True)

            tree.selection_set(item_id)
            tree.focus(item_id)
            tree.see(item_id)
            current["path"] = folder_paths.get(item_id, target)
            path_var.set(current["path"])

        def go_to_typed_path(_event=None):
            reveal_path(path_var.get().strip())

        path_entry.bind("<Return>", go_to_typed_path)
        ctk.CTkButton(top, text="Go", width=50, command=go_to_typed_path).pack(side="left")

        btn_row = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_row.pack(fill="x", padx=10, pady=(0, 10))

        def confirm():
            if current["path"] is None:
                messagebox.showinfo(
                    "Choose a folder", "Pick a drive or folder first.", parent=dialog
                )
                return
            result["path"] = current["path"]
            dialog.destroy()

        ctk.CTkButton(
            btn_row, text="Cancel", width=100, command=dialog.destroy
        ).pack(side="right")
        ctk.CTkButton(
            btn_row, text="Select This Folder", width=160,
            font=ctk.CTkFont(weight="bold"), command=confirm,
        ).pack(side="right", padx=(0, 8))

        reveal_path(start_dir)

        dialog_w, dialog_h = 620, 520
        self.update_idletasks()
        x = self.winfo_rootx() + (self.winfo_width() - dialog_w) // 2
        y = self.winfo_rooty() + (self.winfo_height() - dialog_h) // 2
        dialog.geometry(f"{dialog_w}x{dialog_h}+{max(0, x)}+{max(0, y)}")
        dialog.deiconify()
        dialog.after(10, lambda: self._bring_to_front(dialog))
        dialog.grab_set()
        dialog.wait_window()
        return result["path"]

    @staticmethod
    def _name_tags(name, suffix):
        """The output name's tags in one set of brackets, as in Little Freddy:
        "_cropped_colour_720p" -> "Holiday [cropped_colour_720p]". Suffixes not
        starting with "_" (e.g. " (-16 LUFS)") are added as they are."""
        if suffix.startswith("_") and len(suffix) > 1:
            return f"{name} [{suffix[1:]}]"
        return f"{name}{suffix}"

    @staticmethod
    def _add_name_tag(stem, tag):
        """One more tag on a name made by _suffixed_output, inside its
        brackets ("Film [extracted]" + "0_eng" -> "Film [extracted_0_eng]");
        a name without them (typed by hand) gets "_tag" as before."""
        if stem.endswith("]") and " [" in stem:
            return f"{stem[:-1]}_{tag}]"
        return f"{stem}_{tag}"

    def _suffixed_output(self, input_path, suffix, ext=None):
        directory = self._get_output_dir(input_path)
        basename = os.path.basename(input_path)
        name, orig_ext = os.path.splitext(basename)
        return os.path.join(directory, f"{self._name_tags(name, suffix)}{ext if ext else orig_ext}")

    def _parse_timecode_to_seconds(self, text):
        text = text.strip()
        if not text:
            return None
        if ":" in text:
            fields = text.split(":")
            try:
                fields = [float(field) for field in fields]
            except ValueError:
                return None
            seconds = 0.0
            for field in fields:
                seconds = seconds * 60 + field
            return seconds
        try:
            return float(text)
        except ValueError:
            return None

    def _format_seconds_as_timecode(self, seconds):
        seconds = max(0.0, seconds)
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = seconds % 60
        return f"{hours:02d}:{minutes:02d}:{secs:05.2f}"

    def _get_media_duration_seconds(self, input_path):
        """Quick ffprobe duration query with window suppression."""
        if not self._ffprobe_path or not os.path.isfile(self._ffprobe_path):
            return None
        probe_cmd = [
            self._ffprobe_path,
            "-hide_banner",
            "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            input_path,
        ]
        try:
            result = subprocess.run(
                probe_cmd,
                capture_output=True,
                text=True,
                timeout=15,
                **SUBPROCESS_WINDOW_KWARGS
            )
        except Exception:
            return None
        try:
            return float(result.stdout.strip())
        except ValueError:
            return None

    def _probe_audio_tracks(self, input_path):
        """Return a list of audio streams in `0:a:N` order, each as
        {"language": str, "codec": str, "channels": int} -- used so multi-
        language files (e.g. dual Turkish/English) can be picked explicitly
        instead of relying on ffmpeg's default "best audio stream" guess."""
        if not self._ffprobe_path or not os.path.isfile(self._ffprobe_path):
            return []
        probe_cmd = [
            self._ffprobe_path, "-hide_banner", "-v", "error",
            "-select_streams", "a",
            "-show_entries", "stream=codec_name,channels,channel_layout,sample_rate:stream_tags=language,title",
            "-of", "json",
            input_path,
        ]
        try:
            result = subprocess.run(
                probe_cmd, capture_output=True, text=True, timeout=15,
                **SUBPROCESS_WINDOW_KWARGS
            )
            data = json.loads(result.stdout or "{}")
        except Exception:
            return []

        tracks = []
        for stream in data.get("streams", []):
            tags = stream.get("tags", {}) or {}
            language = tags.get("language", "und")
            title = tags.get("title", "")
            tracks.append({
                "language": language,
                "title": title,
                "codec": stream.get("codec_name", "?"),
                "channels": stream.get("channels", "?"),
                "layout": stream.get("channel_layout", ""),
                "sample_rate": stream.get("sample_rate"),
            })
        return tracks

    def _probe_full(self, input_path):
        """Full ffprobe format+stream dump as parsed JSON, or None on failure."""
        if not self._ffprobe_path or not os.path.isfile(self._ffprobe_path):
            return None
        probe_cmd = [
            self._ffprobe_path, "-hide_banner", "-v", "error",
            "-show_format", "-show_streams", "-of", "json",
            input_path,
        ]
        try:
            result = subprocess.run(
                probe_cmd, capture_output=True, text=True, timeout=20,
                **SUBPROCESS_WINDOW_KWARGS
            )
            return json.loads(result.stdout or "{}")
        except Exception:
            return None

    def _format_fps(self, r_frame_rate):
        try:
            num, den = r_frame_rate.split("/")
            den = float(den)
            return f"{(float(num) / den):.2f}" if den else "?"
        except Exception:
            return "?"

    @staticmethod
    def _no_wheel(slider):
        """Stop the mouse wheel moving a settings slider. CustomTkinter's sliders
        take the wheel, so a wheel turn with the pointer resting on one nudged it.
        Now the wheel scrolls the scrollable frame the slider is in, if any, and
        never moves the slider. Navigation sliders (time, scrubber) keep the wheel."""
        holder = slider.master
        while holder is not None and not isinstance(holder, ctk.CTkScrollableFrame):
            holder = holder.master
        page = holder._parent_canvas if holder is not None else None

        def scroll(event):
            if page is not None and page.yview() != (0.0, 1.0):
                if event.num in (4, 5):
                    page.yview_scroll(-1 if event.num == 4 else 1, "units")
                else:
                    page.yview_scroll(-int(event.delta / (6 if sys.platform.startswith("win") else 1)),
                                      "units")
            return "break"

        for sequence in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            slider._canvas.unbind(sequence)
            slider._canvas.bind(sequence, scroll)

    @staticmethod
    def _container_name(fmt, path):
        """The file's real container. ffprobe reads MP4, MOV, M4V, 3GP and the
        like with one reader and calls them all "QuickTime / MOV", so for those
        the brand written inside the file says which it is (and likewise the
        extension tells MKV from WebM)."""
        long_name = fmt.get("format_long_name") or fmt.get("format_name", "?")
        ext = os.path.splitext(path)[1].lower()
        if fmt.get("format_name", "").startswith("matroska"):
            return "WebM" if ext == ".webm" else "Matroska (MKV)"
        if not fmt.get("format_name", "").startswith("mov,"):
            return long_name
        brand = ((fmt.get("tags") or {}).get("major_brand") or "").strip().lower()
        if brand == "qt":
            name = "QuickTime (MOV)"
        elif brand.startswith("m4v"):
            name = "MPEG-4 video (M4V)"
        elif brand in ("m4a", "m4b", "m4p"):
            name = f"MPEG-4 audio ({brand.upper()})"
        elif brand.startswith("3gp") or brand.startswith("3ge") or brand.startswith("3gg"):
            name = "3GPP (3GP)"
        elif brand.startswith("3g2"):
            name = "3GPP2 (3G2)"
        elif brand in ("mjp2", "mj2s"):
            name = "Motion JPEG 2000 (MJ2)"
        elif brand:
            name = "MPEG-4 (MP4)"  # isom, iso2-iso9, mp41, mp42, avc1, dash, ...
        else:
            # No brand written: older files, so go by the extension.
            return {".mov": "QuickTime (MOV)", ".m4v": "MPEG-4 video (M4V)", ".3gp": "3GPP (3GP)",
                    ".m4a": "MPEG-4 audio (M4A)"}.get(ext, "MPEG-4 (MP4)" if ext == ".mp4" else long_name)
        return f"{name}, brand \"{brand}\""

    def _describe_media(self, path):
        """Human-readable multi-line summary of a media file's container/streams,
        used for the Audio Accessibility conversion report."""
        lines = [f"  Path: {path}"]
        if not os.path.isfile(path):
            lines.append("  (file not found)")
            return "\n".join(lines)

        data = self._probe_full(path)
        if not data:
            lines.append("  (unable to read details — ffprobe not available)")
            return "\n".join(lines)

        fmt = data.get("format", {}) or {}
        size = fmt.get("size")
        if size:
            try:
                lines.append(f"  Size: {int(size) / 1_000_000:.1f} MB")
            except (TypeError, ValueError):
                pass
        duration = fmt.get("duration")
        if duration:
            try:
                lines.append(f"  Duration: {self._format_seconds_as_timecode(float(duration))}")
            except (TypeError, ValueError):
                pass
        lines.append(f"  Container: {self._container_name(fmt, path)}")

        for stream in data.get("streams", []):
            codec_type = stream.get("codec_type")
            if codec_type == "video":
                lines.append(
                    f"  Video: {stream.get('codec_name', '?')}, "
                    f"{stream.get('width', '?')}x{stream.get('height', '?')}, "
                    f"{self._format_fps(stream.get('r_frame_rate', ''))} fps"
                )
            elif codec_type == "audio":
                tags = stream.get("tags", {}) or {}
                language = tags.get("language", "und")
                title = tags.get("title", "")
                title_part = f" \"{title}\"" if title else ""
                lines.append(
                    f"  Audio: {stream.get('codec_name', '?')}, {language}{title_part}, "
                    f"{stream.get('channels', '?')}ch, {stream.get('sample_rate', '?')}Hz"
                )
            elif codec_type == "subtitle":
                tags = stream.get("tags", {}) or {}
                language = tags.get("language", "und")
                lines.append(f"  Subtitle: {stream.get('codec_name', '?')} ({language})")

        return "\n".join(lines)

    def _build_remux_mp4_tab(self, parent):
        def cmd_builder(ffmpeg, inp, out, opts):
            return [
                ffmpeg, "-hide_banner", "-i", inp,
                "-map", "0:v:0", "-map", "0:a?",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
                out, "-y"
            ]

        def fallback_cmd_builder(ffmpeg, inp, out, opts):
            return [
                ffmpeg, "-hide_banner", "-i", inp,
                "-map", "0:v:0", "-map", "0:a?",
                "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                "-c:a", "aac", "-b:a", "192k", out, "-y"
            ]

        def confirm(input_path, opts):
            if os.path.splitext(input_path)[1].lower() == ".mp4":
                return messagebox.askyesno(
                    "Already MP4",
                    "This file is already in MP4 format.\n\n"
                    "Remuxing it again will just repackage its existing streams "
                    "into a new MP4 container.\n\n"
                    "Continue anyway?",
                )
            return True

        help_text = (
            "\u2139\ufe0f  Remux to MP4\n"
            "Copies video without re-encoding and converts audio to AAC for maximum compatibility.\n"
            "Copies the video without re-encoding while converting audio to AAC for broad compatibility.\n"
            "Use this to convert MKV / AVI / MOV / WMV / etc. into a standard, widely-compatible MP4.\n\n"
            "NOTE 1:\u26A0\uFE0F  Already-MP4 input: you'll be asked to confirm before it proceeds, since\n"
            "the existing streams will be repackaged and the audio will be converted to AAC.\n\n"
            "NOTE 2: \u26A0\uFE0F  If the video stream cannot be copied into MP4, it automatically retries\n"
            "with a full H.264/AAC re-encode instead of stopping at the error.\n\n"
            "\U0001F4CB FFmpeg command:\n"
            "ffmpeg -hide_banner -i input.mkv -map 0:v:0 -map 0:a? -c:v copy -c:a aac -b:a 256k output.mp4 -y\n\n"
            "Select a file above and click Run to begin.\n"
        )

        self._build_tool_panel(
            parent,
            help_text=help_text,
            cmd_builder=cmd_builder,
            fallback_cmd_builder=fallback_cmd_builder,
            confirm=confirm,
            output_namer=lambda inp, opts: self._suffixed_output(inp, "_remuxed", ".mp4"),
            output_filetypes=[("MP4 file", "*.mp4"), ("All files", "*.*")],
        )

    def _build_fix_tab(self, parent, mode):
        is_quick = mode == "quick"
        suffix = "_fixed" if is_quick else "_stubborn_fixed"

        def cmd_builder(ffmpeg, inp, out, opts):
            if is_quick:
                return [ffmpeg, "-hide_banner", "-i", inp,
                        "-map", "0:v:0", "-map", "0:a?",
                        "-c", "copy", out, "-y"]
            return [ffmpeg, "-hide_banner", "-i", inp,
                "-map", "0:v:0", "-map", "0:a?",
                "-c:v", "copy", "-c:a", "pcm_s16le", out, "-y"]

        if is_quick:
            help_text = (
                "\u2139\ufe0f  Quick Fix\n"
                "Remuxes your video into a new container, copying all streams instantly without re-encoding.\n"
                "Use this first for files that won't import or are lagging in DaVinci Resolve.\n\n"
                "\U0001F4CB FFmpeg command:\n"
                "ffmpeg.exe -hide_banner -i <input> -map 0:v:0 -map 0:a? -c copy <output> -y\n\n"
                "Select a file above and click Run to begin.\n"
            )
        else:
            help_text = (
                "\u2139\ufe0f  Stubborn Fix\n"
                "Same as Quick Fix but converts the audio track into raw, uncompressed PCM data.\n"
                "Use this when a file imports as video-only with a missing audio track -- PCM is universally accepted by DaVinci Resolve.\n\n"
                "\U0001F4CB FFmpeg command:\n"
                "ffmpeg.exe -hide_banner -i <input> -map 0:v:0 -map 0:a? -c:v copy -c:a pcm_s16le <output>.mov -y\n\n"
                "Select a file above and click Run to begin.\n"
            )

        self._build_tool_panel(
            parent,
            help_text=help_text,
            cmd_builder=cmd_builder,
            output_namer=lambda inp, opts: self._suffixed_output(
                inp, suffix, ext=".mov" if not is_quick else None
            ),
        )

    # ---- What the picture is (from Little Freddy 2.0) ----
    # A video often doesn't say which colour formula (matrix) it uses. Players then
    # assume BT.709 for HD and BT.601 for SD, but FFmpeg's converter assumes BT.601
    # for everything, so untagged HD (most films) came out with SD colours wherever
    # FFmpeg turned it into a picture (the Basic Video Editor's preview and Scopes,
    # Still Frame, Save Current Frame) or into RGB (the Gamma sliders): strong
    # colours were up to 11 levels out. A setparams at the very start of the chain
    # states what players assume; it has to come before the first scale, which is
    # where FFmpeg converts (after it, it did nothing). HDR (PQ / HLG, e.g. UHD
    # Blu-ray films) is converted to ordinary Rec.709 first, as ProRes Export's
    # "Convert to SDR" does, or it looks flat, grey and washed out.

    def _picture_facts(self, probe):
        """What the first video stream says about its picture (None where it says nothing)."""
        video = self._prores_first_video(probe)

        def known(value):
            return value if value and value not in ("unknown", "unspecified", "reserved") else None
        trc = known(video.get("color_transfer"))
        pix = video.get("pix_fmt") or ""
        dv = None
        for side in video.get("side_data_list") or []:
            if "dv_profile" in side:
                dv = side.get("dv_profile")
        return {
            "height": int(video.get("height") or 0),
            "fps": self._parse_rate(video.get("avg_frame_rate")) or self._parse_rate(video.get("r_frame_rate")) or 0,
            "matrix": known(video.get("color_space")),
            "primaries": known(video.get("color_primaries")),
            "trc": trc,
            "hdr": trc if trc in self._HDR_TRANSFERS else None,
            "range": "pc" if video.get("color_range") == "pc" or pix.startswith("yuvj") else "tv",
            "pix": pix,
            "dv": dv,
        }

    def _picture_facts_for(self, path):
        """_picture_facts for a file, read once (cached by path and change time)."""
        try:
            key = (path, os.path.getmtime(path))
        except OSError:
            key = (path, None)
        cache = getattr(self, "_facts_cache", None)
        if cache is None:
            cache = self._facts_cache = {}
        if key not in cache:
            cache[key] = self._picture_facts(self._probe_full(path) or {})
        return cache[key]

    def _assumed_matrix(self, facts):
        """The video's colour formula: as stated, or what players assume."""
        if facts.get("matrix") in self._KNOWN_MATRICES + ("bt2020c",):
            return facts["matrix"]
        h = facts.get("height") or 0
        if h > 576:
            return "bt709"
        return "bt470bg" if h == 576 or abs((facts.get("fps") or 0) - 25) < 0.1 else "smpte170m"  # PAL or NTSC

    def _label_filter(self, facts):
        """setparams for the colour labels the video doesn't state ('' if it
        states them all, or it's HDR: _tonemap_filter() then does everything)."""
        if not facts.get("height") or facts.get("hdr"):
            return ""
        m = self._assumed_matrix(facts)
        sd = m in ("smpte170m", "bt470bg")
        labels = []
        if facts.get("matrix") not in self._KNOWN_MATRICES + ("bt2020c",):
            labels.append(f"colorspace={m}")
        if not facts.get("primaries"):
            labels.append(f"color_primaries={m if sd else ('bt2020' if m.startswith('bt2020') else 'bt709')}")
        if not facts.get("trc"):
            labels.append(f"color_trc={'smpte170m' if sd else 'bt709'}")
        if not labels:
            return ""
        return "setparams=" + ":".join(labels + [f"range={facts.get('range') or 'tv'}"])

    def _tonemap_filter(self, facts):
        """HDR -> SDR (Rec.709) for an HDR video ('' if it isn't HDR, or this
        FFmpeg can't). hable, as ProRes Export: measured against VLC on an HDR10
        film in Little Freddy, it matched within a few levels (mobius was far too
        bright). 10-bit out, so the edits after it keep their precision."""
        if not facts.get("hdr") or not (self._ffmpeg_has_filter("zscale") and self._ffmpeg_has_filter("tonemap")):
            return ""
        chain = (f"zscale=tin={facts['hdr']}:pin=bt2020:min=bt2020nc:rin={facts.get('range') or 'tv'}:"
                 "t=linear:p=bt2020:npl=100,format=gbrpf32le,zscale=p=bt709,"
                 "tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p10le")
        if self._ffmpeg_has_filter("sidedata"):
            # The HDR brightness information goes too: left in, a player or TV can
            # take the new (SDR) file for HDR and show it wrongly.
            chain += (",sidedata=mode=delete:type=MASTERING_DISPLAY_METADATA,"
                      "sidedata=mode=delete:type=CONTENT_LIGHT_LEVEL")
        return chain

    # Tags for a file whose picture was converted from HDR.
    _SDR_TAGS = ["-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709"]

    def _source_filters(self, facts, tonemap=True):
        """The start of a re-encode's -vf chain, putting the picture in plain
        terms before any edit (a list): the colour labels, then HDR -> SDR, or
        full range (phones, screen recordings) -> TV range, so Contrast and the
        Shadows (which work between TV black and white) act on the right scale."""
        parts = []
        if self._label_filter(facts):
            parts.append(self._label_filter(facts))
        hdr = self._tonemap_filter(facts) if tonemap else ""
        if hdr:
            parts.append(hdr)
        elif facts.get("range") == "pc" and not facts.get("hdr"):
            parts.append("scale=in_range=pc:out_range=tv"
                         + (",format=yuv420p" if (facts.get("pix") or "").startswith("yuvj") else ""))
        return parts

    def _sd_to_hd_filter(self, facts, out_h, always=False):
        """SD (BT.601) colours converted to HD's BT.709, which every player
        assumes for HD, when an SD video is made HD (taller than 576), or
        `always` ('' otherwise). fast=1 converts the colour formula only, as
        SD-to-HD conversion normally does: the full conversion also remaps the
        colour gamut and clipped strong colours (21 levels out on a test
        pattern; fast: 0.6)."""
        m = self._assumed_matrix(facts)
        if facts.get("hdr") or not facts.get("height") or m not in ("smpte170m", "bt470bg"):
            return ""
        if not always and (out_h or 0) <= 576:
            return ""
        return f"colorspace=all=bt709:iall={m}:fast=1"

    def _picture_filters(self, facts, jpeg=False):
        """-vf for a frame turned into a picture ('' for none): the labels and
        HDR -> SDR. A JPEG is always read back as BT.601 YCbCr, but FFmpeg
        writes the video's own values into it, so for JPEG the picture is also
        converted to BT.601 full range (4:4:4: no colour detail lost)."""
        parts = []
        if self._label_filter(facts):
            parts.append(self._label_filter(facts))
        if self._tonemap_filter(facts):
            parts.append(self._tonemap_filter(facts))
        if jpeg:
            parts.append("scale=out_color_matrix=bt601:out_range=pc,format=yuvj444p")
        return ",".join(parts)

    def _picture_notes(self, facts, tonemapped=False, sd_to_hd=False, kept_hdr=False):
        """Log lines on what was done to the picture's colours."""
        notes = []
        if tonemapped:
            notes.append(f"Colour: HDR ({facts['hdr']}) converted to SDR (Rec.709).\n")
        elif kept_hdr:
            notes.append(f"Colour: HDR ({facts['hdr']}) kept (H.265); choose H.264 for an SDR copy.\n")
        elif facts.get("hdr"):
            notes.append("Colour: HDR, but this FFmpeg can't convert it (needs zscale and tonemap).\n")
        if facts.get("height") and not facts.get("hdr") and facts.get("matrix") not in self._KNOWN_MATRICES + ("bt2020c",):
            notes.append(f"Colour: the video doesn't state its colour formula -- read as "
                         f"{self._assumed_matrix(facts)}, as players do.\n")
        if facts.get("range") == "pc" and not facts.get("hdr"):
            notes.append("Colour: full range, converted to TV range.\n")
        if sd_to_hd:
            notes.append("Colour: SD colours (BT.601) converted to HD's BT.709.\n")
        if facts.get("dv") == 5:
            notes.append("\u26a0 Dolby Vision profile 5: FFmpeg can't convert its colours here, "
                         "so the picture will look wrong (green / purple).\n")
        return notes

    # ---- Scaling helpers (shared by Proxy Creator and Video Scaler) ----

    @staticmethod
    def _scale_short_side(n, flags=None):
        """Scale filter that sets the SHORT side to n and keeps the aspect
        ratio, so "720p" works for landscape and portrait alike. The -2 keeps
        the other side even, which H.264/H.265 require."""
        suffix = f":flags={flags}" if flags else ""
        return f"scale='if(gte(iw,ih),-2,{n})':'if(gte(iw,ih),{n},-2)'{suffix}"

    @staticmethod
    def _scale_fraction(divisor, flags=None):
        """Scale filter for 1/divisor of the size, rounded down to even numbers
        (plain iw/4 can give an odd width, e.g. 1366/4, which libx264 rejects)."""
        suffix = f":flags={flags}" if flags else ""
        d2 = divisor * 2
        return f"scale=trunc(iw/{d2})*2:trunc(ih/{d2})*2{suffix}"

    @staticmethod
    def _even(value):
        """Nearest even integer, minimum 2 -- mirrors ffmpeg's -2 rounding."""
        return max(2, int(round(value / 2.0)) * 2)

    def _display_size(self, probe):
        """(width, height) of the first video stream as it will be SHOWN --
        swapped for phone footage tagged with a 90/270 degree rotation, since
        ffmpeg auto-rotates before scaling. None if unknown."""
        video = self._prores_first_video(probe)
        w, h = video.get("width"), video.get("height")
        if not w or not h:
            return None
        rotation = 0
        for side in video.get("side_data_list", []) or []:
            if "rotation" in side:
                rotation = side.get("rotation") or 0
        if not rotation:
            rotation = (video.get("tags", {}) or {}).get("rotate", 0)
        try:
            if int(float(rotation)) % 180:
                w, h = h, w
        except (TypeError, ValueError):
            pass
        return int(w), int(h)

    def _build_proxy_tab(self, parent):
        SCALES = {
            "Half (1/2)": self._scale_fraction(2),
            "Quarter (1/4)": self._scale_fraction(4),
            "720p": self._scale_short_side(720),
            "480p": self._scale_short_side(480),
        }

        def options_builder(frame, opts, on_change):
            # Same width as the Input/Output File labels, so the menu lines up with their boxes.
            ctk.CTkLabel(frame, text="Resolution:", width=80, anchor="w").pack(side="left", padx=(0, 5))
            opts["resolution"] = ctk.StringVar(value="Half (1/2)")
            ctk.CTkOptionMenu(
                frame, variable=opts["resolution"], values=list(SCALES.keys()), width=130
            ).pack(side="left", padx=(0, 15))

            ctk.CTkLabel(frame, text="Codec:", anchor="w").pack(side="left", padx=(0, 5))
            opts["codec"] = ctk.StringVar(value="H.264")
            self._codec_menu(frame, opts["codec"], width=170).pack(side="left", padx=(0, 15))

            ctk.CTkLabel(frame, text="Quality (CRF):", anchor="w").pack(side="left", padx=(0, 5))
            crf_label = ctk.CTkLabel(frame, text="23", width=30)
            opts["crf"] = ctk.IntVar(value=23)

            def on_crf_change(value):
                opts["crf"].set(int(value))
                crf_label.configure(text=str(int(value)))

            crf_slider = ctk.CTkSlider(frame, from_=18, to=28, number_of_steps=10,
                                        command=on_crf_change)
            crf_slider.set(23)
            self._no_wheel(crf_slider)
            crf_slider.pack(side="left", fill="x", expand=True, padx=(0, 5))
            crf_label.pack(side="right", padx=(5, 0))

        def cmd_builder(ffmpeg, inp, out, opts):
            facts = self._picture_facts_for(inp)
            filters = self._source_filters(facts) + [SCALES[opts["resolution"].get()]]
            # The proxy is always tagged Rec.709, so SD (BT.601) colours are
            # converted to it whatever the size.
            sd = self._sd_to_hd_filter(facts, None, always=True)
            if sd:
                filters.append(sd)
            filters.append("format=yuv420p")
            opts["_notes"] = self._picture_notes(facts, tonemapped=bool(self._tonemap_filter(facts)),
                                                 sd_to_hd=bool(sd))
            return [
                ffmpeg, "-hide_banner", "-i", inp,
                "-vf", ",".join(filters),
                *self._video_encoder_args(opts["codec"].get(), opts["crf"].get(), "fast"),
                "-colorspace", "bt709",
                "-color_trc", "bt709",
                "-color_primaries", "bt709",
                "-c:a", "pcm_s16le",
                out, "-y"
            ]

        self._build_tool_panel(
            parent,
            help_text="ℹ️  Proxy Creator\nCreates a lightweight proxy with Rec.709 color tracking.\n"
                      "Creates a lightweight, lower-resolution copy of your footage for smooth editing in DaVinci Resolve.\n"
                      "Resolve edits using the proxy, then switches back to the full-quality original at export \u2014 no quality loss.\n\n"
                      "Optimisations Applied:\n"
                      "  - NVIDIA GPU: if this PC has an NVIDIA graphics card FFmpeg can use, the Codec menu also offers H.264 / H.265 (NVIDIA GPU), about 3x faster but with bigger files at the same quality.\n"
                      "  - Rec.709 Gamma Standardisation: Prevents proxies from appearing washed out or darker than the source footage.\n"
                      "  - True Colours: HDR footage is converted to SDR (Rec.709); SD (BT.601) colours are converted to Rec.709; "
                      "video that doesn't state its colour formula is read the way players read it; full range is made TV range.\n"
                      "  - Lossless PCM Audio Transcoding: Replaces heavy movie codecs with uncompressed 16-bit streams to stop timeline scrubbing lag and sync errors.\n"
                      "  - Aspect-Safe Sizing: 720p/480p set the short side, so portrait and non-16:9 footage isn't squashed; sizes are kept even for the encoder.\n\n"
                      "ℹ️  FFmpeg command:\n"
                      "ffmpeg.exe -hide_banner -i <input> -vf scale=trunc(iw/4)*2:trunc(ih/4)*2,format=yuv420p -c:v libx264 -crf 23 -colorspace bt709 -color_trc bt709 -color_primaries bt709 -c:a pcm_s16le <output>.mov -y\n",

            cmd_builder=cmd_builder,
            output_namer=lambda inp, opts: self._suffixed_output(inp, "_proxy", ext=".mov"),
            options_builder=options_builder,
            output_filetypes=[("MOV files", "*.mov"), ("All files", "*.*")],
        )

    # ---- Video Scaler ----

    # label -> (kind, value): "short" = short side in pixels, "frac" = 1/value
    # of the size, "custom" = the width/height boxes.
    _SCALER_PRESETS = {
        "2160p (4K)": ("short", 2160),
        "1440p": ("short", 1440),
        "1080p": ("short", 1080),
        "720p": ("short", 720),
        "480p": ("short", 480),
        "360p": ("short", 360),
        "50%": ("frac", 2),
        "25%": ("frac", 4),
        "Custom size": ("custom", None),
    }
    _SCALER_FIT_MODES = [
        "Fit inside (keep aspect)",
        "Fit + pad to exact size",
        "Crop to fill exact size",
        "Stretch to exact size",
    ]
    # Containers that take H.264/H.265 plus the source's audio as-is;
    # anything else (webm, avi, wmv...) goes to MKV, which accepts almost any audio.
    _SCALER_KEEP_EXTS = (".mp4", ".m4v", ".mov", ".mkv")

    def _scaler_custom_dims(self, opts):
        """(width, height, error) from the Custom boxes; blank means auto.
        Values are rounded to even numbers for the encoder."""
        dims = []
        for key, name in (("custom_w", "Width"), ("custom_h", "Height")):
            text = opts[key].get().strip()
            if not text:
                dims.append(None)
                continue
            try:
                value = int(text)
            except ValueError:
                return None, None, f"{name} must be a whole number of pixels."
            if not 16 <= value <= 8192:
                return None, None, f"{name} must be between 16 and 8192 pixels."
            dims.append(self._even(value))
        w, h = dims
        if w is None and h is None:
            return None, None, "Enter a width, a height, or both."
        if (w is None or h is None) and opts["fit_mode"].get() != self._SCALER_FIT_MODES[0]:
            return None, None, f"\"{opts['fit_mode'].get()}\" needs both a width and a height."
        return w, h, None

    def _scaler_filter(self, opts):
        """The scale part of the -vf chain for the current settings."""
        kind, value = self._SCALER_PRESETS[opts["preset"].get()]
        if kind == "short":
            return self._scale_short_side(value, "lanczos")
        if kind == "frac":
            return self._scale_fraction(value, "lanczos")

        w, h, _error = self._scaler_custom_dims(opts)
        if w is None:
            return f"scale=-2:{h}:flags=lanczos"
        if h is None:
            return f"scale={w}:-2:flags=lanczos"
        mode = self._SCALER_FIT_MODES.index(opts["fit_mode"].get())
        if mode == 0:
            return (f"scale={w}:{h}:force_original_aspect_ratio=decrease:"
                    f"force_divisible_by=2:flags=lanczos")
        if mode == 1:
            return (f"scale={w}:{h}:force_original_aspect_ratio=decrease:"
                    f"force_divisible_by=2:flags=lanczos,"
                    f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color=black,setsar=1")
        if mode == 2:
            return (f"scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,"
                    f"crop={w}:{h},setsar=1")
        return f"scale={w}:{h}:flags=lanczos,setsar=1"

    def _scaler_output_size(self, src, opts):
        """Predicted (width, height) for a source of display size src, mirroring
        _scaler_filter. None if the settings are incomplete."""
        src_w, src_h = src
        kind, value = self._SCALER_PRESETS[opts["preset"].get()]
        if kind == "short":
            if src_w >= src_h:
                return self._even(src_w * value / src_h), value
            return value, self._even(src_h * value / src_w)
        if kind == "frac":
            return max(2, src_w // (2 * value) * 2), max(2, src_h // (2 * value) * 2)

        w, h, error = self._scaler_custom_dims(opts)
        if error:
            return None
        if w is None:
            return self._even(src_w * h / src_h), h
        if h is None:
            return w, self._even(src_h * w / src_w)
        if opts["fit_mode"].get() == self._SCALER_FIT_MODES[0]:
            # Same steps as ffmpeg's force_original_aspect_ratio=decrease with
            # force_divisible_by=2: round to the nearest even number, take the
            # smaller box, then floor to even.
            fit_w = min(w, (h * src_w + src_h) // (2 * src_h) * 2)
            fit_h = min(h, (w * src_h + src_w) // (2 * src_w) * 2)
            return max(2, fit_w // 2 * 2), max(2, fit_h // 2 * 2)
        return w, h

    def _scaler_output_path(self, inp, opts):
        kind, value = self._SCALER_PRESETS[opts["preset"].get()]
        if kind == "short":
            tag = f"_{value}p"
        elif kind == "frac":
            tag = f"_{100 // value}pc"
        else:
            w, h, error = self._scaler_custom_dims(opts)
            tag = "_scaled" if error else f"_{w or 'auto'}x{h or 'auto'}"
        ext = os.path.splitext(inp)[1].lower()
        return self._suffixed_output(
            inp, tag, ext=None if ext in self._SCALER_KEEP_EXTS else ".mkv"
        )

    def _build_scaler_tab(self, parent):
        probe_cache = {}

        def options_builder(frame, opts, on_change):
            # Row 1: encoding
            row_codec = ctk.CTkFrame(frame, fg_color="transparent")
            row_codec.pack(fill="x")
            # Same width as the Input/Output File labels, so the menu lines up with their boxes.
            ctk.CTkLabel(row_codec, text="Codec:", width=80, anchor="w").pack(side="left", padx=(0, 5))
            opts["codec"] = ctk.StringVar(value="H.264")
            self._codec_menu(row_codec, opts["codec"], width=170).pack(side="left", padx=(0, 15))

            ctk.CTkLabel(row_codec, text="Quality (CRF):", anchor="w").pack(side="left", padx=(0, 5))
            crf_label = ctk.CTkLabel(row_codec, text="20", width=30)
            opts["crf"] = ctk.IntVar(value=20)

            def on_crf_change(value):
                opts["crf"].set(int(value))
                crf_label.configure(text=str(int(value)))

            crf_slider = ctk.CTkSlider(row_codec, from_=16, to=30, number_of_steps=14,
                                       command=on_crf_change)
            crf_slider.set(20)
            self._no_wheel(crf_slider)
            crf_slider.pack(side="left", fill="x", expand=True, padx=(0, 5))
            crf_label.pack(side="right", padx=(5, 0))

            # Row 2: size
            row_size = ctk.CTkFrame(frame, fg_color="transparent")
            row_size.pack(fill="x", pady=(8, 0))
            ctk.CTkLabel(row_size, text="Resolution:", width=80, anchor="w").pack(side="left", padx=(0, 5))
            opts["preset"] = ctk.StringVar(value="1080p")
            ctk.CTkOptionMenu(
                row_size, variable=opts["preset"], values=list(self._SCALER_PRESETS.keys()), width=130
            ).pack(side="left", padx=(0, 15))

            opts["custom_w"] = ctk.StringVar(value="1920")
            opts["custom_h"] = ctk.StringVar(value="1080")
            ctk.CTkLabel(row_size, text="Custom:", anchor="w").pack(side="left", padx=(0, 5))
            w_entry = ctk.CTkEntry(row_size, textvariable=opts["custom_w"], width=64, placeholder_text="auto")
            w_entry.pack(side="left")
            ctk.CTkLabel(row_size, text="×").pack(side="left", padx=4)
            h_entry = ctk.CTkEntry(row_size, textvariable=opts["custom_h"], width=64, placeholder_text="auto")
            h_entry.pack(side="left", padx=(0, 15))

            opts["fit_mode"] = ctk.StringVar(value=self._SCALER_FIT_MODES[0])
            fit_menu = ctk.CTkOptionMenu(
                row_size, variable=opts["fit_mode"], values=self._SCALER_FIT_MODES, width=200
            )
            fit_menu.pack(side="left")

            # Row 3: scale slider. The centre is ×1 (the source size); left
            # shrinks down to ×0.3, right enlarges up to ×3. Only enabled for
            # "Custom size"; moving it fills the boxes from the source's size.
            row_scale = ctk.CTkFrame(frame, fg_color="transparent")
            row_scale.pack(fill="x", pady=(8, 0))
            ctk.CTkLabel(row_scale, text="Scale:", width=80, anchor="w").pack(side="left", padx=(0, 5))
            scale_min_label = ctk.CTkLabel(row_scale, text="×0.3", text_color=MUTED)
            scale_min_label.pack(side="left", padx=(0, 5))
            scale_label = ctk.CTkLabel(row_scale, text="×1.00", width=45)
            scale_state = {"factor": 1.0, "active": False, "applying": False}

            def position_to_factor(pos):
                # Each half of the slider has its own range (0.3–1 and 1–3),
                # so ×1 sits in the middle. Rounded to steps of 0.05.
                raw = 1 + 0.7 * pos if pos < 0 else 1 + 2 * pos
                return round(round(raw / 0.05) * 0.05, 2)

            def apply_scale():
                """Fill the Custom boxes with source size × factor."""
                if scale_state["applying"]:
                    # Writing a box refreshes the output name, which calls
                    # on_input and lands back here; the outer call finishes the job.
                    return
                probe = probe_cache.get(opts.get("_current_input"))
                src = self._display_size(probe) if probe else None
                if src is None:
                    return
                factor = scale_state["factor"]
                scale_state["applying"] = True
                try:
                    opts["custom_w"].set(str(self._even(src[0] * factor)))
                    opts["custom_h"].set(str(self._even(src[1] * factor)))
                finally:
                    scale_state["applying"] = False

            def on_scale_change(pos):
                factor = position_to_factor(pos)
                scale_state["factor"] = factor
                scale_state["active"] = True
                scale_label.configure(text=f"×{factor:.2f}")
                apply_scale()

            def reset_scale():
                scale_state.update(factor=1.0, active=False)
                scale_slider.set(0)
                scale_label.configure(text="×1.00")

            scale_slider = ctk.CTkSlider(row_scale, from_=-1, to=1, number_of_steps=280,
                                         command=on_scale_change)
            scale_slider.set(0)
            self._no_wheel(scale_slider)
            scale_slider.pack(side="left", fill="x", expand=True, padx=(0, 5))
            scale_max_label = ctk.CTkLabel(row_scale, text="×3", text_color=MUTED)
            scale_max_label.pack(side="left", padx=(5, 0))
            scale_label.pack(side="right", padx=(5, 0))

            # Row 4: source -> output preview
            opts["size_label"] = ctk.CTkLabel(
                frame, text="Output size: select a file.", anchor="w",
                text_color=MUTED,
            )
            opts["size_label"].pack(fill="x", padx=(85, 0), pady=(6, 0))

            def show_sizes(*_args):
                probe = probe_cache.get(opts.get("_current_input"))
                if probe is None:
                    return
                src = self._display_size(probe)
                if src is None:
                    opts["size_label"].configure(
                        text="Output size: unknown (couldn't read the video's resolution).",
                        text_color=MUTED)
                    return
                out = self._scaler_output_size(src, opts)
                text = f"Source: {src[0]}×{src[1]}   →   Output: "
                if out is None:
                    opts["size_label"].configure(text=text + "check the custom size.",
                                                 text_color=AMBER)
                elif out[0] * out[1] > src[0] * src[1]:
                    opts["size_label"].configure(
                        text=text + f"{out[0]}×{out[1]}   ⚠ larger than the source "
                                    "— upscaling makes a bigger file but adds no detail",
                        text_color=AMBER)
                else:
                    opts["size_label"].configure(text=text + f"{out[0]}×{out[1]}",
                                                 text_color=MUTED)

            def on_input(input_path):
                is_new_file = input_path != opts.get("_current_input")
                opts["_current_input"] = input_path
                if input_path in probe_cache:
                    if scale_state["active"] and is_new_file:
                        apply_scale()
                    show_sizes()
                    return
                opts["size_label"].configure(text="Output size: reading file...",
                                             text_color=MUTED)

                def worker():
                    probe = self._probe_full(input_path) or {}

                    def done():
                        probe_cache[input_path] = probe
                        if opts.get("_current_input") == input_path:
                            # A new file keeps the chosen scale, sized to its own resolution.
                            if scale_state["active"]:
                                apply_scale()
                            show_sizes()
                    self._run_on_main(done)
                threading.Thread(target=worker, daemon=True).start()

            def on_box_typed(*_args):
                # Typing a size by hand, or picking a preset, takes over from
                # the slider, so it goes back to ×1.
                if scale_state["active"] and not scale_state["applying"]:
                    reset_scale()

            def on_setting_change(*_args):
                is_custom = self._SCALER_PRESETS[opts["preset"].get()][0] == "custom"
                if not is_custom and scale_state["active"]:
                    reset_scale()
                state = "normal" if is_custom else "disabled"
                entry_text = TEXT if is_custom else DISABLED
                w_entry.configure(state=state, text_color=entry_text)
                h_entry.configure(state=state, text_color=entry_text)
                fit_menu.configure(state=state)
                # A disabled CTkSlider keeps its colours, so grey it out by hand.
                scale_slider.configure(
                    state=state,
                    progress_color=BLUE if is_custom else BORDER,
                    button_color=BLUE if is_custom else DISABLED,
                    button_hover_color=BLUE_HOVER if is_custom else DISABLED,
                )
                scale_label.configure(text_color=TEXT if is_custom else DISABLED)
                for end_label in (scale_min_label, scale_max_label):
                    end_label.configure(text_color=MUTED if is_custom else DISABLED)
                show_sizes()
                on_change()  # refresh the suggested output name (_720p, _50pc...)

            opts["_input_change_callbacks"].append(on_input)
            for key in ("custom_w", "custom_h"):
                opts[key].trace_add("write", on_box_typed)
            for key in ("preset", "custom_w", "custom_h", "fit_mode"):
                opts[key].trace_add("write", on_setting_change)
            on_setting_change()

        def get_probe(inp):
            if inp not in probe_cache:
                probe_cache[inp] = self._probe_full(inp) or {}
            return probe_cache[inp]

        def validate(input_path, opts):
            if self._SCALER_PRESETS[opts["preset"].get()][0] == "custom":
                return self._scaler_custom_dims(opts)[2]
            return None

        def confirm(input_path, opts):
            src = self._display_size(get_probe(input_path))
            out = self._scaler_output_size(src, opts) if src else None
            if src and out and out[0] * out[1] > src[0] * src[1]:
                title = "Upscale?"
                self._center_next_messagebox(title)
                return messagebox.askyesno(
                    title,
                    f"The output ({out[0]}×{out[1]}) is larger than the source "
                    f"({src[0]}×{src[1]}).\n\n"
                    "Upscaling makes a bigger file but can't add detail that isn't there.\n\n"
                    "Continue anyway?",
                )
            return True

        def cmd_builder(ffmpeg, inp, out, opts):
            is_h264 = self._is_h264(opts["codec"].get())
            facts = self._picture_facts(get_probe(inp))
            # H.265 can carry HDR, so it keeps it; H.264 (8-bit) gets an SDR picture.
            keep_hdr = bool(facts.get("hdr")) and not is_h264
            filters = self._source_filters(facts, tonemap=not keep_hdr) + [self._scaler_filter(opts)]
            src = self._display_size(get_probe(inp))
            size = self._scaler_output_size(src, opts) if src else None
            sd = self._sd_to_hd_filter(facts, size[1] if size else 0)
            if sd:
                filters.append(sd)
            if is_h264:
                # 8-bit 4:2:0 plays everywhere; H.265 keeps the source's
                # bit depth so 10-bit/HDR footage doesn't band.
                filters.append("format=yuv420p")
            vf = ",".join(filters)
            tonemapped = not keep_hdr and bool(self._tonemap_filter(facts))
            opts["_notes"] = self._picture_notes(facts, tonemapped=tonemapped, sd_to_hd=bool(sd),
                                                 kept_hdr=keep_hdr)
            cmd = [
                ffmpeg, "-hide_banner", "-i", inp,
                "-map", "0:v:0", "-map", "0:a?", "-map_metadata", "0",
                "-vf", vf,
                *self._video_encoder_args(opts["codec"].get(), opts["crf"].get(), "medium"),
                *(self._SDR_TAGS if tonemapped else []),
            ]
            ext = os.path.splitext(out)[1].lower()
            if not is_h264 and ext in (".mp4", ".m4v", ".mov"):
                cmd += ["-tag:v", "hvc1"]  # lets Apple devices play H.265
            cmd += ["-c:a", "copy"]
            if ext in (".mp4", ".m4v", ".mov"):
                cmd += ["-movflags", "+faststart"]
            return cmd + [out, "-y"]

        self._build_tool_panel(
            parent,
            help_text="ℹ️  Video Scaler\n"
                "Resizes a video to a new resolution for sharing, uploading or saving space.\n\n"
                "Options:\n"
                "  - Resolution presets (2160p...360p) set the SHORT side, so portrait phone video is handled correctly "
                "(720p of a vertical video is 720×1280).\n"
                "  - 50% / 25% shrink both sides by that amount.\n"
                "  - Custom size: fill in width, height or both (blank = auto). With both filled in, choose how to fit:\n"
                "      Fit inside — keeps the shape, fits within the box.\n"
                "      Fit + pad — exact size, with black bars where the shape differs.\n"
                "      Crop to fill — exact size, trimming the overflow (good for 1080×1920 social video).\n"
                "      Stretch — exact size, distorting the picture.\n"
                "  - Scale slider: centre is ×1 (the source size). Slide left to shrink (down to ×0.3) or right to "
                "enlarge (up to ×3). Available with Custom size; it fills in the width and height for you.\n"
                "  - Quality (CRF): lower = better quality and bigger file. 18–22 is a good range.\n\n"
                "Optimisations Applied:\n"
                "  - NVIDIA GPU: if this PC has an NVIDIA graphics card FFmpeg can use, the Codec menu also offers H.264 / H.265 (NVIDIA GPU), about 3x faster but with bigger files at the same quality.\n"
                "  - Lanczos scaling for the sharpest result.\n"
                "  - Sizes kept even, as H.264/H.265 require.\n"
                "  - Rotated phone footage is sized by how it looks, not how it's stored.\n"
                "  - True Colours: HDR footage is converted to SDR (Rec.709) for H.264 and kept as HDR for H.265; "
                "SD (BT.601) video made HD gets HD's Rec.709 colours; video that doesn't state its colour formula "
                "is read the way players read it; full range is made TV range.\n"
                "  - All audio tracks copied untouched (fast, no quality loss). Subtitles are not copied.\n"
                "  - Warns before upscaling.\n\n"
                "ℹ️  FFmpeg command (720p, H.264):\n"
                "ffmpeg.exe -hide_banner -i <input> -map 0:v:0 -map 0:a? -map_metadata 0 "
                "-vf scale='if(gte(iw,ih),-2,720)':'if(gte(iw,ih),720,-2)':flags=lanczos,format=yuv420p "
                "-c:v libx264 -crf 20 -preset medium -c:a copy -movflags +faststart <output>.mp4 -y\n\n"
                "Select a file above and click Run to begin.\n",
            cmd_builder=cmd_builder,
            output_namer=self._scaler_output_path,
            options_builder=options_builder,
            validate=validate,
            confirm=confirm,
        )

    # ---- Basic Video Editor (crop, stretch, resize, gamma, basics) ----

    _CROP_STEP = 2               # pixels trimmed from EACH side per arrow tap (keeps sizes even)
    _CROP_MAX_FRACTION = 0.25    # at most a quarter off each side, i.e. a stretch of up to ×2
    _CROP_PREVIEW = (512, 384)   # largest preview picture (about as tall as the colour sliders beside it)
    _CROP_PREVIEW_BG = "#ffffff"  # under the checkerboard (only shows at the border)
    _CROP_CHECKER = ("#ffffff", "#dcdcdc")  # pale "transparent" squares, so black edges stand out
    # Colour sliders: (key, label, colour of the filled part, lowest, highest).
    # The ranges cover the useful part only (from Little Freddy 2.0, 21 October;
    # Adrian: Brightness went to 100 but the useful range is about 10, so the
    # useful part was cramped): Gamma -60..+60, the Basics and Shadows -30..+30,
    # so each step is a wider move of the mouse. A step still does what it did
    # (Brightness +10 is the same as before). Shown values become FFmpeg
    # settings in _colour_settings().
    _GAMMA_SLIDERS = (("r", "Red", "#ef4444", -60, 60),
                      ("g", "Green", "#22c55e", -60, 60),
                      ("b", "Blue", "#3b82f6", -60, 60))
    _BASICS_SLIDERS = (("brightness", "Brightness", "#d9dce6", -30, 30),
                       ("contrast", "Contrast", "#d9dce6", -30, 30),
                       ("saturation", "Saturation", "#d9dce6", -30, 30))

    @staticmethod
    def _colour_settings(colour):
        """Slider values -> (gamma r, g, b, brightness, contrast, saturation)
        as FFmpeg uses them. Gamma 1 + v/100 (0.4 to 1.6 on the slider, above 1 = lighter);
        brightness v/200 (-0.5 to +0.5); contrast 2^(v/100), the steepness of
        the contrast curve at its pivot (0.5 to 2, 1 = none); saturation
        1 + v/100 (0 = black and white, up to 2)."""
        return (1 + colour["r"] / 100, 1 + colour["g"] / 100, 1 + colour["b"] / 100,
                colour["brightness"] / 200, 2 ** (colour["contrast"] / 100),
                1 + colour["saturation"] / 100)

    # Contrast is an S-curve on the luma, not eq's straight line about mid-grey:
    # black and white stay put and the curve pivots on the video's own average
    # level (_measure_pivot), so a dark film gets darker darks and lighter
    # lights instead of just getting darker (eq's contrast behaved like
    # Brightness on dark films). x and the result are 0..1 (black..white).
    @staticmethod
    def _contrast_curve(x, pivot, k):
        if x < pivot:
            return pivot * (x / pivot) ** k
        return 1 - (1 - pivot) * ((1 - x) / (1 - pivot)) ** k

    @classmethod
    def _contrast_filter(cls, pivot, k):
        """lutyuv for _contrast_curve. minval/maxval are the luma's black and
        white levels (16/235 for most video), so it fits any range or bit depth."""
        return cls._luma_filter(pivot, k, ())

    # Shadows (Basic Video Editor; from Little Freddy 2.0): like DaVinci Resolve's
    # zone controls, each slider lifts (+) or deepens (-) one band of the
    # brightness range: Deep blacks the darkest quarter, Low mids the next
    # quarter. Each band gets a smooth bump that is zero (and flat) at the band's
    # top edge, so the curve has no corners (which can show as banding); black
    # and white stay put, the other bands are untouched, and only brightness
    # (luma) changes, so colours stay true.
    #   - Deep blacks: t(1-t)^3, which starts working right from black and is
    #     strongest a quarter of the way up the band (about 6% of the range).
    #     (A symmetric sin^2 bump, tried first in Freddy, peaked at 12.5% and
    #     changed the lower mids more than the deep blacks.)
    #   - Low mids: sin^2, strongest in the band's middle.
    # Each slider's full strength is 10% short of the point where a shade could
    # overtake a lighter one, so near black there is more room to lift than
    # to deepen.
    _ZONES = (("deep", 0.0, 0.25, "low"), ("lowmid", 0.25, 0.5, "middle"))
    # Per shape: (peak of the bump's raw form, steepest rise, steepest fall), in band units.
    _ZONE_SHAPES = {"low": (27 / 256, 1.0, 0.25), "middle": (1.0, math.pi, math.pi)}
    _ZONE_SPARE = 0.9
    _SHADOWS_SLIDERS = (("deep", "Deep blacks  (darkest quarter)", "#8b93b5", -30, 30),
                        ("lowmid", "Low mids  (second quarter)", "#8b93b5", -30, 30))
    _SHADOWS_INFO = (
        "Shadows work like the zone controls in DaVinci Resolve: each slider changes just one band of the "
        "picture's brightness, from black (0) to white (100).\n\n"
        "  - Deep blacks: the darkest quarter (0 to 25), most strongly near the bottom (around 6). + brings "
        "detail up out of the shadows; - makes them deeper and richer (gently: near black there's little room "
        "before the darkest shades would crush together).\n"
        "  - Low mids: the next quarter (25 to 50), the darker half of the mid-tones.\n\n"
        "Each slider fades out towards the top of its band (Low mids also towards its bottom), so there are "
        "no hard steps (which can show as banding). Pure black and pure white stay where they are, a shade "
        "never overtakes a lighter one, and only the brightness changes, so colours stay true. They work after "
        "Contrast, in the same step, so the video is still only processed once.\n\n"
        "Tip: tick Show scopes and watch the bottom of the waveform as you move them.")

    @classmethod
    def _zone_shifts(cls, colour):
        """[(start, end, shape, shift at the bump's peak)] for the Shadows sliders
        not at 0. The shift is as far as the curve can go and still always rise."""
        shifts = []
        for key, a, b, shape in cls._ZONES:
            v = colour.get(key, 0) / 100
            if v:
                peak, rise, fall = cls._ZONE_SHAPES[shape]
                steep = (fall if v > 0 else rise) / peak / (b - a)
                shifts.append((a, b, shape, v * cls._ZONE_SPARE / steep))
        return shifts

    @classmethod
    def _zone_curve(cls, x, shifts):
        """The Shadows on one level, x and the result 0..1 (black..white)."""
        for a, b, shape, d in shifts:
            if a <= x <= b:
                t = (x - a) / (b - a)
                if shape == "low":
                    return x + d * t * (1 - t) ** 3 / cls._ZONE_SHAPES["low"][0]
                return x + d * math.sin(math.pi * t) ** 2
        return x

    @staticmethod
    def _luma_filter(pivot, k, shifts):
        """One lutyuv for the contrast curve (k != 1) and then the Shadows
        (_zone_curve), on the luma. minval/maxval are its black and white
        levels (16/235 for most video), so it fits any range or bit depth."""
        steps = ["st(0,clip((val-minval)/(maxval-minval),0,1))"]
        if k != 1:
            steps.append(f"st(0,if(lt(ld(0),{pivot:.4f}),{pivot:.4f}*pow(ld(0)/{pivot:.4f},{k:.4f}),"
                         f"1-{1 - pivot:.4f}*pow((1-ld(0))/{1 - pivot:.4f},{k:.4f})))")
        if shifts:
            expr = "ld(0)"
            for a, b, shape, d in reversed(shifts):
                t = f"(ld(0)-{a:.4f})/{b - a:.4f}"
                bump = (f"({t})*pow(1-({t}),3)/{27 / 256:.6f}" if shape == "low"
                        else f"pow(sin(PI*{t}),2)")
                expr = f"if(between(ld(0),{a:.4f},{b:.4f}),ld(0)+{d:.5f}*{bump},{expr})"
            steps.append(f"st(0,{expr})")
        return f"lutyuv=y='{';'.join(steps)};minval+(maxval-minval)*ld(0)'"


    @classmethod
    def _colour_filters(cls, colour, pivot=0.5):
        """FFmpeg filters for the colour sliders ('' when all are at zero):
        lutyuv for contrast (about `pivot`) and the Shadows, eq for
        brightness/saturation, then lutrgb for each channel's gamma."""
        gr, gg, gb, bright, contrast, sat = cls._colour_settings(colour)
        shifts = cls._zone_shifts(colour)
        parts = []
        if contrast != 1 or shifts:
            parts.append(cls._luma_filter(pivot, contrast, shifts))
        if bright or sat != 1:
            parts.append(f"eq=brightness={bright:.3f}:saturation={sat:.2f}")
        if (gr, gg, gb) != (1, 1, 1):
            parts.append("lutrgb=" + ":".join(f"{c}=gammaval({1 / g:.4f})"
                                              for c, g in (("r", gr), ("g", gg), ("b", gb))))
        return ",".join(parts)

    @classmethod
    def _apply_colour_to_image(cls, img, colour, pivot=0.5):
        """The same colour changes as _colour_filters, on a PIL image, for the preview."""
        gr, gg, gb, bright, contrast, sat = cls._colour_settings(colour)
        shifts = cls._zone_shifts(colour)
        if bright or contrast != 1 or sat != 1 or shifts:
            # The contrast curve, the Shadows, then eq's brightness on the luma,
            # and saturation. Done in RGB: converting to YCbCr and back moved
            # pixels by a level or two even where nothing changed (the scopes
            # misread). A change of luma adds the same amount to R, G and B, as it
            # does when FFmpeg changes Y; saturation is a blend away from the grey
            # of the same luma (PIL's "L" uses the same weights as YCbCr's Y).
            y = img.convert("L")

            def curve(x):
                if contrast != 1:
                    x = cls._contrast_curve(x, pivot, contrast)
                return cls._zone_curve(x, shifts)
            # eq adds its brightness in TV-range steps (256 to the 219 from black to
            # white), so on screen it moves the picture 256/219 times as far as the
            # number says: measured on a film, FFmpeg lifted it 1.16x the old preview.
            lift = bright * 256 / 219
            y2 = y.point([max(0, min(255, round((curve(v / 255) + lift) * 255))) for v in range(256)])
            if sat != 1:
                img = PilImage.blend(PilImage.merge("RGB", (y, y, y)), img, sat)  # sat > 1 extrapolates
            up, down = ImageChops.subtract(y2, y), ImageChops.subtract(y, y2)
            img = PilImage.merge("RGB", [ImageChops.subtract(ImageChops.add(band, up), down)
                                         for band in img.split()])
        if (gr, gg, gb) != (1, 1, 1):
            luts = []
            for g in (gr, gg, gb):
                luts += [round(255 * (v / 255) ** (1 / g)) for v in range(256)]
            img = img.point(luts)
        return img

    _PIVOT_SAMPLES = 8

    def _measure_pivot(self, path, duration, facts=None):
        """The video's average level (0..1), for Contrast to pivot on: the mean
        luma of a few small frames spread through it, leaving out pure black
        (letterbox bars). 0.5 if it can't be read."""
        times = [duration * (i + 0.5) / self._PIVOT_SAMPLES for i in range(self._PIVOT_SAMPLES)] \
            if duration else [0.0]
        counts = [0] * 256
        for t in times:
            vf = ",".join(part for part in (self._label_filter(facts or {}), "scale=160:-2",
                                            self._tonemap_filter(facts or {})) if part)
            cmd = [self._ffmpeg_path, "-hide_banner", "-v", "error", "-ss", f"{t:.3f}", "-i", path,
                   "-frames:v", "1", "-vf", vf, "-f", "image2pipe", "-c:v", "bmp", "-"]
            try:
                result = subprocess.run(cmd, capture_output=True, timeout=20, **SUBPROCESS_WINDOW_KWARGS)
                if result.returncode == 0 and result.stdout:
                    # "L" is the same luma as the preview's YCbCr.
                    hist = PilImage.open(io.BytesIO(result.stdout)).convert("L").histogram()
                    counts = [a + b for a, b in zip(counts, hist)]
            except Exception:
                pass
        kept = counts[9:]  # above pure black
        total = sum(kept)
        if not total:
            return 0.5
        mean = sum(v * n for v, n in enumerate(kept, start=9)) / total / 255
        return round(min(0.85, max(0.1, mean)), 3)

    # ---- the Scopes window (Basic Video Editor > Show scopes) ----

    _SCOPE_COLS = 256        # columns the luminance waveform is measured in
    _PARADE_COLS = 170       # columns per colour in the RGB Parade
    _PARADE_GAP = 6          # black columns between the parade's colours
    _PARADE_COLOURS = (("R", (1.0, 0.32, 0.32)), ("G", (0.35, 1.0, 0.35)), ("B", (0.42, 0.5, 1.0)))

    def _toggle_scopes(self):
        show = bool(self._scopes_var.get())
        self._settings["show_scopes"] = show
        self._save_settings()
        if show:
            self._open_scopes()
        else:
            self._close_scopes()

    def _scopes_follow_panel(self, name):
        """The Scopes belong to the Basic Video Editor: they close when another
        tool is shown, and open again on coming back if the box is ticked."""
        if name == "Basic Video Editor":
            if self._scopes_var is not None and self._scopes_var.get():
                self.after(50, self._open_scopes)
        else:
            self._close_scopes()

    def _open_scopes(self):
        """A small always-on-top window opening centred over the preview at the app's top edge:
        the luminance waveform and the RGB Parade of the picture being
        previewed, updated as the sliders move. It can be dragged anywhere."""
        if self._scopes is not None or self._scope_anchor is None:
            return
        px = ctk.ScalingTracker.get_widget_scaling(self) or 1.0
        win = ctk.CTkToplevel(self, fg_color=BG)
        win.withdraw()
        win.title("Scopes")
        win.resizable(False, False)
        # Kept above the app's own window by transient(); not "-topmost", which also put it
        # above Help windows, messages and every other window opened after it.
        win.transient(self)
        win.protocol("WM_DELETE_WINDOW", self._scopes_closed_by_user)
        wave_w, parade_w, height = round(260 * px), round(360 * px), round(180 * px)
        gutter = round(24 * px)  # the level labels sit left of each trace
        body = ctk.CTkFrame(win, fg_color="transparent")
        body.pack(padx=8, pady=(4, 8))
        source = ctk.CTkLabel(body, text="", text_color=MUTED, font=ctk.CTkFont(size=11), anchor="w")
        source.grid(row=0, column=0, columnspan=2, sticky="w")
        small = ctk.CTkFont(size=12, weight="bold")
        ctk.CTkLabel(body, text="Luminance (waveform)", font=small, anchor="w").grid(row=1, column=0, sticky="w")
        ctk.CTkLabel(body, text="RGB Parade", font=small, anchor="w").grid(
            row=1, column=1, sticky="w", padx=(10, 0))
        wave = tk.Canvas(body, width=wave_w + gutter, height=height, bg="#000000", highlightthickness=1,
                         highlightbackground=BORDER, bd=0)
        wave.grid(row=2, column=0)
        parade = tk.Canvas(body, width=parade_w + gutter, height=height, bg="#000000", highlightthickness=1,
                           highlightbackground=BORDER, bd=0)
        parade.grid(row=2, column=1, padx=(10, 0))
        stats = ctk.CTkLabel(body, text="", font=ctk.CTkFont(size=12), anchor="w", justify="left")
        stats.grid(row=3, column=0, columnspan=2, sticky="w", pady=(4, 0))
        CTkToolTip(wave, "Brightness across the picture, left to right: 0 = black (bottom), 100 = white "
                         "(top). Trace on the 0 line = crushed to pure black.")
        CTkToolTip(parade, "Red, green and blue side by side, each across the picture left to right. "
                           "Level bottoms = neutral blacks; one colour higher or lower = a colour cast.")
        self._scopes = {"win": win, "wave": wave, "parade": parade, "stats": stats, "source": source,
                        "size": (wave_w, parade_w, height), "gutter": gutter, "photos": None}
        # Centred over the preview, its top level with the app's top edge.
        win.update_idletasks()
        y = max(0, self.winfo_y())  # the app window's own top edge (a maximised one sits a little off-screen)

        x = self._scope_anchor.winfo_rootx() + (self._scope_anchor.winfo_width() - win.winfo_reqwidth()) // 2
        win.geometry(f"+{max(0, x)}+{y}")
        # Windows puts a border round the window, so its inside lands a few pixels
        # right of where it was asked to go. Show it invisibly to measure that
        # border, move it back by that much, then make it visible: no jump.
        win.attributes("-alpha", 0.0)
        win.deiconify()
        win.update_idletasks()
        border = win.winfo_rootx() - win.winfo_x()
        if border:
            win.geometry(f"+{max(0, x - border)}+{y}")
            win.update_idletasks()
        win.attributes("-alpha", 1.0)
        self._scope_job = None
        self._schedule_scopes(delay=1)

    def _close_scopes(self):
        if self._scope_job is not None:
            self.after_cancel(self._scope_job)
            self._scope_job = None
        if self._scopes is not None:
            self._scopes["win"].destroy()
            self._scopes = None

    def _scopes_closed_by_user(self):
        self._scopes_var.set(False)
        self._toggle_scopes()

    def _schedule_scopes(self, delay=None):
        if self._scopes is None or self._scope_job is not None:
            return
        if delay is None:
            delay = 60
        self._scope_job = self.after(delay, self._update_scopes)

    def _update_scopes(self):
        self._scope_job = None
        sc = self._scopes
        if sc is None:
            return
        wave, parade = sc["wave"], sc["parade"]
        wave_w, parade_w, height = sc["size"]
        gutter = sc["gutter"]
        wave.delete("all")
        parade.delete("all")
        if self._scope_source is None:
            sc["source"].configure(text="No picture yet")
            sc["stats"].configure(text="")
            self._draw_scope_graticules(wave, parade, wave_w, parade_w, height, gutter)
            return
        img, name = self._scope_source
        sc["source"].configure(text=f"Measuring: {name}")
        wave_img, parade_img, stats = self._scope_images(img)
        photos = (ImageTk.PhotoImage(wave_img.resize((wave_w, height), PilImage.BILINEAR)),
                  ImageTk.PhotoImage(parade_img.resize((parade_w, height), PilImage.BILINEAR)))
        sc["photos"] = photos  # (Tk shows nothing if the PhotoImages are garbage-collected)
        wave.create_image(gutter, 0, anchor="nw", image=photos[0])
        parade.create_image(gutter, 0, anchor="nw", image=photos[1])
        self._draw_scope_graticules(wave, parade, wave_w, parade_w, height, gutter)
        if stats is None:
            sc["stats"].configure(text="The picture is all black.", text_color=MUTED)
            return
        black, white, low, high, rgb_low, rgb_high = stats
        sc["stats"].configure(
            text=f"Darkest {low}   •   Brightest {high}   (0 = black, 100 = white)\n"
                 f"Red / Green / Blue:  darkest {' / '.join(map(str, rgb_low))}   •   "
                 f"brightest {' / '.join(map(str, rgb_high))}\n"
                 f"Crushed to pure black: {black:.1f}%   •   Clipped to pure white: {white:.1f}%",
            text_color=AMBER if black >= 1 or white >= 1 else TEXT)

    @staticmethod
    def _waveform(band, rows):
        """An L image, 256 levels tall, of how many pixels of each column of
        `band` sit at each level (white at the top)."""
        cols = band.width
        lut = [0] + [min(255, 70 + 28 * n) for n in range(1, rows + 1)]
        # One row per column (white first), built with map() rather than a
        # Python loop per pixel, then turned upright with one transpose.
        data = b"".join(bytes(map(lut.__getitem__, band.crop((x, 0, x + 1, band.height)).histogram()[::-1]))
                        for x in range(cols))
        return PilImage.frombytes("L", (256, cols), data).transpose(PilImage.Transpose.TRANSPOSE)

    @staticmethod
    def _percentile(hist, fraction):
        total, running = sum(hist), 0
        for v, n in enumerate(hist):
            running += n
            if running >= fraction * total:
                return v
        return len(hist) - 1

    @classmethod
    def _scope_images(cls, img):
        """(waveform, parade, stats) for a picture: two PIL images 256 levels
        tall, and (% pure black, % pure white, darkest, brightest, (R, G, B)
        darkest, (R, G, B) brightest) on a 0-100 scale, or None when it's all
        black. Letterbox bars are left out, so they don't count as crushed blacks."""
        img = img.convert("RGB")
        luma = img.convert("L")
        box = luma.point(lambda v: 255 if v > 12 else 0).getbbox()
        if box is None:
            return PilImage.new("RGB", (256, 256)), PilImage.new("RGB", (256, 256)), None
        if box != (0, 0, img.width, img.height):
            img, luma = img.crop(box), luma.crop(box)

        # Levels, from a picture big enough to be accurate.
        w = min(640, img.width)
        sized = img.resize((w, max(1, round(img.height * w / img.width))), PilImage.BILINEAR)
        hist = sized.convert("L").histogram()
        total = sum(hist)
        black, white = 100 * hist[0] / total, 100 * hist[255] / total
        pct = lambda v: round(v / 255 * 100)
        low, high = pct(cls._percentile(hist, 0.002)), pct(cls._percentile(hist, 0.998))
        rgb = sized.histogram()  # 256 red, then green, then blue
        rgb_low = tuple(pct(cls._percentile(rgb[i * 256:(i + 1) * 256], 0.002)) for i in range(3))
        rgb_high = tuple(pct(cls._percentile(rgb[i * 256:(i + 1) * 256], 0.998)) for i in range(3))

        # Luminance waveform: a white trace.
        cols = cls._SCOPE_COLS
        rows = max(16, min(200, round(cols * img.height / img.width)))
        trace = cls._waveform(img.resize((cols, rows), PilImage.BILINEAR).convert("L"), rows)
        wave_img = trace.convert("RGB")

        # RGB Parade: each colour's waveform in its own colour, side by side.
        pcols, gap = cls._PARADE_COLS, cls._PARADE_GAP
        prows = max(16, min(200, round(pcols * img.height / img.width)))
        bands = img.resize((pcols, prows), PilImage.BILINEAR).split()
        parade_img = PilImage.new("RGB", (3 * pcols + 2 * gap, 256))
        for i, (band, (_name, tint)) in enumerate(zip(bands, cls._PARADE_COLOURS)):
            t = cls._waveform(band, prows)
            coloured = PilImage.merge("RGB", tuple(t.point(lambda v, k=k: round(v * k)) for k in tint))
            parade_img.paste(coloured, (i * (pcols + gap), 0))
        return wave_img, parade_img, (black, white, low, high, rgb_low, rgb_high)

    @classmethod
    def _draw_scope_graticules(cls, wave, parade, wave_w, parade_w, height, gutter):
        """The scales, drawn over the traces."""
        grid, label = "#4b5563", "#9ca3af"
        for canvas, width in ((wave, wave_w), (parade, parade_w)):
            for level in (0, 25, 50, 75, 100):
                y = round((1 - level / 100) * (height - 1))
                canvas.create_line(gutter, y, gutter + width, y, fill=AMBER if level == 0 else grid,
                                   dash=() if level in (0, 100) else (2, 3))
                canvas.create_text(gutter - 4, min(max(y, 7), height - 7), text=str(level),
                                   fill=AMBER if level == 0 else label, anchor="e", font=(UI_FONT, 8))
        # The parade's three panels: a divider between each, and R / G / B at the top.
        pcols, gap = cls._PARADE_COLS, cls._PARADE_GAP
        k = parade_w / (3 * pcols + 2 * gap)
        for i, (name, tint) in enumerate(cls._PARADE_COLOURS):
            x0 = gutter + i * (pcols + gap) * k
            if i:
                parade.create_line(x0 - gap * k / 2, 0, x0 - gap * k / 2, height, fill=grid)
            colour = "#%02x%02x%02x" % tuple(round(255 * c) for c in tint)
            parade.create_text(x0 + pcols * k / 2, 10, text=name, fill=colour, font=(UI_FONT, 9, "bold"))

    def _basics_icon_images(self):
        """{key: CTkImage} for the Basics sliders' icons, 20x20."""
        if getattr(self, "_basics_icon_cache", None) is None:
            cache = {}
            for key, b64 in (("brightness", ICON_BRIGHTNESS_PNG_B64),
                             ("contrast", ICON_CONTRAST_PNG_B64),
                             ("saturation", ICON_SATURATION_PNG_B64)):
                img = PilImage.open(io.BytesIO(base64.b64decode(b64))).convert("RGBA")
                cache[key] = ctk.CTkImage(light_image=img, dark_image=img, size=(20, 20))
            self._basics_icon_cache = cache
        return self._basics_icon_cache

    def _crop_arrow_images(self):
        """{name: (normal, pressed)} CTkImages for the four arrow keys, 30x30
        each so the key pad fits in 90x90."""
        if getattr(self, "_crop_arrow_cache", None) is None:
            cache = {}
            for name, b64 in (("up", CURSOR_UP_PNG_B64), ("down", CURSOR_DOWN_PNG_B64),
                              ("left", CURSOR_LEFT_PNG_B64), ("right", CURSOR_RIGHT_PNG_B64)):
                img = PilImage.open(io.BytesIO(base64.b64decode(b64))).convert("RGBA")
                # Pressed look: the same key, a little darker (alpha kept as is).
                pressed = img.point(lambda v: int(v * 0.7))
                pressed.putalpha(img.getchannel("A"))
                cache[name] = (ctk.CTkImage(light_image=img, dark_image=img, size=(30, 30)),
                               ctk.CTkImage(light_image=pressed, dark_image=pressed, size=(30, 30)))
            self._crop_arrow_cache = cache
        return self._crop_arrow_cache

    def _build_crop_tab(self, parent):
        state = {
            "input": None,      # file the preview belongs to
            "src": None,        # (width, height) as displayed
            "sar": "1",         # sample aspect ratio, kept on the output
            "duration": None,
            "frame": None,      # PIL image of the preview frame
            "h": 0,             # pixels trimmed from the left AND right edges
            "v": 0,             # pixels trimmed from the top AND bottom edges
            "view": "After",
            "resize": "Keep size",  # or a Video Scaler preset (720p, 50%...)
            "mode": "stretch",  # "stretch" = Stretch Mode (frame size kept), "crop" = Crop Mode
            # Colour sliders, as shown (0 = no change). See colour_settings().
            "colour": {"r": 0, "g": 0, "b": 0, "brightness": 0, "contrast": 0, "saturation": 0,
                       "deep": 0, "lowmid": 0},   # Shadows: the darkest quarter, the next quarter
            "gamma_linked": True,
            "pivot": None,      # video's average level, for Contrast (see _measure_pivot)
            "request_id": 0,
            "debounce_job": None,
            "repeat_job": None,
        }
        widgets = {}
        # Same choices as the Video Scaler, minus Custom size.
        resize_presets = {"Keep size": None}
        resize_presets.update({label: preset for label, preset in self._SCALER_PRESETS.items()
                               if preset[0] != "custom"})

        def checkerboard():
            """Light grey and white squares, like a photo editor's 'transparent'
            background, filling the preview area -- black edges stand out on it."""
            if "checker" not in widgets:
                box_w, box_h = self._CROP_PREVIEW
                size = (box_w + 14, box_h + 14)  # inside the 1 px border
                img = PilImage.new("RGB", size, self._CROP_CHECKER[0])
                draw = ImageDraw.Draw(img)
                square = 8
                for y in range(0, size[1], square):
                    for x in range(0, size[0], square):
                        if (x // square + y // square) % 2:
                            draw.rectangle((x, y, x + square - 1, y + square - 1),
                                           fill=self._CROP_CHECKER[1])
                widgets["checker_pil"] = img
                widgets["checker"] = ctk.CTkImage(light_image=img, dark_image=img, size=size)
            return widgets["checker"]

        def show_message(text):
            """Text over the empty checkerboard."""
            widgets["preview"].configure(image=checkerboard(), text=text, compound="center")

        def limit(axis):
            """Most that can be trimmed from each side on this axis."""
            if not state["src"]:
                return 0
            size = state["src"][0] if axis == "h" else state["src"][1]
            step = self._CROP_STEP
            return int(size * self._CROP_MAX_FRACTION) // step * step

        def options_builder(frame, opts, on_change):
            # Abort and Run sit on the card's title row, at the right, above the
            # colour sliders: the card's "Options" title moves into a header row.
            title = frame.winfo_children()[0]
            header = ctk.CTkFrame(frame, fg_color="transparent")
            header.pack(fill="x", pady=(0, 6), before=title)
            title.pack_forget()
            title.pack(in_=header, side="left")
            title.lift(header)  # made before header, so it would be drawn underneath
            state["action_frame"] = ctk.CTkFrame(header, fg_color="transparent")
            state["action_frame"].pack(side="right")

            # Row 1: encoding (as in the Video Scaler)
            row_codec = ctk.CTkFrame(frame, fg_color="transparent")
            row_codec.pack(fill="x")
            # Same width as the Input/Output File labels, so the menu lines up with their boxes.
            ctk.CTkLabel(row_codec, text="Codec:", width=80, anchor="w").pack(side="left", padx=(0, 5))
            opts["codec"] = ctk.StringVar(value="H.264")
            self._codec_menu(row_codec, opts["codec"], width=170).pack(side="left", padx=(0, 15))

            # Resizing here happens in the same encode as the crop, so the
            # picture is only compressed once (instead of Scaler + Crop).
            ctk.CTkLabel(row_codec, text="Resize:", anchor="w").pack(side="left", padx=(0, 5))
            ctk.CTkOptionMenu(
                row_codec, values=list(resize_presets), width=130, command=set_resize,
            ).pack(side="left", padx=(0, 15))

            ctk.CTkLabel(row_codec, text="Quality (CRF):", anchor="w").pack(side="left", padx=(0, 5))
            crf_label = ctk.CTkLabel(row_codec, text="20", width=30)
            opts["crf"] = ctk.IntVar(value=20)

            def on_crf_change(value):
                opts["crf"].set(int(value))
                crf_label.configure(text=str(int(value)))

            crf_slider = ctk.CTkSlider(row_codec, from_=16, to=30, number_of_steps=14,
                                       command=on_crf_change)
            crf_slider.set(20)
            self._no_wheel(crf_slider)
            crf_slider.pack(side="left", fill="x", expand=True, padx=(0, 5))
            crf_label.pack(side="right", padx=(5, 0))

            # Row 2: preview on the left, key pad and readouts on the right
            row_main = ctk.CTkFrame(frame, fg_color="transparent")
            row_main.pack(fill="x", pady=(10, 0))

            left = ctk.CTkFrame(row_main, fg_color="transparent")
            left.pack(side="left")
            box_w, box_h = self._CROP_PREVIEW
            preview_box = ctk.CTkFrame(left, fg_color=self._CROP_PREVIEW_BG, corner_radius=0,
                                       border_width=1, border_color=BORDER,
                                       width=box_w + 16, height=box_h + 16)
            preview_box.pack()
            preview_box.pack_propagate(False)
            widgets["preview"] = ctk.CTkLabel(
                preview_box, text="", text_color=INSET, wraplength=box_w - 40,
                fg_color="transparent",
            )
            widgets["preview"].place(relx=0.5, rely=0.5, anchor="center")
            self._scope_anchor = preview_box
            show_message("Select a video above to see a preview.")
            widgets["preview"].bind("<Button-1>", lambda _e: widgets["pad"].focus_set())

            time_row = ctk.CTkFrame(left, fg_color="transparent")
            time_row.pack(fill="x", pady=(6, 0))
            widgets["time_slider"] = ctk.CTkSlider(
                time_row, from_=0, to=1, number_of_steps=1000, state="disabled",
                progress_color=BORDER, button_color=DISABLED, button_hover_color=DISABLED,
                command=lambda value: schedule_frame(float(value)),
            )
            widgets["time_slider"].set(0)
            widgets["time_slider"].pack(side="left", fill="x", expand=True)
            widgets["time_label"] = ctk.CTkLabel(time_row, text="--:--:--", width=90, anchor="e",
                                                 text_color=MUTED)
            widgets["time_label"].pack(side="left")

            # Colour sliders at the right edge of the card (about 240 wide).
            build_colour_column(row_main)

            right = ctk.CTkFrame(row_main, fg_color="transparent")
            # Centred up and down beside the preview (nudged up a little by the bottom padding).
            right.pack(side="left", padx=(20, 0), pady=(0, 30))
            mode_row = ctk.CTkFrame(right, fg_color="transparent")
            mode_row.pack(anchor="w")
            widgets["mode"] = ctk.CTkSegmentedButton(
                mode_row, values=["Crop Mode", "Stretch Mode"], command=set_mode, width=200,
            )
            widgets["mode"].set("Stretch Mode")
            widgets["mode"].pack(side="left")
            # (i): what the two modes and the sliders do (was the "How it works" panel).
            info = ctk.CTkButton(
                mode_row, text="" if self._info_icon_image else "ℹ️",
                image=self._info_icon_image, width=26, height=26, corner_radius=13,
                fg_color="transparent", hover_color=HOVER, border_width=0,
                font=ctk.CTkFont(size=15), command=show_how_it_works,
            )
            info.pack(side="left", padx=(6, 0))
            CTkToolTip(info, "How it works")

            # Key pad: four 30x30 keys in a 90x90 square, as in the mock-up.
            pad_row = ctk.CTkFrame(right, fg_color="transparent")
            pad_row.pack(anchor="w", pady=(6, 8))
            pad = ctk.CTkFrame(pad_row, fg_color="transparent", width=90, height=90)
            pad.pack(side="left")
            ctk.CTkLabel(
                pad_row, text="Click the keys with\nthe mouse, or use\nthe keyboard's\narrow keys.",
                anchor="w", justify="left", text_color=MUTED,
            ).pack(side="left", padx=(14, 0))
            widgets["pad"] = pad
            widgets["keys"] = {}
            images = self._crop_arrow_images()
            keys = (
                ("up", 30, 0, "v", +1, "Trim more off the top and bottom"),
                ("left", 0, 30, "h", -1, "Trim less off the left and right"),
                ("right", 60, 30, "h", +1, "Trim more off the left and right"),
                ("down", 30, 60, "v", -1, "Trim less off the top and bottom"),
            )
            for name, x, y, axis, direction, tip in keys:
                key = ctk.CTkLabel(pad, text="", image=images[name][0], width=30, height=30,
                                   cursor="hand2")
                key.place(x=x, y=y)
                widgets["keys"][name] = key
                key.bind("<ButtonPress-1>",
                         lambda _e, k=key, n=name, a=axis, d=direction: press(k, n, a, d))
                key.bind("<ButtonRelease-1>", lambda _e, k=key, n=name: release(k, n))
                CTkToolTip(key, tip + " -- or use the keyboard's arrow key")

            widgets["h_label"] = ctk.CTkLabel(right, text="", anchor="w", justify="left")
            widgets["h_label"].pack(anchor="w")
            widgets["v_label"] = ctk.CTkLabel(right, text="", anchor="w", justify="left")
            widgets["v_label"].pack(anchor="w")

            view_row = ctk.CTkFrame(right, fg_color="transparent")
            view_row.pack(anchor="w", pady=(8, 0))
            widgets["view"] = ctk.CTkSegmentedButton(
                view_row, values=["Before", "After"], command=set_view, width=130,
            )
            widgets["view"].set("After")
            widgets["view"].pack(side="left", padx=(0, 8))
            ctk.CTkButton(view_row, text="Reset", width=80, command=reset).pack(side="left")

            # What happens to the frame, under the controls.
            widgets["size"] = ctk.CTkLabel(right, text="Select a video above.", anchor="w",
                                           justify="left", text_color=MUTED, wraplength=230)
            widgets["size"].pack(anchor="w", pady=(10, 0))

            state["on_change"] = on_change
            opts["_input_change_callbacks"].append(load_input)
            update_readouts()

        # ---- arrow keys ----

        def step(axis, direction):
            new = max(0, min(limit(axis), state[axis] + direction * self._CROP_STEP))
            if new == state[axis]:
                return False
            state[axis] = new
            update_readouts()
            render_preview()
            state["on_change"]()  # refresh the output name
            return True

        def press(key, name, axis, direction):
            key.configure(image=self._crop_arrow_images()[name][1])
            widgets["pad"].focus_set()  # out of the text boxes, so the keyboard arrows work too
            if not state["src"]:
                return
            step(axis, direction)

            def repeat():  # holding a key keeps stretching
                state["repeat_job"] = self.after(60, repeat) if step(axis, direction) else None
            state["repeat_job"] = self.after(400, repeat)

        def release(key, name):
            key.configure(image=self._crop_arrow_images()[name][0])
            if state["repeat_job"]:
                self.after_cancel(state["repeat_job"])
                state["repeat_job"] = None

        def reset():
            """Undo all trimming and colour changes."""
            state["h"] = state["v"] = 0
            for key in state["colour"]:
                set_colour(key, 0)
            update_readouts()
            render_preview()
            state["on_change"]()

        # ---- colour sliders ----

        def build_colour_column(row_main):
            column = ctk.CTkFrame(row_main, fg_color="transparent", width=240)
            column.pack(side="right", anchor="n", padx=(16, 0))
            widgets["sliders"] = {}
            widgets["values"] = {}

            def panel(title):
                box = ctk.CTkFrame(column, fg_color=INSET, corner_radius=10,
                                   border_width=1, border_color=BORDER, width=240)
                box.pack(fill="x", pady=(0, 10))
                top = ctk.CTkFrame(box, fg_color="transparent")
                top.pack(fill="x", padx=12, pady=(8, 0))
                ctk.CTkLabel(top, text=title, anchor="w",
                             font=ctk.CTkFont(size=14)).pack(side="left")
                return box, top

            def slider_rows(box, specs, marker):
                for key, name, colour, low, high in specs:
                    ctk.CTkLabel(box, text=name, anchor="w", height=18,
                                 font=ctk.CTkFont(size=12)).pack(anchor="w", padx=(44, 0))
                    row = ctk.CTkFrame(box, fg_color="transparent")
                    row.pack(fill="x", padx=(12, 12), pady=(0, 6))
                    marker(row, key, colour)
                    slider = ctk.CTkSlider(
                        row, from_=low, to=high, number_of_steps=high - low, width=136, height=16,
                        fg_color=BORDER, progress_color=colour,
                        button_color="#ffffff", button_hover_color=TEXT,
                        command=lambda value, k=key: on_slide(k, value),
                    )
                    slider.set(0)
                    self._no_wheel(slider)
                    slider.pack(side="left", padx=(6, 0))
                    slider.bind("<Double-Button-1>", lambda _e, k=key: on_slide(k, 0, force=True))
                    CTkToolTip(slider, "Double-click to set back to 0")
                    value = ctk.CTkLabel(row, text="0", width=34, anchor="e")
                    value.pack(side="right")
                    widgets["sliders"][key] = slider
                    widgets["values"][key] = value
                ctk.CTkFrame(box, fg_color="transparent", height=2).pack()  # bottom margin

            # Gamma Adjust: [R] [G] [B] in their colours, with a Linked/Unlinked switch.
            gamma_box, gamma_top = panel("Gamma Adjust")
            widgets["link"] = ctk.CTkSegmentedButton(
                gamma_top, values=["Linked", "Unlinked"], command=set_linked,
                height=24, font=ctk.CTkFont(size=11),
            )
            widgets["link"].set("Linked")
            widgets["link"].pack(side="right")
            # (A segmented button can't take a tooltip itself, so each half gets one.)
            for name, tip in (("Linked", "Red, Green and Blue move together"),
                              ("Unlinked", "Each colour has its own gamma")):
                CTkToolTip(widgets["link"]._buttons_dict[name], tip)

            def letter(row, key, colour):
                ctk.CTkLabel(row, text=f"[{key.upper()}]", width=26, text_color=colour,
                             font=ctk.CTkFont(size=13, weight="bold")).pack(side="left")
            slider_rows(gamma_box, self._GAMMA_SLIDERS, letter)

            # Basics: brightness, contrast, saturation, with the artwork's icons.
            basics_box, _top = panel("Basics")
            icons = self._basics_icon_images()

            def icon(row, key, _colour):
                ctk.CTkLabel(row, text="", image=icons[key], width=26).pack(side="left")
            slider_rows(basics_box, self._BASICS_SLIDERS, icon)

            # Shadows: Deep blacks and Low mids (zone controls, as in DaVinci Resolve).
            shadows_box, shadows_top = panel("Shadows")
            self._make_info_icon(shadows_top, "Shadows", self._SHADOWS_INFO).pack(side="right")

            def swatch(row, key, _colour):
                ctk.CTkLabel(row, text="\u25a0", width=26, text_color="#3a4256" if key == "deep" else "#69728a",
                             font=ctk.CTkFont(size=18)).pack(side="left")
            slider_rows(shadows_box, self._SHADOWS_SLIDERS, swatch)

            self._scopes_var = tk.BooleanVar(value=bool(self._settings.get("show_scopes", False)))
            scopes = ctk.CTkCheckBox(column, text="Show scopes  (waveform, RGB Parade)",
                                     variable=self._scopes_var, checkbox_width=18, checkbox_height=18,
                                     font=ctk.CTkFont(size=12), command=self._toggle_scopes)
            scopes.pack(anchor="w", padx=(4, 0))
            CTkToolTip(scopes, "A floating window with a waveform (brightness) and an RGB Parade (colour "
                               "levels) of the preview, kept on top while you adjust the sliders")

        def set_colour(key, value):
            """Move one slider (and its number) without side effects."""
            state["colour"][key] = value
            widgets["sliders"][key].set(value)
            widgets["values"][key].configure(text=f"{value:+d}" if value else "0",
                                             text_color=TEXT if value else MUTED)

        def on_slide(key, value, force=False):
            value = int(round(value))
            was_changed = any(state["colour"].values())
            keys = ("r", "g", "b") if key in ("r", "g", "b") and state["gamma_linked"] else (key,)
            for k in keys:
                set_colour(k, value)
            if force:  # double-click: CTk may move the knob after this, so set it again
                self.after(1, lambda: [set_colour(k, value) for k in keys])
            schedule_render()
            if was_changed != any(state["colour"].values()):
                state["on_change"]()  # adds or drops _colour in the output name

        def set_linked(value):
            state["gamma_linked"] = value == "Linked"
            if state["gamma_linked"]:
                # The three colours join at their average.
                rgb = state["colour"]
                on_slide("r", (rgb["r"] + rgb["g"] + rgb["b"]) / 3)

        def schedule_render():
            # Dragging fires many events; redraw the preview at most every 40 ms.
            if not state.get("render_job"):
                def run():
                    state["render_job"] = None
                    render_preview()
                state["render_job"] = self.after(40, run)

        def colour_changed():
            return any(state["colour"].values())

        def show_how_it_works():
            title = "Basic Video Editor - How it works"
            self._center_next_messagebox(title, text_width=420)
            messagebox.showinfo(
                title,
                "CROP MODE\n"
                "Trims the black edges from the picture. The frame size shrinks.\n\n"
                "STRETCH MODE\n"
                "Pushes the black edges out of the frame. The frame size is kept.\n\n"
                "GAMMA ADJUST\n"
                "Lightens (+) or darkens (-) the mid-tones, leaving black and white alone. "
                "Linked moves Red, Green and Blue together; Unlinked lets you adjust "
                "each colour on its own, e.g. to warm up or cool down the picture.\n\n"
                "BASICS\n"
                "Brightness, Contrast and Saturation (colour strength), each from -30 to +30: "
                "the useful range, so small changes are easy to make.\n\n"
                "TIPS\n"
                "- 0 means no change. Double-click a slider to set it back to 0.\n"
                "- Before shows the original; After shows the result.\n"
                "- Reset undoes all trimming and colour changes.",
                parent=self,
            )

        def set_view(value):
            state["view"] = value
            render_preview()

        def set_mode(value):
            state["mode"] = "crop" if value == "Crop Mode" else "stretch"
            update_readouts()
            render_preview()
            state["on_change"]()  # _stretched / _cropped in the output name

        def set_resize(value):
            state["resize"] = value
            update_readouts()
            state["on_change"]()  # adds _720p, _50pc... to the output name

        def output_size():
            """Final (width, height): after the crop, the stretch (Stretch
            Mode keeps the original frame size) and any resize."""
            if state["mode"] == "crop":
                base_w, base_h = kept_size()
            else:
                base_w, base_h = self._even(state["src"][0]), self._even(state["src"][1])
            preset = resize_presets[state["resize"]]
            if preset is None:
                return base_w, base_h
            kind, value = preset
            if kind == "short":  # short side = value, as in the Video Scaler
                if base_w >= base_h:
                    return self._even(base_w * value / base_h), value
                return value, self._even(base_h * value / base_w)
            return max(2, base_w // (2 * value) * 2), max(2, base_h // (2 * value) * 2)

        def kept_size():
            """(width, height) left after trimming, kept even for the encoder."""
            w, h = state["src"]
            return (w - 2 * state["h"]) // 2 * 2, (h - 2 * state["v"]) // 2 * 2

        def update_readouts():
            src = state["src"]
            for axis, name in (("h", "Width"), ("v", "Height")):
                if not src:
                    widgets[f"{axis}_label"].configure(text=f"{name}  ×1.000", text_color=MUTED)
                    continue
                size = src[0] if axis == "h" else src[1]
                trim = state[axis]
                if state["mode"] == "crop":
                    value = f"{size - 2 * trim} px"
                else:
                    value = f"×{size / (size - 2 * trim):.3f}"
                widgets[f"{axis}_label"].configure(
                    text=f"{name}  {value}   ({trim} px each side)",
                    text_color=TEXT if trim else MUTED,
                )
            if not src:
                return
            trimmed = state["h"] or state["v"]
            kept_w, kept_h = kept_size()
            if state["mode"] == "crop":
                if trimmed:
                    text = f"The frame shrinks from {src[0]}×{src[1]}\nto {kept_w}×{kept_h}."
                else:
                    text = f"The frame is {src[0]}×{src[1]}.\nTap the arrows to trim the edges."
            elif trimmed:
                text = (f"The frame stays {src[0]}×{src[1]}.\n"
                        f"The middle {kept_w}×{kept_h} is stretched to fill it.")
            else:
                text = f"The frame stays {src[0]}×{src[1]}.\nTap the arrows to stretch."
            colour = TEXT if trimmed else MUTED
            if state["resize"] != "Keep size":
                out_w, out_h = output_size()
                text += f"\nResized to {out_w}×{out_h} ({state['resize']})."
                colour = TEXT
                if out_w * out_h > src[0] * src[1]:
                    text += "\n⚠ Larger than the source: adds no detail."
                    colour = AMBER
            widgets["size"].configure(text=text, text_color=colour)

        # ---- preview ----

        def render_preview():
            img = state["frame"]
            if img is None or not state["src"]:
                self._scope_source = None
                self._schedule_scopes()
                return
            w, h = img.size
            # Scale the trim to the frame grab (normally the same size as the video).
            th = round(state["h"] * w / state["src"][0])
            tv = round(state["v"] * h / state["src"][1])
            box_w, box_h = self._CROP_PREVIEW
            try:
                n, d = (int(x) for x in state["sar"].split("/"))
                sar = n / d if n and d else 1.0
            except ValueError:
                sar = 1.0
            scale = min(box_w / (w * sar), box_h / h)
            size = (max(1, round(w * sar * scale)), max(1, round(h * scale)))
            if state["view"] == "After" and state["mode"] == "crop":
                # Crop Mode: the smaller picture at the same scale, so it looks smaller.
                kept = (max(1, round((w - 2 * th) * sar * scale)), max(1, round((h - 2 * tv) * scale)))
                size = kept
                shown = img.crop((th, tv, w - th, h - tv)).resize(kept, PilImage.BILINEAR)
            elif state["view"] == "After":
                shown = img.crop((th, tv, w - th, h - tv)).resize(size, PilImage.BILINEAR)
            else:
                # Before: the original, with the part that will be kept outlined.
                shown = img.resize(size, PilImage.BILINEAR)
                self._scope_source = (shown, "Before (the original)")
                if th or tv:
                    shown = shown.copy()  # the outline isn't part of the picture the Scopes measure
                    draw = ImageDraw.Draw(shown)
                    sx, sy = size[0] / w, size[1] / h
                    draw.rectangle((th * sx, tv * sy, size[0] - 1 - th * sx, size[1] - 1 - tv * sy),
                                   outline=AMBER, width=2)
            if state["view"] == "After" and colour_changed():
                shown = self._apply_colour_to_image(shown, state["colour"], contrast_pivot())
            if state["view"] == "After":
                self._scope_source = (shown, "After (the finished picture)")
            self._schedule_scopes()
            checkerboard()
            board = widgets["checker_pil"].copy()
            board.paste(shown, ((board.width - shown.width) // 2, (board.height - shown.height) // 2))
            image = ctk.CTkImage(light_image=board, dark_image=board, size=board.size)
            widgets["preview"].configure(image=image, text="")
            widgets["preview_image"] = image  # keep a reference

        def schedule_frame(seconds):
            widgets["time_label"].configure(text=self._format_seconds_as_timecode(seconds))
            if state["debounce_job"]:
                self.after_cancel(state["debounce_job"])
            state["debounce_job"] = self.after(150, lambda: grab_frame(seconds))

        def grab_frame(seconds):
            state["debounce_job"] = None
            input_path = state["input"]
            if not input_path or not self._ffmpeg_path:
                return
            state["request_id"] += 1
            request_id = state["request_id"]
            facts = state.get("facts") or {}
            # The colour labels, a frame no wider than 1280 (render_preview scales
            # the trim to it), then HDR -> SDR, as the new file will have it.
            vf = ",".join(part for part in (self._label_filter(facts), "scale=w='min(1280,iw)':h=-2",
                                            self._tonemap_filter(facts)) if part)

            def worker():
                # Straight to RGB (BMP): a JPEG's colours are read back as BT.601.
                cmd = [
                    self._ffmpeg_path, "-hide_banner", "-v", "error",
                    "-ss", self._format_seconds_as_timecode(seconds), "-i", input_path,
                    "-frames:v", "1", "-vf", vf, "-f", "image2pipe", "-c:v", "bmp", "-",
                ]
                img = None
                try:
                    result = subprocess.run(cmd, capture_output=True, timeout=30,
                                            **SUBPROCESS_WINDOW_KWARGS)
                    if result.returncode == 0 and result.stdout:
                        img = PilImage.open(io.BytesIO(result.stdout))
                        img.load()
                        img = img.convert("RGB")
                except Exception:
                    img = None

                def done():
                    if request_id != state["request_id"] or state["input"] != input_path:
                        return
                    if img is None:
                        show_message("Couldn't read a frame at this point in the video.")
                        return
                    state["frame"] = img
                    render_preview()
                self._run_on_main(done)

            threading.Thread(target=worker, daemon=True).start()

        def load_input(input_path):
            # Called on every output-name refresh too, so only act on a new file.
            if input_path == state["input"]:
                return
            state.update(input=input_path, src=None, frame=None, duration=None, h=0, v=0, pivot=None,
                         facts={})
            self._scope_source = None
            self._schedule_scopes()
            show_message("Reading the video...")
            widgets["size"].configure(text="Reading the video...", text_color=MUTED)
            widgets["time_slider"].configure(state="disabled", progress_color=BORDER,
                                             button_color=DISABLED, button_hover_color=DISABLED)
            update_readouts()

            def worker():
                probe = self._probe_full(input_path) or {}

                def done():
                    if state["input"] != input_path:
                        return
                    src = self._display_size(probe)
                    if src is None:
                        show_message("Couldn't read this video's size -- is it a video file?")
                        widgets["size"].configure(text="Frame size unknown.", text_color=AMBER)
                        return
                    state["facts"] = self._picture_facts(probe)
                    sar = str(self._prores_first_video(probe).get("sample_aspect_ratio") or "1:1")
                    sar = sar.replace(":", "/")
                    state["sar"] = sar if not sar.startswith("0") else "1"
                    state["src"] = src
                    try:
                        duration = float((probe.get("format") or {}).get("duration") or 0)
                    except ValueError:
                        duration = 0
                    state["duration"] = duration or None
                    update_readouts()
                    state["on_change"]()
                    # Start a little way in, past any black opening frames.
                    start = min(duration * 0.1, 60.0) if duration else 0.0
                    if duration:
                        widgets["time_slider"].configure(
                            state="normal", from_=0, to=max(duration - 0.05, 0.05),
                            number_of_steps=max(100, min(2000, int(duration))),
                            progress_color=BLUE, button_color=BLUE, button_hover_color=BLUE_HOVER)
                        widgets["time_slider"].set(start)
                    schedule_frame(start)
                    start_pivot_measure(input_path, duration)
                self._run_on_main(done)

            threading.Thread(target=worker, daemon=True).start()

        # ---- contrast pivot ----

        def start_pivot_measure(path, duration):
            """Measure the video's average level in the background (a few
            seconds), for Contrast to pivot on."""
            facts = state.get("facts") or {}

            def worker():
                pivot = self._measure_pivot(path, duration, facts)

                def done():
                    if state["input"] == path:
                        state["pivot"] = pivot
                        if state["colour"]["contrast"]:
                            schedule_render()
                self._run_on_main(done)

            threading.Thread(target=worker, daemon=True).start()

        def contrast_pivot():
            """Mid-grey until the pivot has been measured."""
            return 0.5 if state["pivot"] is None else state["pivot"]

        # ---- running ----

        def validate(input_path, opts):
            if state["input"] != input_path or not state["src"]:
                return "Still reading the video -- wait for the preview, then try again."
            if (not state["h"] and not state["v"] and state["resize"] == "Keep size"
                    and not colour_changed()):
                return ("Nothing to change yet -- tap the arrow keys to trim the edges, "
                        "or move a colour slider.")
            if state["pivot"] is None and state["colour"]["contrast"]:
                # The background measurement hasn't finished: measure it now.
                state["pivot"] = self._measure_pivot(input_path, state["duration"], state.get("facts"))
            return None

        def cmd_builder(ffmpeg, inp, out, opts):
            w, h = state["src"]
            th, tv = state["h"], state["v"]
            kept_w, kept_h = kept_size()
            out_w, out_h = output_size()
            facts = state.get("facts") or {}
            # The colour labels, then HDR -> SDR or full range -> TV range, first,
            # so every change works on ordinary values.
            filters = self._source_filters(facts)
            if (kept_w, kept_h) != (w, h):
                filters.append(f"crop={kept_w}:{kept_h}:{th}:{tv}")
            if (out_w, out_h) != (kept_w, kept_h):
                # One scale step does both the stretch back to the frame size
                # and any resize, so the picture is resampled only once. setsar
                # keeps the original pixel shape (scale would otherwise change
                # it to keep the trimmed picture's proportions).
                filters.append(f"scale={out_w}:{out_h}:flags=lanczos,setsar={state['sar']}")
            sd = self._sd_to_hd_filter(facts, out_h)
            if sd:
                filters.append(sd)
            colour = self._colour_filters(state["colour"], contrast_pivot())
            if colour:
                filters.append(colour)
            is_h264 = self._is_h264(opts["codec"].get())
            if is_h264 or colour:  # the colour filters work in 8-bit
                filters.append("format=yuv420p")
            vf = ",".join(filters)
            tonemapped = bool(self._tonemap_filter(facts))
            opts["_notes"] = self._picture_notes(facts, tonemapped=tonemapped, sd_to_hd=bool(sd))
            cmd = [
                ffmpeg, "-hide_banner", "-i", inp,
                "-map", "0:v:0", "-map", "0:a?", "-map_metadata", "0",
                "-vf", vf,
                *self._video_encoder_args(opts["codec"].get(), opts["crf"].get(), "medium"),
                *(self._SDR_TAGS if tonemapped else []),
            ]
            ext = os.path.splitext(out)[1].lower()
            if not is_h264 and ext in (".mp4", ".m4v", ".mov"):
                cmd += ["-tag:v", "hvc1"]  # lets Apple devices play H.265
            cmd += ["-c:a", "copy"]
            if ext in (".mp4", ".m4v", ".mov"):
                cmd += ["-movflags", "+faststart"]
            return cmd + [out, "-y"]

        def resize_tag():
            preset = resize_presets[state["resize"]]
            if preset is None:
                return ""
            kind, value = preset
            return f"_{value}p" if kind == "short" else f"_{100 // value}pc"

        def output_namer(inp, opts):
            ext = os.path.splitext(inp)[1].lower()
            # _cropped / _stretched when trimmed, _colour when graded, then any resize.
            tag = ("_cropped" if state["mode"] == "crop" else "_stretched") if (
                state["h"] or state["v"] or not colour_changed()) else ""
            if colour_changed():
                tag += "_colour"
            return self._suffixed_output(
                inp, tag + resize_tag(),
                ext=None if ext in self._SCALER_KEEP_EXTS else ".mkv"
            )

        self._build_tool_panel(
            parent,
            help_text="ℹ️  Basic Video Editor\n"
                "Removes black edges from a video, and adjusts its gamma, brightness, contrast and "
                "saturation. Two modes:\n"
                "  - Stretch Mode: trims the edges, then stretches the picture to fill the frame again. "
                "The frame size stays the same (a 960×720 video stays 960×720).\n"
                "  - Crop Mode: trims the edges and the frame gets smaller (960×720 becomes 936×720).\n\n"
                "How to use:\n"
                "  - Select a video. A frame appears in the preview; drag the slider under it to pick another moment.\n"
                "  - → trims more off the left and right edges; ← trims less.\n"
                "  - ↑ trims more off the top and bottom edges; ↓ trims less.\n"
                "  - The keyboard's arrow keys do the same (click the preview first if you've been typing in a box).\n"
                "  - Each tap trims 2 pixels from each side. Hold a key down to keep going.\n"
                "  - Before shows the original, with the part that will be kept outlined. After shows the result.\n"
                "  - The picture always stays centred.\n"
                "  - Gamma Adjust: + lightens and - darkens the mid-tones. Linked moves Red, Green and Blue "
                "together; Unlinked adjusts each colour on its own.\n"
                "  - Basics: Brightness, Contrast and Saturation. 0 means no change; double-click a slider "
                "to set it back to 0. Contrast keeps black and white where they are and pivots on the "
                "video's own average level (measured a few seconds after opening), so a dark film gets "
                "deeper darks and brighter lights instead of just getting darker.\n"
                "  - Reset undoes all trimming and colour changes. The ℹ️ icon next to the modes explains "
                "the modes and the sliders.\n"
                "  - Resize (optional): shrink or enlarge the result in the same step, using the Video Scaler's "
                "presets. Doing it here instead of running the Video Scaler afterwards means the video is only "
                "compressed once, so there's less quality loss.\n\n"
                "Optimisations Applied:\n"
                "  - NVIDIA GPU: if this PC has an NVIDIA graphics card FFmpeg can use, the Codec menu also offers H.264 / H.265 (NVIDIA GPU), about 3x faster but with bigger files at the same quality.\n"
                "  - Lanczos scaling for the sharpest result.\n"
                "  - Stretch Mode keeps the original pixel shape, so the frame size and aspect ratio don't change.\n"
                "  - All audio tracks copied untouched (fast, no quality loss). Subtitles are not copied.\n\n"
                "ℹ️  FFmpeg command (960×720, trimming 12 px left and right, H.264):\n"
                "ffmpeg.exe -hide_banner -i <input> -map 0:v:0 -map 0:a? -map_metadata 0 "
                "-vf crop=936:720:12:0,scale=960:720:flags=lanczos,setsar=1,format=yuv420p "
                "-c:v libx264 -crf 20 -preset medium -c:a copy -movflags +faststart <output>.mp4 -y\n"
                "(Crop Mode uses just -vf crop=936:720:12:0,format=yuv420p)\n"
                "(Colour changes add e.g. lutyuv=y='...' for Contrast, eq=brightness=0.050:saturation=1.15 and "
                "lutrgb=r=gammaval(0.8772):g=...:b=... before format=yuv420p)\n\n"
                "Select a file above to begin.\n",
            cmd_builder=cmd_builder,
            output_namer=output_namer,
            options_builder=options_builder,
            validate=validate,
            button_container=lambda: state["action_frame"],
            abort_first=True,
        )

        # The keyboard's arrow keys work like the on-screen ones while this
        # tool is showing -- except in a text box, where they move the cursor.
        def on_arrow_key(name, axis, direction):
            if not parent.winfo_ismapped() or not state["src"]:
                return None
            if isinstance(self.focus_get(), (tk.Entry, tk.Text)):
                return None
            widgets["keys"][name].configure(image=self._crop_arrow_images()[name][1])
            step(axis, direction)  # holding the key repeats via the keyboard's own auto-repeat
            return "break"

        def on_arrow_key_up(name):
            widgets["keys"][name].configure(image=self._crop_arrow_images()[name][0])

        for keysym, name, axis, direction in (("Up", "up", "v", +1), ("Down", "down", "v", -1),
                                              ("Left", "left", "h", -1), ("Right", "right", "h", +1)):
            self.bind(f"<KeyPress-{keysym}>",
                      lambda _e, n=name, a=axis, d=direction: on_arrow_key(n, a, d), add="+")
            self.bind(f"<KeyRelease-{keysym}>", lambda _e, n=name: on_arrow_key_up(n), add="+")

    # ---- ProRes Export (single file + batch share everything below) ----

    _PRORES_PROFILES = {
        "ProRes 422 Proxy": "0",
        "ProRes 422 LT": "1",
        "ProRes 422": "2",
        "ProRes 422 HQ": "3",
        "ProRes 4444": "4",
        "ProRes 4444 XQ": "5",
    }
    # Apple's published target data rates (Mbit/s) at 1920x1080, 29.97 fps.
    # Used only for the size estimate -- scaled by resolution and frame rate.
    _PRORES_MBPS_1080P30 = {"0": 45, "1": 102, "2": 147, "3": 220, "4": 330, "5": 500}
    _PRORES_HDR_MODES = ["Keep HDR", "Convert to SDR (Rec.709)"]
    _PRORES_FPS_CHOICES = {
        "Auto (source)": None,
        "23.976": "24000/1001", "24": "24", "25": "25",
        "29.97": "30000/1001", "30": "30",
        "50": "50", "59.94": "60000/1001", "60": "60",
    }
    # Standard rates that a phone's variable-frame-rate average is snapped to.
    _PRORES_STANDARD_RATES = [
        (24000 / 1001, "24000/1001"), (24.0, "24"), (25.0, "25"),
        (30000 / 1001, "30000/1001"), (30.0, "30"), (50.0, "50"),
        (60000 / 1001, "60000/1001"), (60.0, "60"),
    ]
    _HDR_TRANSFERS = ("arib-std-b67", "smpte2084")  # HLG, PQ
    _KNOWN_PRIMARIES = ("bt709", "smpte170m", "bt470bg", "bt2020")
    _KNOWN_TRANSFERS = ("bt709", "smpte170m", "bt470bg", "iec61966-2-1") + _HDR_TRANSFERS
    _KNOWN_MATRICES = ("bt709", "smpte170m", "bt470bg", "bt2020nc")
    _ALPHA_PIX_PREFIXES = ("yuva", "rgba", "bgra", "argb", "abgr", "gbrap", "ya")
    _BATCH_VIDEO_EXTS = (
        ".mov", ".mp4", ".m4v", ".mkv", ".avi", ".mts", ".m2ts",
        ".mxf", ".webm", ".mpg", ".mpeg", ".wmv", ".3gp",
    )

    @staticmethod
    def _parse_rate(rate):
        """'30000/1001', '60' or '29.970' -> float fps, or None."""
        try:
            num, _, den = str(rate).partition("/")
            num, den = float(num), float(den or 1)
            return num / den if den and num else None
        except Exception:
            return None

    @staticmethod
    def _format_bytes(num_bytes):
        size = float(num_bytes)
        for unit in ("B", "KB", "MB", "GB"):
            if size < 1024:
                return f"{size:.0f} {unit}" if unit in ("B", "KB") else f"{size:.1f} {unit}"
            size /= 1024
        return f"{size:.2f} TB"

    def _ffmpeg_has_filter(self, name):
        """Whether the current ffmpeg build has a given filter (cached per ffmpeg path)."""
        cache = getattr(self, "_filter_cache", None)
        if cache is None or cache.get("_path") != self._ffmpeg_path:
            cache = {"_path": self._ffmpeg_path}
            try:
                result = subprocess.run(
                    [self._ffmpeg_path, "-hide_banner", "-filters"],
                    capture_output=True, text=True, timeout=20, **SUBPROCESS_WINDOW_KWARGS
                )
                cache["_names"] = {
                    parts[1] for parts in (line.split() for line in result.stdout.splitlines())
                    if len(parts) >= 2
                }
            except Exception:
                cache["_names"] = None
            self._filter_cache = cache
        names = cache.get("_names")
        return True if names is None else name in names

    def _prores_first_video(self, probe):
        return next(
            (s for s in (probe or {}).get("streams", []) if s.get("codec_type") == "video"), {}
        )

    def _prores_target_rate(self, video, fps_label):
        """The -r value to force: the user's pick, or the source's average rate
        snapped to the nearest standard rate (so VFR phone footage becomes CFR)."""
        fps_choice = self._PRORES_FPS_CHOICES.get(fps_label)
        if fps_choice:
            return fps_choice
        fps = self._parse_rate(video.get("avg_frame_rate")) or self._parse_rate(video.get("r_frame_rate"))
        if not fps:
            return None
        best_fps, best_rate = min(self._PRORES_STANDARD_RATES, key=lambda r: abs(r[0] - fps))
        if abs(best_fps - fps) / fps <= 0.02:
            return best_rate
        return f"{fps:.3f}"

    def _prores_estimate(self, probe, profile_name, fps_label):
        """Estimated output size in bytes, and duration in seconds -- or (None, None)."""
        video = self._prores_first_video(probe)
        try:
            duration = float((probe or {}).get("format", {}).get("duration") or 0)
        except (TypeError, ValueError):
            duration = 0
        width, height = video.get("width"), video.get("height")
        if not duration or not width or not height:
            return None, None
        fps = self._parse_rate(self._prores_target_rate(video, fps_label)) or 30000 / 1001
        mbps = self._PRORES_MBPS_1080P30.get(self._PRORES_PROFILES.get(profile_name, "2"), 147)
        video_bps = mbps * 1_000_000 * (width * height) / (1920 * 1080) * fps / (30000 / 1001)
        audio_bps = sum(
            48000 * 24 * int(s.get("channels") or 2)
            for s in probe.get("streams", []) if s.get("codec_type") == "audio"
        )
        return (video_bps + audio_bps) / 8 * duration, duration

    def _prores_space_ok(self, out_dir, needed_bytes, what="this export"):
        """Warn (and let the user cancel) if the output drive looks too small."""
        if not needed_bytes:
            return True
        try:
            probe_dir = out_dir
            while probe_dir and not os.path.isdir(probe_dir):
                parent_dir = os.path.dirname(probe_dir)
                if parent_dir == probe_dir:
                    break
                probe_dir = parent_dir
            free = shutil.disk_usage(probe_dir or ".").free
        except Exception:
            return True
        if free >= needed_bytes * 1.1:
            return True
        return messagebox.askyesno(
            "Low Disk Space",
            f"{what.capitalize()} is estimated at {self._format_bytes(needed_bytes)}, "
            f"but only {self._format_bytes(free)} is free on the output drive.\n\n"
            "The export may fail part-way through. Continue anyway?",
            icon="warning",
        )

    def _prores_options_row(self, frame, opts, label_width=80):
        """Profile / HDR / Frame-rate menus, shared by the single and batch tabs."""
        # Same width as the Input/Output File labels, so the menu lines up with their boxes.
        ctk.CTkLabel(frame, text="Profile:", width=label_width, anchor="w").pack(side="left", padx=(0, 5))
        opts["profile"] = ctk.StringVar(value="ProRes 422")
        ctk.CTkOptionMenu(
            frame, variable=opts["profile"], values=list(self._PRORES_PROFILES.keys()), width=160
        ).pack(side="left")

        ctk.CTkLabel(frame, text="HDR source:", anchor="w").pack(side="left", padx=(16, 5))
        opts["hdr_mode"] = ctk.StringVar(value=self._PRORES_HDR_MODES[0])
        ctk.CTkOptionMenu(
            frame, variable=opts["hdr_mode"], values=self._PRORES_HDR_MODES, width=190
        ).pack(side="left")

        ctk.CTkLabel(frame, text="Frame rate:", anchor="w").pack(side="left", padx=(16, 5))
        opts["fps"] = ctk.StringVar(value="Auto (source)")
        ctk.CTkOptionMenu(
            frame, variable=opts["fps"], values=list(self._PRORES_FPS_CHOICES.keys()), width=130
        ).pack(side="left")

    def _prores_build_cmd(self, ffmpeg, inp, out, profile_name, hdr_mode, fps_label,
                          probe=None, note=None):
        note = note or (lambda _text: None)
        if probe is None:
            probe = self._probe_full(inp)
        video = self._prores_first_video(probe)
        src_pix = video.get("pix_fmt") or ""
        src_trc = video.get("color_transfer")
        src_prim = video.get("color_primaries")
        src_matrix = video.get("color_space")
        src_range = video.get("color_range")
        height = video.get("height") or 1080
        color_range = "pc" if src_range == "pc" else "tv"

        profile_val = self._PRORES_PROFILES.get(profile_name, "2")
        if profile_val in ("4", "5"):
            has_alpha = src_pix.startswith(self._ALPHA_PIX_PREFIXES)
            pix_fmt = "yuva444p10le" if has_alpha else "yuv444p10le"
        else:
            pix_fmt = "yuv422p10le"

        filters = []
        is_hdr = src_trc in self._HDR_TRANSFERS
        want_sdr = is_hdr and hdr_mode == self._PRORES_HDR_MODES[1]
        if want_sdr and not (self._ffmpeg_has_filter("zscale") and self._ffmpeg_has_filter("tonemap")):
            note("ProRes: this ffmpeg build lacks zscale/tonemap -- keeping HDR instead of converting.")
            want_sdr = False

        if want_sdr:
            # HDR -> SDR: linearise, tone-map, then back to Rec.709 limited range.
            # Input/output primaries are spelled out because zscale can't
            # find a conversion path when the decoded frames lack tags.
            filters.append(
                f"zscale=tin={src_trc}:pin=bt2020:min=bt2020nc:rin={color_range}:"
                "t=linear:p=bt2020:npl=100,"
                "format=gbrpf32le,zscale=p=bt709,"
                "tonemap=tonemap=hable:desat=0,"
                f"zscale=t=bt709:m=bt709:r=tv,format={pix_fmt}"
            )
            prim, trc, matrix, color_range = "bt709", "bt709", "bt709", "tv"
            note("ProRes: HDR source detected -- tone-mapping to SDR Rec.709.")
        elif is_hdr:
            prim, trc, matrix = "bt2020", src_trc, "bt2020nc"
            note(f"ProRes: HDR source detected ({src_trc}) -- keeping HDR colour tags.")
        elif (src_prim in self._KNOWN_PRIMARIES and src_trc in self._KNOWN_TRANSFERS
              and src_matrix in self._KNOWN_MATRICES):
            prim, trc, matrix = src_prim, src_trc, src_matrix
            note(f"ProRes: keeping source colour tags ({prim}/{trc}/{matrix}).")
        else:
            # Untagged SDR: assume Rec.709 for HD and above, Rec.601 for SD.
            std = "bt709" if height >= 720 else "smpte170m"
            prim, trc, matrix = std, std, std
            note(f"ProRes: source has no colour tags -- tagging as {std}.")

        # Recent ffmpeg builds take colour info from the frames and ignore
        # the -color_primaries / -color_trc options for prores_ks, so the
        # tags are stamped onto the frames here as well (belt and braces).
        filters.append(
            f"setparams=color_primaries={prim}:color_trc={trc}:"
            f"colorspace={matrix}:range={color_range}"
        )

        rate = self._prores_target_rate(video, fps_label) if video else None

        cmd = [
            ffmpeg, "-hide_banner", "-i", inp,
            "-map", "0:v:0", "-map", "0:a?",
            "-map_metadata", "0",
            "-vf", ",".join(filters),
        ]
        if rate:
            cmd += ["-fps_mode", "cfr", "-r", rate]
            note(f"ProRes: constant frame rate {rate} fps.")
        cmd += [
            "-c:v", "prores_ks",
            "-profile:v", profile_val,
            "-vendor", "apl0",
            "-pix_fmt", pix_fmt,
            "-color_primaries", prim,
            "-color_trc", trc,
            "-colorspace", matrix,
            "-color_range", color_range,
            "-c:a", "pcm_s24le", "-ar", "48000",
            out, "-y"
        ]
        return cmd

    _PRORES_HELP_OPTIMISATIONS = (
        "Profiles: Proxy (smallest, editing only), LT (smaller files), 422 (great all-rounder), "
        "HQ (maximum 4:2:2 quality), 4444 (full colour detail + transparency), 4444 XQ (highest quality).\n\n"
        "Optimisations Applied:\n"
        "  - Smart Colour Tagging: Reads the source's colour info and carries it across (untagged HD is tagged Rec.709), "
        "preventing gamma shift / washed-out colours in Resolve.\n"
        "  - HDR Handling: iPhone HLG / PQ HDR footage keeps its HDR tags, or choose 'Convert to SDR (Rec.709)' to tone-map it.\n"
        "  - Constant Frame Rate: Variable-frame-rate phone footage is conformed to the nearest standard rate "
        "(or the rate you pick), preventing audio drift in Resolve.\n"
        "  - All Audio Tracks: Every audio track is kept, as 24-bit / 48 kHz PCM.\n"
        "  - Metadata: Recording date and other file metadata are preserved.\n"
        "  - Size Check: The estimated output size is shown up front, and you're warned if the drive is short of space.\n\n"
    )

    def _build_prores_tab(self, parent):
        probe_cache = {}

        def options_builder(frame, opts, on_change):
            row = ctk.CTkFrame(frame, fg_color="transparent")
            row.pack(fill="x")
            self._prores_options_row(row, opts)
            opts["_probe_cache"] = probe_cache
            opts["estimate_label"] = ctk.CTkLabel(
                frame, text="Estimated output size: select a file.", anchor="w",
                text_color=MUTED,
            )
            opts["estimate_label"].pack(fill="x", padx=(85, 0), pady=(4, 0))

            def show_estimate(input_path):
                probe = probe_cache.get(input_path)
                if probe is None:
                    return
                size, duration = self._prores_estimate(
                    probe, opts["profile"].get(), opts["fps"].get()
                )
                if size is None:
                    text = "Estimated output size: unknown (couldn't read duration/resolution)."
                else:
                    m, s = divmod(int(round(duration)), 60)
                    h, m = divmod(m, 60)
                    length = f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"
                    text = f"Estimated output size: ~{self._format_bytes(size)}  (length {length})"
                opts["estimate_label"].configure(text=text)

            def on_input(input_path):
                opts["_current_input"] = input_path
                if input_path in probe_cache:
                    show_estimate(input_path)
                    return
                opts["estimate_label"].configure(text="Estimated output size: reading file...")

                def worker():
                    probe = self._probe_full(input_path) or {}

                    def done():
                        probe_cache[input_path] = probe
                        if opts.get("_current_input") == input_path:
                            show_estimate(input_path)
                    self._run_on_main(done)
                threading.Thread(target=worker, daemon=True).start()

            def on_setting_change(*_args):
                current = opts.get("_current_input")
                if current:
                    show_estimate(current)

            opts["_input_change_callbacks"].append(on_input)
            opts["profile"].trace_add("write", on_setting_change)
            opts["fps"].trace_add("write", on_setting_change)

        def get_probe(inp):
            if inp not in probe_cache:
                probe_cache[inp] = self._probe_full(inp) or {}
            return probe_cache[inp]

        def confirm(input_path, opts):
            size, _duration = self._prores_estimate(
                get_probe(input_path), opts["profile"].get(), opts["fps"].get()
            )
            output_path = opts["output_entry"].get().strip() or input_path
            return self._prores_space_ok(os.path.dirname(os.path.abspath(output_path)), size)

        def cmd_builder(ffmpeg, inp, out, opts):
            opts["_pending_notes"] = []
            return self._prores_build_cmd(
                ffmpeg, inp, out, opts["profile"].get(), opts["hdr_mode"].get(),
                opts["fps"].get(), probe=get_probe(inp), note=opts["_pending_notes"].append,
            )

        def pre_run(opts):
            # Runs after the log is cleared, just before ffmpeg starts.
            notes = opts.pop("_pending_notes", None)
            if notes:
                self._log(opts["_log_box"], "\n".join(notes) + "\n\n")

        self._build_tool_panel(
            parent,
            help_text="ℹ️  ProRes Export\n"
                "Converts your file to Apple ProRes — DaVinci Resolve's preferred high-quality ingest format.\n"
                + self._PRORES_HELP_OPTIMISATIONS +
                "ℹ️  FFmpeg command (typical HD source, ProRes 422):\n"
                "ffmpeg.exe -hide_banner -i <input> -map 0:v:0 -map 0:a? -map_metadata 0 "
                "-vf setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv -fps_mode cfr -r 30000/1001 "
                "-c:v prores_ks -profile:v 2 -vendor apl0 -pix_fmt yuv422p10le -color_primaries bt709 -color_trc bt709 "
                "-colorspace bt709 -color_range tv -c:a pcm_s24le -ar 48000 <output>.mov -y\n\n"
                "To convert a whole folder at once, use Batch ProRes Export.\n"
                "Select a file above and click Run to begin.\n",

            cmd_builder=cmd_builder,
            output_namer=lambda inp, opts: self._suffixed_output(inp, "_prores", ext=".mov"),
            options_builder=options_builder,
            confirm=confirm,
            pre_run=pre_run,
            output_filetypes=[("MOV files", "*.mov"), ("All files", "*.*")],
        )

    def _build_batch_prores_tab(self, parent):
        SEP = "=" * 52
        opts = {}
        files = []
        file_vars = {}
        file_checks = {}
        probe_cache = {}
        scan_state = {"generation": 0}

        log_box = ctk.CTkTextbox(parent, font=ctk.CTkFont(family=MONO_FONT, size=12))
        self._add_log_context_menu(log_box)

        # 11.6: the Source / Output Folder are the global Files bar's (folder mode).
        folder_ent = self._global_folder
        self._register_files_tool("folder", subfolder="PRORES", on_folder=lambda: scan())

        _source_card, source_body = dashboard_card(parent, "Options")
        r2 = ctk.CTkFrame(source_body, fg_color="transparent")
        r2.pack(fill="x")
        self._prores_options_row(r2, opts, label_width=110)

        _files_card, files_body = dashboard_card(parent)
        list_header = ctk.CTkFrame(files_body, fg_color="transparent")
        list_header.pack(fill="x", pady=(0, 6))
        ctk.CTkLabel(list_header, text="Files", font=ctk.CTkFont(size=14, weight="bold")).pack(
            side="left", padx=(0, 12))
        selection_label = ctk.CTkLabel(list_header, text="No folder scanned yet.", anchor="w",
                                       text_color=MUTED)
        selection_label.pack(side="left")
        select_none_btn = ctk.CTkButton(list_header, text="Select None", width=90, state="disabled")
        select_none_btn.pack(side="right", padx=(6, 0))
        select_all_btn = ctk.CTkButton(list_header, text="Select All", width=90, state="disabled")
        select_all_btn.pack(side="right")

        file_list = ctk.CTkScrollableFrame(files_body, height=150, fg_color=INSET,
                                           border_width=1, border_color=BORDER, corner_radius=10)
        file_list.pack(fill="x", pady=(0, 4))

        batch_row = ctk.CTkFrame(files_body, fg_color="transparent")
        batch_row.pack(fill="x", pady=(4, 0))
        total_label = ctk.CTkLabel(batch_row, text="", anchor="w", text_color=MUTED)
        total_label.pack(side="left")

        batch_actions = ctk.CTkFrame(batch_row, fg_color="transparent")
        batch_actions.pack(side="right")
        run_btn = AccentButton(batch_actions, text="Convert Selected", width=150, state="disabled")
        run_btn.pack(side="left", padx=(0, 6))
        abort_btn = AccentButton(
            batch_actions, text="Abort", width=110, kind="danger", state="disabled",
            command=self._abort_current_operation
        )
        abort_btn.pack(side="left")

        status_label = ctk.CTkLabel(parent, text="", anchor="w", text_color=MUTED)
        status_label.pack(fill="x", padx=4)
        progress = ctk.CTkProgressBar(parent, mode="determinate", height=6)
        progress.pack(fill="x", padx=4, pady=(2, 8))
        progress.set(0)

        log_box.pack(fill="both", expand=True)
        log_box.configure(state="disabled")
        self._log_with_info_icon(log_box, (
            "ℹ️  Batch ProRes Export\n"
            "Converts every selected video in a folder to Apple ProRes, using the same settings as ProRes Export.\n"
            "Converted files are saved as <name> [prores].mov in the Output Folder above -- a PRORES\n"
            "subfolder of the source folder unless you choose another.\n\n"
            + self._PRORES_HELP_OPTIMISATIONS +
            "1. Click Browse beside Source Folder and pick the folder -- its video files are listed below with checkboxes,\n"
            "   along with each file's length and estimated ProRes size\n"
            "2. Tick/untick individual files\n"
            "3. Choose the Profile, HDR handling and Frame rate\n"
            "4. Click Convert Selected -- progress for each file is shown above this log\n"
        ))

        def file_estimate(path):
            probe = probe_cache.get(path)
            if probe is None:
                return None, None
            return self._prores_estimate(probe, opts["profile"].get(), opts["fps"].get())

        def file_caption(path):
            name = os.path.basename(path)
            if path not in probe_cache:
                return f"{name}   (reading...)"
            size, duration = file_estimate(path)
            if size is None:
                return f"{name}   (size unknown)"
            m, s = divmod(int(round(duration)), 60)
            return f"{name}   ({m}:{s:02d}  ·  ~{self._format_bytes(size)})"

        def refresh_estimates(*_args):
            for path, check in file_checks.items():
                check.configure(text=file_caption(path))
            update_selection_count()

        def update_selection_count():
            total = len(files)
            selected = [f for f in files if file_vars.get(f) and file_vars[f].get()]
            if total == 0:
                selection_label.configure(text="No folder scanned yet.")
                total_label.configure(text="")
            else:
                selection_label.configure(text=f"{len(selected)} of {total} file(s) selected")
                sizes = [file_estimate(f)[0] for f in selected]
                known = sum(s for s in sizes if s)
                pending = any(f not in probe_cache for f in selected)
                if selected:
                    suffix = " (still reading some files...)" if pending else ""
                    total_label.configure(
                        text=f"Estimated total output: ~{self._format_bytes(known)}{suffix}"
                    )
                else:
                    total_label.configure(text="")
            if not self._operation_running:
                run_btn.configure(state="normal" if selected else "disabled")

        def select_all():
            for v in file_vars.values():
                v.set(True)
            update_selection_count()

        def select_none():
            for v in file_vars.values():
                v.set(False)
            update_selection_count()

        select_all_btn.configure(command=select_all)
        select_none_btn.configure(command=select_none)
        opts["profile"].trace_add("write", refresh_estimates)
        opts["fps"].trace_add("write", refresh_estimates)

        def scan():
            nonlocal files
            scan_state["generation"] += 1
            generation = scan_state["generation"]
            for child in file_list.winfo_children():
                child.destroy()
            file_vars.clear()
            file_checks.clear()

            folder = folder_ent.get().strip()
            if not folder or not os.path.isdir(folder):
                files = []
                select_all_btn.configure(state="disabled")
                select_none_btn.configure(state="disabled")
                update_selection_count()
                return
            files = sorted(
                (os.path.abspath(os.path.join(folder, f)) for f in os.listdir(folder)
                 if f.lower().endswith(self._BATCH_VIDEO_EXTS)
                 and not f.lower().endswith(("_prores.mov", " [prores].mov"))
                 and os.path.isfile(os.path.join(folder, f))),
                key=str.lower,
            )

            self._clear_log(log_box)
            if not files:
                self._log(log_box, f"No video files found in:\n{folder}\n")
                select_all_btn.configure(state="disabled")
                select_none_btn.configure(state="disabled")
                update_selection_count()
                return

            for f in files:
                var = ctk.BooleanVar(value=True)
                file_vars[f] = var
                check = ctk.CTkCheckBox(
                    file_list, text=file_caption(f), variable=var,
                    command=update_selection_count,
                )
                check.pack(anchor="w", padx=6, pady=2)
                file_checks[f] = check

            select_all_btn.configure(state="normal")
            select_none_btn.configure(state="normal")
            update_selection_count()

            # Probe in the background; each row fills in its length/size as it arrives.
            pending = [f for f in files if f not in probe_cache]

            def worker():
                for path in pending:
                    if scan_state["generation"] != generation:
                        return
                    probe = self._probe_full(path) or {}

                    def done(path=path, probe=probe):
                        probe_cache[path] = probe
                        if scan_state["generation"] == generation and path in file_checks:
                            file_checks[path].configure(text=file_caption(path))
                            update_selection_count()
                    self._run_on_main(done)
            if pending:
                threading.Thread(target=worker, daemon=True).start()

        def set_status(text, fraction=None):
            def apply():
                status_label.configure(text=text)
                if fraction is not None:
                    progress.set(max(0.0, min(1.0, fraction)))
            self._run_on_main(apply)

        def convert_selected():
            selected = [f for f in files if file_vars.get(f) and file_vars[f].get()]
            if not selected:
                return
            if not self._ffmpeg_path or not os.path.isfile(self._ffmpeg_path):
                self._log(log_box, "Error: ffmpeg not found. Set its location in Settings.\n")
                return
            out_dir = self._batch_output_dir()  # 11.6: the Files bar's Output Folder
            total_size = sum(file_estimate(f)[0] or 0 for f in selected)
            if not self._prores_space_ok(out_dir, total_size, what="this batch"):
                self._log(log_box, "Cancelled.\n")
                return
            os.makedirs(out_dir, exist_ok=True)

            profile_name = opts["profile"].get()
            hdr_mode = opts["hdr_mode"].get()
            fps_label = opts["fps"].get()

            self._abort_event.clear()
            self._set_operation_running(True)
            run_btn.configure(state="disabled")
            abort_btn.configure(state="normal")
            progress.set(0)

            def worker():
                count = len(selected)
                self._log(log_box, f"\n{SEP}\nConverting {count} file(s) -> {profile_name}\n{SEP}\n\n")
                ok = fail = 0
                started = time.time()

                for i, inp in enumerate(selected, 1):
                    if self._abort_event.is_set():
                        break
                    base = os.path.splitext(os.path.basename(inp))[0]
                    outp = os.path.join(out_dir, f"{base} [prores].mov")
                    self._log(log_box, f"[{i}/{count}] {os.path.basename(inp)} -> PRORES\\{base} [prores].mov\n")

                    probe = probe_cache.get(inp)
                    if probe is None:
                        probe = self._probe_full(inp) or {}
                        probe_cache[inp] = probe
                    _size, duration = self._prores_estimate(probe, profile_name, fps_label)
                    notes = []
                    cmd = self._prores_build_cmd(
                        self._ffmpeg_path, inp, outp, profile_name, hdr_mode, fps_label,
                        probe=probe, note=notes.append,
                    )
                    for text in notes:
                        self._log(log_box, f"         {text}\n")
                    # Quiet ffmpeg; machine-readable progress on stdout, errors still come through.
                    cmd[1:1] = ["-v", "error", "-nostats", "-progress", "pipe:1"]

                    set_status(f"[{i}/{count}] {os.path.basename(inp)} -- starting...", (i - 1) / count)
                    cmd, kwargs = quick_pc(cmd, SUBPROCESS_WINDOW_KWARGS, self._settings.get("keep_pc_quick", True))
                    try:
                        proc = subprocess.Popen(
                            cmd,
                            stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT,
                            universal_newlines=True,
                            errors="replace",
                            **kwargs
                        )
                        full_speed(proc)  # full speed even with the window behind another
                        self._active_process = proc
                        speed = ""
                        for line in proc.stdout:
                            line = line.strip()
                            key, sep, value = line.partition("=")
                            if sep and re.fullmatch(r"[a-z0-9_]+", key):
                                if key == "speed":
                                    speed = value
                                elif key == "out_time_us" and duration:
                                    try:
                                        frac = max(0.0, int(value) / 1_000_000 / duration)
                                    except ValueError:
                                        continue
                                    frac = min(frac, 1.0)
                                    set_status(
                                        f"[{i}/{count}] {os.path.basename(inp)} -- "
                                        f"{frac * 100:.0f}%  (speed {speed or '?'})",
                                        (i - 1 + frac) / count,
                                    )
                            elif line:
                                self._log(log_box, f"         {line}\n")
                        proc.wait()
                        self._active_process = None

                        if self._abort_event.is_set():
                            self._remove_partial(outp)
                            break
                        if proc.returncode == 0:
                            self._log(log_box, "         OK Done\n")
                            ok += 1
                        else:
                            self._log(log_box, f"         FAILED ({proc.returncode})\n")
                            self._remove_partial(outp)
                            fail += 1
                    except Exception as e:
                        self._active_process = None
                        self._log(log_box, f"         ERROR: {str(e)}\n")
                        self._remove_partial(outp)
                        fail += 1

                elapsed = int(time.time() - started)
                if self._abort_event.is_set():
                    self._log(log_box, "\nAborted -- the unfinished file was removed.\n")
                    set_status("Aborted.")
                else:
                    set_status(f"Finished: {ok} converted, {fail} failed.", 1.0)
                self._log(
                    log_box,
                    f"\n{SEP}\n{ok} converted, {fail} failed  "
                    f"(time {elapsed // 60}:{elapsed % 60:02d})\nOutput folder: {out_dir}\n{SEP}\n",
                )
                parent.after(0, lambda: abort_btn.configure(state="disabled"))
                parent.after(0, lambda: self._set_operation_running(False))
                parent.after(0, update_selection_count)

            threading.Thread(target=worker, daemon=True).start()

        run_btn.configure(command=convert_selected)
        # (A typed Source Folder scans on Enter: the Files bar does that.)

    @staticmethod
    def _remove_partial(path):
        try:
            if os.path.isfile(path):
                os.remove(path)
        except Exception:
            pass

    def _build_fix_timestamps_tab(self, parent):
        def cmd_builder(ffmpeg, inp, out, opts):
            return [ffmpeg, "-hide_banner", "-fflags", "+genpts+igndts", "-i", inp,
                    "-map", "0:v:0", "-map", "0:a?", "-c", "copy", "-bitexact", out, "-y"]

        self._build_tool_panel(
            parent,
            help_text="ℹ️  Fix Timestamps\nRegenerates missing or corrupt presentation timestamps (PTS).\n"
               "Regenerates missing or corrupt presentation timestamps (PTS) across the file timeline.\n"
                "Use this when footage plays back with stuttering, freezing, skipping, or severe audio sync drift in DaVinci Resolve.\n\n"
                "ℹ️  FFmpeg command (Fast Remux):\n"
                "ffmpeg.exe -hide_banner -fflags +genpts+igndts -i <input> -map 0:v:0 -map 0:a? -c copy -bitexact <output> -y\n\n"
                "Select a file above and click Run to begin.\n",

            cmd_builder=cmd_builder,
            output_namer=lambda inp, opts: self._suffixed_output(inp, "_fixed_ts"),
        )

    def _build_trim_clip_tab(self, parent):
        state = {
            "current_input": None,
            "duration": None,
            "request_id": 0,
            "preview_job": None,
            "action_frame": None,
            "preview_path": os.path.join(
                tempfile.gettempdir(), f"ffmpeg_toolkit_trim_preview_{os.getpid()}.jpg"
            ),
        }

        def options_builder(frame, opts, on_change):
            # Two-column layout: a narrow left sidebar holding Trim & SAVE /
            # Abort, and a larger preview area (image + video + control bar)
            # filling the remaining width. main_row's height is pinned so
            # both columns stay visible no matter what state the preview is in.
            main_row = ctk.CTkFrame(frame, fg_color="transparent", height=340)
            main_row.pack(fill="x", pady=(0, 8))
            main_row.pack_propagate(False)

            left_col = ctk.CTkFrame(main_row, fg_color="transparent", width=220)
            left_col.pack(side="left", fill="y", padx=(0, 10))
            left_col.pack_propagate(False)

            preview_frame = ctk.CTkFrame(main_row, fg_color=INSET, border_width=1,
                                         border_color=BORDER, width=400)
            preview_frame.pack(side="left", fill="both", expand=True)
            # Without this, preview_frame's own footprint follows whichever
            # child currently has the larger natural size -- the static
            # thumbnail (scaled up to 640px wide) demands much more width
            # than the empty video_host frame does, so the row would quietly
            # inflate/shrink (and the control bar with it) depending on
            # whether a video is playing. Pinning it here makes the preview
            # area's size constant regardless of what's shown inside it.
            preview_frame.pack_propagate(False)

            # preview_area is packed exactly once, right here, before the
            # control bar / range label below it exist -- so its position at
            # the top of preview_frame's stack is permanent. preview_label
            # and video_host live *inside* it and are swapped with plain
            # pack()/pack_forget() -- since preview_area itself never moves,
            # neither can its children end up on the wrong side of the
            # control bar, regardless of how many times playback starts/stops.
            preview_area = ctk.CTkFrame(preview_frame, fg_color="transparent")
            preview_area.pack(fill="both", expand=True, padx=8, pady=(8, 4))

            opts["preview_label"] = ctk.CTkLabel(
                preview_area,
                text="Select a video to load its preview.",
                height=200,
            )
            opts["preview_label"].pack(fill="both", expand=True)

            # Hosts the embedded ffplay window during range playback; swapped
            # in/out with preview_label via show_video_host()/show_preview_label().
            video_host = tk.Frame(preview_area, bg="black", highlightthickness=0, bd=0)
            state["embedded_hwnd"] = None

            def show_video_host():
                opts["preview_label"].pack_forget()
                video_host.pack(fill="both", expand=True)

            def show_preview_label():
                video_host.pack_forget()
                opts["preview_label"].pack(fill="both", expand=True)

            def on_video_host_configure(event):
                self._move_embedded_window(state.get("embedded_hwnd"), event.width, event.height)

            video_host.bind("<Configure>", on_video_host_configure)

            # ---- Video control bar (Play/Pause, Stop, scrubber, time,

            # mute, pop-out) -- styled like a normal media-player transport
            # bar and docked directly under the preview/video area. ----
            control_bar = ctk.CTkFrame(
                preview_frame, corner_radius=18, fg_color=CARD_2, border_width=1,
                border_color=BORDER, height=48
            )
            # Packed from the bottom *before* preview_area in pack order, so
            # Tk allocates the bar its full 48px first and any shortfall is
            # taken from the preview image/video instead of the bar.
            control_bar.pack(side="bottom", fill="x", padx=8, pady=(0, 4), before=preview_area)
            control_bar.pack_propagate(False)

            icon_font = ctk.CTkFont(size=15)
            small_icon_font = ctk.CTkFont(size=12)

            play_pause_btn = ctk.CTkButton(
                control_bar, text="\u25b6", width=34, height=34, corner_radius=17,
                fg_color="transparent", hover_color=HOVER, border_width=0, font=icon_font,
                command=lambda: play_or_pause(),
            )
            play_pause_btn.pack(side="left", padx=(8, 2), pady=7)

            stop_ctrl_btn = ctk.CTkButton(
                control_bar, text="\u23f9", width=30, height=30, corner_radius=15,
                fg_color="transparent", hover_color=HOVER, border_width=0, font=small_icon_font,
                state="disabled", command=lambda: stop_playback(),
            )
            stop_ctrl_btn.pack(side="left", padx=2, pady=7)

            expand_btn = ctk.CTkButton(
                control_bar, text="\u2922", width=28, height=28, corner_radius=14,
                fg_color="transparent", hover_color=HOVER, border_width=0, font=small_icon_font,
                state="disabled", command=lambda: pop_out(),
            )
            expand_btn.pack(side="right", padx=(2, 8), pady=7)

            volume_btn = ctk.CTkButton(
                control_bar, text="\U0001f50a", width=28, height=28, corner_radius=14,
                fg_color="transparent", hover_color=HOVER, border_width=0, font=small_icon_font,
                state="disabled", command=lambda: toggle_mute(),
            )
            volume_btn.pack(side="right", padx=2, pady=7)

            time_label = ctk.CTkLabel(
                control_bar, text="0:00/0:00", text_color=MUTED,
                width=84, anchor="e", font=ctk.CTkFont(size=12),
            )
            time_label.pack(side="right", padx=(4, 4), pady=7)

            def on_slider_move(value):
                if state.get("user_seeking"):
                    update_time_label(value)

            progress_slider = ctk.CTkSlider(
                control_bar, from_=0, to=1, number_of_steps=1000, height=12,
                progress_color=BLUE, button_color=TEXT,
                button_hover_color="#ffffff", fg_color=BORDER,
                command=on_slider_move,
            )
            progress_slider.set(0)
            progress_slider.pack(side="left", fill="x", expand=True, padx=10, pady=7)

            def format_mmss(secs):
                secs = max(0, int(round(secs)))
                m, s = divmod(secs, 60)
                return f"{m}:{s:02d}"

            def update_time_label(elapsed_seconds):
                total = state.get("segment_duration", 0.0)
                time_label.configure(text=f"{format_mmss(elapsed_seconds)}/{format_mmss(total)}")

            def elapsed():
                if state.get("playback_paused"):
                    return min(state.get("playback_offset_base", 0.0), state.get("segment_duration", 0.0))
                base = state.get("playback_offset_base", 0.0)
                started = state.get("playback_started_at")
                if started is None:
                    return base
                e = base + (time.time() - started)
                return max(0.0, min(e, state.get("segment_duration", 0.0)))

            def tick():
                process = self._trim_play_process
                if not process or process.poll() is not None:
                    state["ticker_job"] = None
                    return
                if not state.get("user_seeking") and not state.get("playback_paused"):
                    e = elapsed()
                    progress_slider.set(e)
                    update_time_label(e)
                state["ticker_job"] = self.after(200, tick)

            def stop_ticker():
                job = state.get("ticker_job")
                if job:
                    try:
                        self.after_cancel(job)
                    except Exception:
                        pass
                state["ticker_job"] = None

            def start_ticker():
                stop_ticker()
                tick()

            def on_slider_press(_event=None):
                state["user_seeking"] = True

            def on_slider_release(_event=None):
                state["user_seeking"] = False
                target = progress_slider.get()
                if self._trim_play_process and self._trim_play_process.poll() is None:
                    start_playback(offset=target)
                else:
                    update_time_label(target)

            try:
                progress_slider.bind("<Button-1>", on_slider_press)
                progress_slider.bind("<ButtonRelease-1>", on_slider_release)
            except Exception:
                pass

            range_label = ctk.CTkLabel(
                preview_frame, text="Range: select a video to enable the trim controls.",
                anchor="w",
            )
            range_label.pack(side="bottom", fill="x", padx=8, pady=(0, 8), before=control_bar)

            # Stream picker: which audio languages / subtitles to carry into
            # the trimmed file. Filled per-file by populate_streams() once the
            # input has been probed. Expanding also pushes the Trim & SAVE /
            # Abort buttons (added below via button_container) to the bottom.
            streams_frame = ctk.CTkScrollableFrame(
                left_col, fg_color=INSET, border_width=1, border_color=BORDER,
                label_fg_color=CARD_2, label_text="Preserve in Output File", height=120
            )
            # Packed further down, after action_frame: see there.
            opts["_audio_track_vars"] = []
            opts["_audio_defaults"] = []
            opts["_subtitle_track_vars"] = []

            def show_streams_message(text):
                for child in streams_frame.winfo_children():
                    child.destroy()
                ctk.CTkLabel(
                    streams_frame, text=text, wraplength=170, justify="left", anchor="w"
                ).pack(fill="x", padx=4, pady=4)

            def populate_streams(audio_streams, subtitle_streams, input_path):
                if state.get("current_input") != input_path:
                    return
                for child in streams_frame.winfo_children():
                    child.destroy()
                opts["_audio_track_vars"] = []
                opts["_audio_defaults"] = []
                opts["_subtitle_track_vars"] = []

                ctk.CTkLabel(
                    streams_frame, text="Audio", anchor="w",
                    font=ctk.CTkFont(weight="bold"),
                ).pack(fill="x", padx=4, pady=(2, 2))
                if not audio_streams:
                    ctk.CTkLabel(streams_frame, text="No audio tracks", anchor="w").pack(
                        fill="x", padx=4
                    )
                for i, stream in enumerate(audio_streams):
                    tags = stream.get("tags", {}) or {}
                    language = tags.get("language", "und")
                    var = ctk.BooleanVar(value=True)
                    box = ctk.CTkCheckBox(
                        streams_frame,
                        text=f"{i}: {language} ({stream.get('codec_name', '?')}, "
                             f"{stream.get('channels', '?')}ch)",
                        variable=var,
                    )
                    box.pack(fill="x", padx=4, pady=2)
                    if tags.get("title"):
                        CTkToolTip(box, tags["title"])
                    opts["_audio_track_vars"].append(var)
                    opts["_audio_defaults"].append(
                        bool((stream.get("disposition") or {}).get("default"))
                    )

                ctk.CTkLabel(
                    streams_frame, text="Subtitles", anchor="w",
                    font=ctk.CTkFont(weight="bold"),
                ).pack(fill="x", padx=4, pady=(8, 2))
                if not subtitle_streams:
                    ctk.CTkLabel(streams_frame, text="No subtitles", anchor="w").pack(
                        fill="x", padx=4
                    )
                for i, stream in enumerate(subtitle_streams):
                    tags = stream.get("tags", {}) or {}
                    language = tags.get("language", "und")
                    codec = SUBTITLE_CODEC_NAMES.get(
                        stream.get("codec_name"), stream.get("codec_name", "?")
                    )
                    forced = (stream.get("disposition") or {}).get("forced")
                    var = ctk.BooleanVar(value=True)
                    box = ctk.CTkCheckBox(
                        streams_frame,
                        text=f"{i}: {language} ({codec}{', forced' if forced else ''})",
                        variable=var,
                    )
                    box.pack(fill="x", padx=4, pady=2)
                    if tags.get("title"):
                        CTkToolTip(box, tags["title"])
                    opts["_subtitle_track_vars"].append(var)

            show_streams_message("Select a video to list its audio and subtitle tracks.")

            # The buttons are packed first (from the bottom) so they always get
            # their full height; the track list then takes whatever is left and
            # scrolls. Packed the other way round, the list squeezed the
            # Trim & SAVE / Abort buttons out of sight.
            action_frame = ctk.CTkFrame(left_col, fg_color="transparent")
            action_frame.pack(side="bottom", fill="x")
            state["action_frame"] = action_frame
            streams_frame.pack(side="top", fill="both", expand=True, pady=(0, 6))

            def show_important_info():
                title = "Clip & Track Editor - Important Information"
                self._center_next_messagebox(
                    title,
                    text_width=min(
                        int(self.winfo_width() * 0.65),
                        int(720 * self.winfo_fpixels("1i") / 96),
                    ),
                )
                messagebox.showinfo(
                    title,
                    "The Clip & Track Editor does two jobs, and it can do both at once:\n"
                    "  • Trim a section out of a video.\n"
                    "  • Choose which audio languages and subtitles to keep.\n\n"
                    "Nothing is re-encoded. The video, audio and subtitles are copied "
                    "exactly as they are, \nso saving is very fast and there is no loss "
                    "of quality.\n\n"
                    "HOW TO USE IT\n"
                    "  1. Select a video file. The output filename is generated for you "
                    "(ending in \"[trim]\"), but you can change it.\n"
                    "  2. Move the slider under the preview (or use the -10s ... +10s buttons, "
                    "or type a time) to the first frame to keep, and click \"Set Start Position\"; "
                    "then to the last, and click \"Set End Position\". The bar in the green Trim "
                    "Video panel shows the part kept in green and the parts cut in yellow and black "
                    "stripes; Clear keeps the whole video.\n"
                    "  3. Use the play controls to preview the selected section.\n"
                    "  4. Under \"Keep in Output\", tick the audio tracks and subtitles "
                    "you want and untick the rest.\n"
                    "  5. Click \"Trim & SAVE\". You can Abort while it is saving.\n\n"
                    "EDITING LANGUAGES ONLY\n"
                    "To change the tracks without trimming, leave the trim cleared "
                    "(from the beginning to the end). \nYou get the full video back with only "
                    "the audio and subtitles you ticked, \ne.g. to remove unwanted dubbed "
                    "languages or foreign subtitles.\n\n"
                    "AUDIO TRACKS\n"
                    "  • Each track shows its number, language, format and channel count. "
                    "Hover over a track to see its title, if it has one.\n"
                    "  • If you untick the track that players choose automatically, the "
                    "first ticked track takes over that role.\n"
                    "  • If you untick every audio track, you will be asked to confirm, "
                    "because the clip will have no sound.\n\n"
                    "SUBTITLES\n"
                    "  • Each subtitle shows its number, language and format. \"forced\" "
                    "marks subtitles that only translate foreign dialogue or signs.\n"
                    "  • Text subtitles (SRT, ASS) and picture subtitles (PGS, VobSub) are "
                    "both copied unchanged.\n"
                    "  • Fonts embedded in the file (used by styled ASS subtitles) are kept "
                    "as long as at least one subtitle is ticked.\n\n"
                    "THINGS TO KNOW\n"
                    "  • Because nothing is re-encoded, the cut can only fall on a "
                    "keyframe, so the start may be slightly off from the handle.\n"
                    "  • Language codes come from the file itself. \"und\" means the "
                    "track has no language tag.\n"
                    "  • Keep the same file type as the original (e.g. MKV to MKV). Some "
                    "types, such as MP4, can't hold every subtitle format.",
                )

            important_btn = ctk.CTkButton(
                action_frame, text="\u26A0  Important Information",
                fg_color=WARN_FILL, hover_color=WARN_HOVER, border_color="#6b5a2e",
                text_color=AMBER, font=ctk.CTkFont(size=12, weight="bold"),
                command=show_important_info,
            )
            important_btn.pack(fill="x", pady=(0, 8))

            def update_play_button_state(playing, paused=False):
                if not playing:
                    play_pause_btn.configure(text="\u25b6")
                    stop_ctrl_btn.configure(state="disabled")
                else:
                    play_pause_btn.configure(text="\u25b6" if paused else "\u23f8")
                    stop_ctrl_btn.configure(state="normal")

            def monitor_playback(process):
                process.wait()
                def finished():
                    if self._trim_play_process is process:
                        self._trim_play_process = None
                        self._trim_play_window_title = None
                        self._trim_play_hwnd = None
                        state["playback_paused"] = False
                        state["embedded_hwnd"] = None
                        stop_ticker()
                        show_preview_label()
                        update_play_button_state(False)
                        progress_slider.set(0)
                        update_time_label(0)
                        expand_btn.configure(state="disabled")
                        volume_btn.configure(state="disabled")
                self._run_on_main(finished)

            def catch_linux_window(window_title, pid, host):
                """Move ffplay's window into the panel while it's still hidden,
                so it never appears on the desktop. Returns at once when it's
                caught: the caller then shows it in the panel, which ffplay
                waits for before it draws any video. Runs in a worker."""
                deadline = time.time() + 5
                last_resort_at = time.time() + 3
                while time.time() < deadline:
                    if self._trim_play_window_title != window_title:
                        return None
                    # Only a quick scan of top-level windows while waiting: a
                    # whole-desktop search can take over a second and the
                    # hidden window would be missed (it shows within ~0.1 s).
                    found = self._find_ffplay_hwnd(window_title, pid, deep=False)
                    if found:
                        if not (host[0] and X11.claim_hidden(found, *host)):
                            # Already on screen: take it from the window
                            # manager instead (it will be seen briefly).
                            X11.release_from_wm(found)
                        return found
                    if time.time() > last_resort_at:
                        # Not caught by now: it may have slipped past and be
                        # showing already, so search the whole desktop once.
                        last_resort_at = deadline
                        found = self._find_ffplay_hwnd(window_title, pid, deep=True)
                        if found:
                            X11.release_from_wm(found)
                            return found
                    time.sleep(0.01)
                return None

            def try_embed(window_title, pid=None, host=(None, 0, 0)):
                def worker():
                    hwnd = None
                    if sys.platform.startswith("linux"):
                        hwnd = catch_linux_window(window_title, pid, host)
                    else:
                        for _ in range(25):
                            hwnd = self._find_ffplay_hwnd(window_title)
                            if hwnd:
                                break
                            time.sleep(0.1)
                    if hwnd and not sys.platform.startswith("linux"):
                        self._prepare_embed(hwnd, *host)

                    def apply():
                        # Bail out quietly if playback was stopped/replaced
                        # while we were waiting for the window to appear.
                        if self._trim_play_window_title != window_title:
                            return
                        if not hwnd:
                            log_box = opts.get("_log_box")
                            if log_box:
                                self._log(
                                    log_box,
                                    "Couldn't find the preview window to embed it -- "
                                    "it may still open separately.\n",
                                )
                            show_preview_label()
                            return
                        # Cache the hwnd regardless of embed success -- pause
                        # and mute need it directly since, once embedded, the
                        # window is a child and title-based lookups stop working.
                        self._trim_play_hwnd = hwnd
                        if self._embed_external_window(hwnd, video_host):
                            state["embedded_hwnd"] = hwnd
                            self._move_embedded_window(
                                hwnd,
                                max(video_host.winfo_width(), 1),
                                max(video_host.winfo_height(), 1),
                            )
                        else:
                            show_preview_label()
                            log_box = opts.get("_log_box")
                            if log_box:
                                self._log(
                                    log_box,
                                    "Couldn't embed the preview window; it will play "
                                    "in a separate window instead.\n",
                                )
                            self._bring_ffplay_to_front(window_title)
                        expand_btn.configure(state="normal")
                        volume_btn.configure(state="normal")

                    self._run_on_main(apply)

                threading.Thread(target=worker, daemon=True).start()

            def start_playback(offset=0.0):
                log_box = opts.get("_log_box")
                input_path = state.get("current_input")
                if not input_path or not os.path.isfile(input_path):
                    if log_box:
                        self._log(log_box, "Error: Select a video first.\n")
                    return
                start = opts.get("start_seconds")
                end = opts.get("end_seconds")
                if start is None or end is None or end <= start:
                    if log_box:
                        self._log(log_box, "Error: Define a valid trim range first.\n")
                    return
                player_path = self._ffplay_path
                if not player_path or not os.path.isfile(player_path):
                    if log_box:
                        self._log(
                            log_box,
                            "Error: ffplay not found. Place ffplay next to ffmpeg "
                            "(or on PATH) to enable range playback.\n",
                        )
                    return
                segment_duration = end - start
                offset = max(0.0, min(offset, max(segment_duration - 0.05, 0.0)))
                # Always stop any clip already playing (this tab or a prior one)
                # before starting a new one, so audio never overlaps.
                self._stop_trim_playback()
                stop_ticker()
                show_video_host()
                video_host.update_idletasks()
                host = (video_host.winfo_id(), video_host.winfo_width(), video_host.winfo_height())
                window_title = f"Trim Range Preview - {os.path.basename(input_path)}"
                if sys.platform.startswith("linux"):
                    # The window is moved into the panel before ffplay shows
                    # it (see try_embed), so place and size it to fill the panel.
                    placement = ["-left", "0", "-top", "0"]
                    if host[1] > 1 and host[2] > 1:
                        placement += ["-x", str(host[1]), "-y", str(host[2])]
                else:
                    # Open off-screen, so the window isn't seen flashing up
                    # before it's moved into the preview panel.
                    placement = ["-left", "-10000", "-top", "-10000"]
                cmd = [
                    player_path, "-hide_banner", "-autoexit",
                    "-window_title", window_title,
                    *placement,
                    "-ss", self._format_seconds_as_timecode(start + offset),
                    "-t", self._format_seconds_as_timecode(segment_duration - offset),
                    input_path,
                ]
                state["segment_duration"] = segment_duration
                state["playback_offset_base"] = offset
                state["playback_started_at"] = time.time()
                state["playback_paused"] = False
                state["user_seeking"] = False
                progress_slider.configure(to=max(segment_duration, 0.001))
                progress_slider.set(offset)
                update_time_label(offset)

                def worker():
                    try:
                        player_kwargs = dict(PLAYER_SUBPROCESS_KWARGS)
                        if sys.platform.startswith("linux"):
                            # On Wayland desktops, make ffplay use XWayland
                            # like Tk does, so its window can be embedded.
                            player_kwargs["env"] = dict(os.environ, SDL_VIDEODRIVER="x11")
                        process = subprocess.Popen(cmd, **player_kwargs)
                    except Exception as exc:
                        if log_box:
                            # exc is cleared when the except block ends, so
                            # build the message now, not inside the lambda.
                            message = f"Error launching player: {exc}\n"
                            self._run_on_main(lambda: self._log(log_box, message))
                        return
                    self._trim_play_process = process
                    self._trim_play_window_title = window_title
                    self._run_on_main(lambda: update_play_button_state(True, False))
                    try_embed(window_title, process.pid, host)
                    self._run_on_main(start_ticker)
                    monitor_playback(process)

                threading.Thread(target=worker, daemon=True).start()

            def toggle_pause():
                process = self._trim_play_process
                hwnd = self._trim_play_hwnd
                log_box = opts.get("_log_box")
                if not process or process.poll() is not None:
                    return
                sent = self._send_ffplay_pause_toggle(hwnd)
                if not sent:
                    if log_box:
                        self._log(
                            log_box,
                            "Couldn't reach the player window to toggle pause -- "
                            "click into it and press Spacebar.\n",
                        )
                    return
                now_paused = not state.get("playback_paused", False)
                if now_paused:
                    state["playback_offset_base"] = elapsed()
                else:
                    state["playback_started_at"] = time.time()
                state["playback_paused"] = now_paused
                update_play_button_state(True, now_paused)

            def play_or_pause():
                process = self._trim_play_process
                if process and process.poll() is None:
                    toggle_pause()
                else:
                    # From the position slider's point if it's inside the part
                    # being kept, otherwise from the start of it.
                    start = opts.get("start_seconds") or 0.0
                    end = opts.get("end_seconds") or 0.0
                    position = state.get("position", 0.0)
                    start_playback(offset=position - start if start <= position < end - 0.05 else 0.0)

            def toggle_mute():
                hwnd = self._trim_play_hwnd
                log_box = opts.get("_log_box")
                if not hwnd:
                    return
                sent = self._send_ffplay_key(hwnd, 0x4D)  # VK 'M'
                if not sent and log_box:
                    self._log(log_box, "Couldn't reach the player window to toggle mute.\n")

            def pop_out():
                hwnd = self._trim_play_hwnd
                if not hwnd:
                    return
                if self._unembed_window(hwnd):
                    state["embedded_hwnd"] = None
                    show_preview_label()

            def stop_playback():
                self._stop_trim_playback()
                state["playback_paused"] = False
                state["embedded_hwnd"] = None
                stop_ticker()
                show_preview_label()
                update_play_button_state(False)
                progress_slider.set(0)
                update_time_label(0)
                expand_btn.configure(state="disabled")
                volume_btn.configure(state="disabled")

            # ---- Time row, as in Little Freddy: step buttons either side of
            # the position slider, and the time. Under the slider (the same
            # column, so the same width) the Trim Video panel; Save Current
            # Frame as Image sits to its right. ----
            state["position"] = 0.0
            state["fps"] = None
            px = ctk.ScalingTracker.get_widget_scaling(frame) or 1.0
            time_row = ctk.CTkFrame(frame, fg_color="transparent")
            time_row.pack(fill="x", pady=(0, 5))
            time_row.grid_columnconfigure(3, weight=1)

            def nav(text, seconds, frames, tip, column):
                btn = ctk.CTkButton(time_row, text=text, width=46, height=26, font=ctk.CTkFont(size=12),
                                    command=lambda: step_time(seconds, frames))
                btn.grid(row=0, column=column, padx=2)
                CTkToolTip(btn, tip)

            nav("-10s", -10, 0, "Back 10 seconds", 0)
            nav("-1s", -1, 0, "Back 1 second  ( , )", 1)
            nav("-1f", 0, -1, "Back one frame", 2)
            nav("+1f", 0, 1, "Forward one frame", 4)
            nav("+1s", 1, 0, "Forward 1 second  ( . )", 5)
            nav("+10s", 10, 0, "Forward 10 seconds", 6)
            time_entry = ctk.CTkEntry(time_row, width=100, justify="center")
            time_entry.insert(0, "--:--:--")
            time_entry.grid(row=0, column=7, padx=(6, 0))
            CTkToolTip(time_entry, "Type a time (e.g. 1:23 or 83.5) and press Enter")
            position_slider = ctk.CTkSlider(
                time_row, from_=0, to=1, number_of_steps=1000, state="disabled",
                progress_color=BORDER, button_color=DISABLED, button_hover_color=DISABLED,
                command=lambda value: go_to_time(float(value), from_slider=True),
            )
            position_slider.set(0)
            position_slider.grid(row=0, column=3, sticky="ew", padx=6)

            panel = ctk.CTkFrame(time_row, fg_color=TRIM_PANEL, corner_radius=6)
            panel.grid(row=1, column=3, sticky="ew", padx=6, pady=(8, 0))
            # The trim bar: green for the part being kept, hazard stripes where it's cut.
            range_bar = tk.Canvas(panel, height=max(8, round(11 * px)), bg=TRIM_PANEL,
                                  highlightthickness=0, bd=0)
            range_bar.pack(fill="x", pady=(round(6 * px), 0))
            range_bar.bind("<Configure>", lambda _e: draw_range_bar())
            controls = ctk.CTkFrame(panel, fg_color="transparent")
            controls.pack(fill="x", padx=round(9 * px), pady=(5, 6))
            trim_font = ctk.CTkFont(size=13, weight="bold")

            def trim_button(text, which, side, tip):
                # width=40 is only a minimum, so the shorter names can shrink it (see fit_trim_panel).
                btn = ctk.CTkButton(controls, text=text, width=40, height=28, corner_radius=8, font=trim_font,
                                    fg_color=TRIM_BRIGHT, hover_color=TRIM_HOVER, text_color=TRIM_TEXT,
                                    command=lambda: set_trim_point(which))
                btn.pack(side=side)
                CTkToolTip(btn, tip)
                return btn

            start_btn = trim_button("Set Start Position", "start", "left", "The new clip starts here  ( [ )")
            end_btn = trim_button("Set End Position", "end", "right", "The new clip ends here  ( ] )")
            small = ctk.CTkFont(size=12)
            start_label = ctk.CTkLabel(controls, text="", font=small, anchor="w")
            start_label.pack(side="left", padx=(10, 0))
            end_label = ctk.CTkLabel(controls, text="", font=small, anchor="e")
            end_label.pack(side="right", padx=(0, 10))
            middle = ctk.CTkFrame(controls, fg_color="transparent")
            middle.place(relx=0.5, rely=0.5, anchor="center")  # stays centred whatever the times say
            title = ctk.CTkLabel(middle, text="Trim Video", text_color=TRIM_TEXT,
                                 font=ctk.CTkFont(size=17, weight="bold"))
            title.pack(side="left", padx=(0, 10))
            clear = ctk.CTkButton(middle, text="Clear", width=50, height=22, corner_radius=6,
                                  font=ctk.CTkFont(size=11), fg_color=TRIM_DARK, hover_color="#06703a",
                                  text_color="#d9f7c4", command=lambda: clear_trim())
            clear.pack(side="left")
            CTkToolTip(clear, "Keep the whole video")
            trim = {"mode": None, "wide": False, "needs": None, "busy": False}

            frame_btn = ctk.CTkButton(time_row, text="Save Current Frame as Image", width=200, height=28,
                                      state="disabled", command=lambda: save_frame())
            frame_btn.grid(row=1, column=4, columnspan=4, sticky="se", pady=(8, 0))
            CTkToolTip(frame_btn, "Save the picture at this point as an image")

            # The Trim Video panel is as wide as the position slider, which gets
            # narrow in a small window. It then uses the fullest layout that still
            # fits; if even the smallest won't fit under the slider, the panel
            # stretches across the whole row (Save Current Frame goes below it).
            layouts = (  # (button names, show the times, show the title, Clear's text)
                (("Set Start Position", "Set End Position"), True, True, "Clear"),
                (("Set Start", "Set End"), True, True, "Clear"),
                (("Set Start", "Set End"), False, True, "Clear"),
                (("Set Start", "Set End"), False, False, "Clear"),
                (("Start", "End"), False, False, "\u2715"),
            )

            def apply_trim_layout(mode):
                names, show_times, show_title, clear_text = layouts[mode]
                trim["mode"] = mode
                start_btn.configure(text=names[0])
                end_btn.configure(text=names[1])
                clear.configure(text=clear_text, width=50 if clear_text == "Clear" else 26)
                if show_times:
                    start_label.pack(side="left", padx=(10, 0), after=start_btn)
                    end_label.pack(side="right", padx=(0, 10), after=end_btn)
                else:
                    start_label.pack_forget()
                    end_label.pack_forget()
                if show_title:
                    title.pack(side="left", padx=(0, 10), before=clear)
                else:
                    title.pack_forget()

            def measure_trim_layouts():
                """The width each layout needs, measured once with the real fonts."""
                controls.update_idletasks()
                buttons = {}
                for names, _times, _title, _clear in layouts:
                    if names not in buttons:
                        start_btn.configure(text=names[0])
                        end_btn.configure(text=names[1])
                        controls.update_idletasks()
                        buttons[names] = start_btn.winfo_reqwidth() + end_btn.winfo_reqwidth()
                saved = start_label.cget("text")
                widths = []
                for sample in ("from the beginning", "from 00:00:00.00"):
                    start_label.configure(text=sample)
                    start_label.update_idletasks()
                    widths.append(start_label.winfo_reqwidth())
                start_label.configure(text=saved)
                times = 2 * (max(widths) + round(10 * px))
                title_w = middle.winfo_reqwidth()  # the title with Clear beside it
                clears = {}
                for *_rest, text in layouts:
                    clear.configure(text=text, width=50 if text == "Clear" else 26)
                    clear.update_idletasks()
                    clears[text] = clear.winfo_reqwidth()
                gaps = round(24 * px)
                apply_trim_layout(0)
                return [buttons[names] + (times if show_times else 0) + (title_w if show_title else clears[c])
                        + gaps for names, show_times, show_title, c in layouts]

            def fit_trim_panel():
                if trim["busy"] or time_row.winfo_width() < 50:
                    return
                trim["busy"] = True
                try:
                    if trim["needs"] is None:
                        trim["needs"] = measure_trim_layouts()
                    inner = round(2 * 6 + 2 * 9 * px)  # the panel's own margins, either side
                    # The slider's column gets what the row's other widgets leave over.
                    used = 0
                    for widget in time_row.grid_slaves(row=0):
                        if widget is position_slider:
                            continue
                        pad = widget.grid_info().get("padx", 0)
                        pads = [int(v) for v in (pad if isinstance(pad, (tuple, list))
                                                 else str(pad).split())] or [0]
                        used += widget.winfo_reqwidth() + (sum(pads) if len(pads) > 1 else 2 * pads[0])
                    under_slider = time_row.winfo_width() - used - inner
                    wide = under_slider < trim["needs"][-1]
                    if wide != trim["wide"]:
                        trim["wide"] = wide
                        if wide:
                            panel.grid_configure(column=0, columnspan=8)
                            frame_btn.grid_configure(row=2, column=0, columnspan=8, sticky="e")
                        else:
                            panel.grid_configure(column=3, columnspan=1)
                            frame_btn.grid_configure(row=1, column=4, columnspan=4, sticky="se")
                    room = time_row.winfo_width() - inner if wide else under_slider
                    mode = next((i for i, need in enumerate(trim["needs"]) if need <= room), len(layouts) - 1)
                    if mode != trim["mode"]:
                        apply_trim_layout(mode)
                finally:
                    trim["busy"] = False

            time_row.bind("<Configure>", lambda _e: self.after_idle(fit_trim_panel), add="+")
            self.after_idle(fit_trim_panel)

            def draw_range_bar():
                c = range_bar
                c.delete("all")
                w, h = c.winfo_width(), c.winfo_height()
                inset = round(9 * px)  # lines up with the slider's track
                duration = state.get("duration")
                if not duration:
                    c.create_rectangle(inset, 0, w - inset, h, fill=TRIM_DARK, outline="")
                    return
                # Hazard stripes along the whole bar, then the kept part in green
                # over them, so only the parts being cut show the stripes. The
                # stripes are fixed to the bar, so they don't crawl as the trim moves.
                c.create_rectangle(inset, 0, w - inset, h, fill=TRIM_CUT, outline="")
                stripe = max(6, h)  # one black stripe and one yellow gap
                for x in range(inset - h, w - inset, stripe):
                    c.create_polygon(x, h, x + stripe / 2, h, x + stripe / 2 + h, 0, x + h, 0,
                                     fill=TRIM_STRIPE, outline="")
                # Tidy the stripes' slanted ends off past each end of the bar.
                c.create_rectangle(0, 0, inset, h, fill=TRIM_PANEL, outline="")
                c.create_rectangle(w - inset, 0, w, h, fill=TRIM_PANEL, outline="")
                x0 = inset + (w - 2 * inset) * opts["start_seconds"] / duration
                x1 = inset + (w - 2 * inset) * opts["end_seconds"] / duration
                c.create_rectangle(x0, 0, x1, h, fill=TRIM_BRIGHT, outline="")

            def show_time(seconds):
                time_entry.delete(0, "end")
                time_entry.insert(0, self._format_seconds_as_timecode(seconds))

            def go_to_time(seconds, from_slider=False):
                duration = state.get("duration")
                if not duration:
                    return
                seconds = max(0.0, min(seconds, max(duration - 0.05, 0.0)))
                state["position"] = seconds
                if not from_slider:
                    position_slider.set(seconds)
                show_time(seconds)
                schedule_preview(seconds, opts)

            def step_time(seconds=0, frames=0):
                if not state.get("duration"):
                    return
                fps = state.get("fps") or 25.0
                go_to_time(state["position"] + seconds + frames / fps)

            def on_time_typed(_event=None):
                seconds = self._parse_timecode_to_seconds(time_entry.get())
                if seconds is None or not state.get("duration"):
                    show_time(state["position"]) if state.get("duration") else None
                    return "break"
                go_to_time(seconds)
                return "break"

            time_entry.bind("<Return>", on_time_typed)

            def set_trim_point(which):
                duration = state.get("duration")
                if not duration:
                    return
                t = round(state["position"], 3)
                start, end = opts["start_seconds"], opts["end_seconds"]
                if which == "start":
                    if t >= end - 0.1:
                        end = duration  # starting after the old end: keep to the very end
                    start = t
                else:
                    if t < 0.1:
                        return  # nothing would be left
                    if t <= start + 0.1:
                        start = 0.0
                    end = t
                range_changed(start, end)

            def clear_trim():
                if state.get("duration"):
                    range_changed(0.0, state["duration"])

            def update_labels(start, end):
                duration = max(0.0, end - start)
                opts["start_seconds"] = start
                opts["end_seconds"] = end
                whole = state.get("duration")
                trimmed_start = start > 0.0
                trimmed_end = bool(whole) and end < whole - 0.01
                start_label.configure(
                    text=f"from {self._format_seconds_as_timecode(start)}" if trimmed_start
                    else "from the beginning",
                    text_color="#ffffff" if trimmed_start else "#bfe8c8")
                end_label.configure(
                    text=f"to {self._format_seconds_as_timecode(end)}" if trimmed_end else "to the end",
                    text_color="#ffffff" if trimmed_end else "#bfe8c8")
                draw_range_bar()
                range_label.configure(
                    text=(
                        f"Selected: {self._format_seconds_as_timecode(start)} - "
                        f"{self._format_seconds_as_timecode(end)}  "
                        f"({self._format_seconds_as_timecode(duration)})"
                    )
                )
                # Keep the transport bar's total time in sync with the
                # selected range, reset to the (new) start position.
                state["segment_duration"] = duration
                progress_slider.configure(to=max(duration, 0.001))
                progress_slider.set(0)
                update_time_label(0)

            def range_changed(start, end):
                # A new trim invalidates whatever's currently playing (it was
                # for the old range), so stop it first, then sync the transport
                # bar to the new range at time-zero.
                if self._trim_play_process and self._trim_play_process.poll() is None:
                    stop_playback()
                update_labels(start, end)

            def save_frame():
                """Save the picture at the current point as an image."""
                input_path = state.get("current_input")
                if not input_path or not state.get("duration") or state.get("saving_frame"):
                    return
                if not self._ffmpeg_path or not os.path.isfile(self._ffmpeg_path):
                    return
                seconds = state["position"]
                stamp = self._format_seconds_as_timecode(seconds).replace(":", "-").replace(".", "_")
                name = self._name_tags(os.path.splitext(os.path.basename(input_path))[0],
                                       f"_frame_{stamp}") + ".png"
                path = filedialog.asksaveasfilename(
                    initialdir=self._get_output_dir(input_path) or None, initialfile=name,
                    defaultextension=".png",
                    filetypes=[("PNG image", "*.png"), ("JPEG image", "*.jpg *.jpeg")],
                )
                if not path:
                    return
                cmd = [self._ffmpeg_path, "-hide_banner", "-ss", f"{seconds:.3f}", "-i", input_path,
                       "-frames:v", "1"]
                is_jpeg = path.lower().endswith((".jpg", ".jpeg"))
                vf = self._picture_filters(self._picture_facts_for(input_path), jpeg=is_jpeg)
                if vf:
                    cmd += ["-vf", vf]  # the colours as players show them
                if is_jpeg:
                    cmd += ["-q:v", "2"]
                cmd += ["-update", "1", path, "-y"]
                state["saving_frame"] = True
                frame_btn.configure(state="disabled")
                log_box = opts.get("_log_box")

                def worker():
                    try:
                        result = subprocess.run(cmd, capture_output=True, text=True, errors="replace",
                                                timeout=120, **SUBPROCESS_WINDOW_KWARGS)
                        ok, detail = result.returncode == 0 and os.path.isfile(path), result.stderr
                    except Exception as exc:
                        ok, detail = False, str(exc)

                    def done():
                        state["saving_frame"] = False
                        frame_btn.configure(state="normal" if state.get("duration") else "disabled")
                        if log_box is None:
                            return
                        if ok:
                            self._log(log_box, f"Frame saved: {path}\n")
                        else:
                            self._log(log_box, "Save Current Frame as Image failed:\n"
                                      + "\n".join(detail.strip().splitlines()[-12:]) + "\n")
                    self._run_on_main(done)

                threading.Thread(target=worker, daemon=True).start()

            # Keyboard, as in Little Freddy: [ and ] set the trim, comma and full
            # stop step a second -- while this tool is showing, and not in a text box.
            def on_key(action):
                if not parent.winfo_ismapped() or not state.get("duration"):
                    return None
                if isinstance(self.focus_get(), (tk.Entry, tk.Text)):
                    return None
                action()
                return "break"

            for sequence, action in (("<bracketleft>", lambda: set_trim_point("start")),
                                     ("<bracketright>", lambda: set_trim_point("end")),
                                     ("<comma>", lambda: step_time(-1)),
                                     ("<period>", lambda: step_time(1))):
                self.bind(sequence, lambda _e, a=action: on_key(a), add="+")

            def apply_preview(ok, request_id, seconds):
                if request_id != state["request_id"]:
                    return
                if not ok:
                    opts["preview_label"].configure(
                        image=None,
                        text="Preview unavailable for this position.",
                    )
                    return
                try:
                    image = PilImage.open(state["preview_path"])
                    image.load()
                    width, height = image.size
                    # Capped so image + control bar + range label fit inside
                    # main_row's fixed 340px height without squashing the bar.
                    scale = min(640 / width, 240 / height, 1.0)
                    preview_size = (max(1, round(width * scale)), max(1, round(height * scale)))
                    preview_image = ctk.CTkImage(
                        light_image=image, dark_image=image, size=preview_size
                    )
                    opts["preview_label"].configure(image=preview_image, text="")
                    opts["preview_image"] = preview_image
                    range_label.configure(
                        text=(
                            f"Preview: {self._format_seconds_as_timecode(seconds)}  |  "
                            f"Selected: {self._format_seconds_as_timecode(opts['start_seconds'])} - "
                            f"{self._format_seconds_as_timecode(opts['end_seconds'])}"
                        )
                    )
                except Exception:
                    opts["preview_label"].configure(
                        image=None, text="Preview extracted but could not be loaded."
                    )

            def extract_preview(seconds):
                input_path = state.get("current_input")
                if not input_path or not os.path.isfile(input_path):
                    return
                if not self._ffmpeg_path or not os.path.isfile(self._ffmpeg_path):
                    opts["preview_label"].configure(
                        image=None, text="ffmpeg not found -- set its location in Settings."
                    )
                    return
                state["request_id"] += 1
                request_id = state["request_id"]
                vf = self._picture_filters(self._picture_facts_for(input_path),
                                           jpeg=state["preview_path"].lower().endswith(".jpg"))
                cmd = [
                    self._ffmpeg_path, "-hide_banner", "-y",
                    "-ss", self._format_seconds_as_timecode(seconds),
                    "-i", input_path, "-frames:v", "1", *(["-vf", vf] if vf else []), "-update", "1",
                    "-sws_flags", "accurate_rnd+spline", state["preview_path"],
                ]

                def worker():
                    try:
                        result = subprocess.run(
                            cmd, capture_output=True, timeout=20, **SUBPROCESS_WINDOW_KWARGS
                        )
                        ok = result.returncode == 0 and os.path.isfile(state["preview_path"])
                    except Exception:
                        ok = False
                    self._run_on_main(lambda: apply_preview(ok, request_id, seconds))

                threading.Thread(target=worker, daemon=True).start()

            def schedule_preview(seconds, _opts):
                if state.get("preview_job"):
                    try:
                        self.after_cancel(state["preview_job"])
                    except Exception:
                        pass
                state["preview_job"] = self.after(150, lambda: extract_preview(seconds))

            def on_duration_ready(duration, input_path):
                if state.get("current_input") != input_path:
                    return
                if duration is None or duration <= 0:
                    state["duration"] = None
                    opts["preview_label"].configure(
                        image=None, text="Could not determine video duration."
                    )
                    return
                state["duration"] = duration
                position_slider.configure(
                    state="normal", from_=0, to=max(duration - 0.05, 0.05),
                    number_of_steps=max(100, min(2000, int(duration))),
                    progress_color=BLUE, button_color=BLUE, button_hover_color=BLUE_HOVER)
                frame_btn.configure(state="normal")
                update_labels(0.0, duration)
                go_to_time(0.0)

            def load_input(input_path):
                if input_path == state.get("current_input"):
                    return
                self._stop_trim_playback()
                state["playback_paused"] = False
                state["embedded_hwnd"] = None
                stop_ticker()
                show_preview_label()
                update_play_button_state(False)
                progress_slider.set(0)
                update_time_label(0)
                expand_btn.configure(state="disabled")
                volume_btn.configure(state="disabled")
                state["current_input"] = input_path
                state["duration"] = None
                state["position"] = 0.0
                state["fps"] = None
                position_slider.set(0)
                position_slider.configure(state="disabled", progress_color=BORDER,
                                          button_color=DISABLED, button_hover_color=DISABLED)
                frame_btn.configure(state="disabled")
                time_entry.delete(0, "end")
                time_entry.insert(0, "--:--:--")
                update_labels(0.0, 1.0)
                opts["preview_label"].configure(
                    image=None, text="Reading video duration..."
                )
                opts["_audio_track_vars"] = []
                opts["_audio_defaults"] = []
                opts["_subtitle_track_vars"] = []
                show_streams_message("Reading tracks...")

                def probe_duration():
                    duration = self._get_media_duration_seconds(input_path)
                    self._run_on_main(lambda: on_duration_ready(duration, input_path))

                def probe_streams():
                    data = self._probe_full(input_path) or {}
                    streams = data.get("streams", [])
                    audio = [s for s in streams if s.get("codec_type") == "audio"]
                    video = next((s for s in streams if s.get("codec_type") == "video"), {})
                    fps = (self._parse_rate(video.get("avg_frame_rate"))
                           or self._parse_rate(video.get("r_frame_rate")))
                    if state.get("current_input") == input_path:
                        state["fps"] = fps  # for the +1f / -1f buttons
                    subtitles = [s for s in streams if s.get("codec_type") == "subtitle"]
                    self._run_on_main(lambda: populate_streams(audio, subtitles, input_path))

                threading.Thread(target=probe_duration, daemon=True).start()
                threading.Thread(target=probe_streams, daemon=True).start()

            opts["_input_change_callbacks"].append(load_input)

            update_labels(0.0, 1.0)

            # Force geometry to settle immediately rather than lazily on the
            # next idle pass -- without this, the very first paint (before
            # any tab switch, resize, or video load nudges Tk into
            # recomputing layout) can render the control bar cramped even
            # though everything is sized correctly from then on. A follow-up
            # pass shortly after covers CTk's canvas-based widgets (rounded
            # buttons/slider), which don't always fully re-settle from a
            # synchronous update during construction alone.
            self.update_idletasks()
            self.after(50, self.update_idletasks)

        def cmd_builder(ffmpeg, inp, out, opts):
            start = self._format_seconds_as_timecode(opts["start_seconds"])
            duration = self._format_seconds_as_timecode(
                opts["end_seconds"] - opts["start_seconds"]
            )
            cmd = [
                ffmpeg, "-hide_banner", "-i", inp,
                "-ss", start,
                "-t", duration,
                "-map", "0:v:0",
            ]

            track_vars = opts.get("_audio_track_vars", [])
            if track_vars:
                kept = [i for i, var in enumerate(track_vars) if var.get()]
                for i in kept:
                    cmd.extend(["-map", f"0:a:{i}"])
                # If the source's default track was dropped, flag the first
                # kept track as default so players still auto-select audio.
                defaults = opts.get("_audio_defaults", [])
                if kept and not any(defaults[i] for i in kept if i < len(defaults)):
                    cmd.extend(["-disposition:a:0", "default"])
            else:
                # Tracks not probed (ffprobe missing/failed) -- keep them all.
                cmd.extend(["-map", "0:a?"])

            sub_vars = opts.get("_subtitle_track_vars", [])
            if sub_vars:
                kept_subs = [i for i, var in enumerate(sub_vars) if var.get()]
                for i in kept_subs:
                    cmd.extend(["-map", f"0:s:{i}"])
            else:
                # Tracks not probed (or none present) -- keep whatever exists.
                kept_subs = None
                cmd.extend(["-map", "0:s?"])
            if kept_subs is None or kept_subs:
                # Attachments carry the fonts that MKV ASS subtitles rely on.
                cmd.extend(["-map", "0:t?"])

            cmd.extend([
                "-c", "copy",
                "-avoid_negative_ts", "make_zero",
                out, "-y",
            ])
            return cmd

        def confirm(input_path, opts):
            track_vars = opts.get("_audio_track_vars", [])
            if track_vars and not any(var.get() for var in track_vars):
                return messagebox.askyesno(
                    "No Audio Selected",
                    "No audio tracks are ticked, so the trimmed clip will have no sound.\n\n"
                    "Continue anyway?",
                )
            return True

        def validate(input_path, opts):
            start = opts.get("start_seconds")
            end = opts.get("end_seconds")
            if start is None or end is None:
                return "Select a video and define a trim range."
            if end <= start:
                return "The trim end must be after the trim start."
            duration = self._get_media_duration_seconds(input_path)
            if duration is not None and end > duration + 0.01:
                return "The trim range extends beyond the end of the video."
            return None

        self._build_tool_panel(
            parent,
            help_text="ℹ️  Clip & Track Editor\nCuts a section of video and/or picks the audio and subtitle tracks to keep, without re-encoding.\n"
                "Extremely fast \u2014 it simply copies the frames within your chosen range.\n\n"
                "Optimisations Applied:\n"
                "  - Output Seeking Alignment: Prevents the first few seconds from starting on a black screen or glitching.\n"
                "  - Zeroed Timestamps: Stabilises metadata clocks so the file drops seamlessly into DaVinci Resolve.\n\n"
                "Trim Video: move the slider under the preview to a point (or use -10s / -1s / -1f / +1f / "
                "+1s / +10s, or type a time and press Enter), then click Set Start Position or Set End "
                "Position. Keyboard: [ and ] set the start and end, comma and full stop step a second. "
                "The bar shows the part kept in green and the parts cut in yellow and black stripes; "
                "Clear keeps the whole video. Save Current Frame as Image saves the picture at the "
                "slider's point.\n\n"
                "Use the transport bar under the preview to play the selected range: "
                "\u25b6/\u23f8 toggles play/pause, \u23f9 stops, drag the scrubber to seek, "
                "\U0001f50a toggles mute, and \u2922 pops the preview out into its own window. "
                "Choosing a different clip automatically stops any preview in progress.\n\n"
                "Keep in Output:\n"
                "  - Tick the audio tracks (languages) to keep; untick any you don't need.\n"
                "  - Tick the subtitle tracks to keep; untick any you don't need. "
                "Embedded fonts are carried over whenever at least one subtitle is kept.\n\n"
                "ℹ️  FFmpeg command (example keeping audio tracks 0 and 1 plus subtitle track 0):\n"
                "ffmpeg.exe -hide_banner -i <input> -ss 00:00:30 -t 00:01:00 -map 0:v:0 -map 0:a:0 -map 0:a:1 -map 0:s:0 -map 0:t? -c copy -avoid_negative_ts make_zero <output> -y\n\n"
                "Select a file above and click Trim & SAVE to begin.\n",

            cmd_builder=cmd_builder,
            output_namer=lambda inp, opts: self._suffixed_output(inp, "_trim"),
            options_builder=options_builder,
            validate=validate,
            confirm=confirm,
            button_container=lambda: state["action_frame"],
            vertical_buttons=True,
            run_label="Trim & SAVE",
        )

    def _build_still_frame_tab(self, parent):
        EXT = {"PNG": ".png", "JPEG": ".jpg"}
        state = {
            "current_input": None,
            "duration": None,
            "slider_max": None,
            "step_seconds": 1.0,
            "request_id": 0,
            "debounce_job": None,
            "syncing": False,
            "preview_path": os.path.join(
                tempfile.gettempdir(), f"ffmpeg_toolkit_preview_{os.getpid()}.jpg"
            ),
        }

        def options_builder(frame, opts, on_change):
            row1 = ctk.CTkFrame(frame, fg_color="transparent")
            row1.pack(fill="x")
            ctk.CTkLabel(row1, text="Timecode (HH:MM:SS or seconds):", anchor="w").pack(
                side="left", padx=(0, 5)
            )
            opts["timecode"] = ctk.CTkEntry(row1, width=120)
            opts["timecode"].insert(0, "00:00:01")
            opts["timecode"].pack(side="left", padx=(0, 20))

            ctk.CTkLabel(row1, text="Format:", anchor="w").pack(side="left", padx=(0, 5))
            opts["format"] = ctk.StringVar(value="PNG")
            ctk.CTkOptionMenu(
                row1, variable=opts["format"], values=list(EXT.keys()), width=100,
                command=lambda _v: on_change()
            ).pack(side="left")

            duration_row = ctk.CTkFrame(frame, fg_color="transparent")
            duration_row.pack(fill="x", pady=(10, 2))

            opts["duration_label"] = ctk.CTkLabel(
                duration_row, text="Select a video above to enable the scrubber.",
                anchor="w", text_color=AMBER,
            )
            opts["duration_label"].pack(side="left", fill="x", expand=True)

            state["button_slot"] = ctk.CTkFrame(duration_row, fg_color="transparent")
            state["button_slot"].pack(side="right")

            slider_row = ctk.CTkFrame(frame, fg_color="transparent")
            slider_row.pack(fill="x", pady=(0, 8))
            opts["slider"] = ctk.CTkSlider(
                slider_row, from_=0, to=1, number_of_steps=1000, state="disabled",
            )
            opts["slider"].set(0)
            opts["slider"].pack(fill="x", side="left", expand=True, padx=(0, 10))

            opts["slider_label"] = ctk.CTkLabel(slider_row, text="--:--:--.--", width=90, anchor="e")
            opts["slider_label"].pack(side="left")

            preview_frame = ctk.CTkFrame(frame, fg_color=INSET, border_width=1, border_color=BORDER)
            preview_frame.pack(fill="x", pady=(0, 5))
            opts["preview_image_label"] = ctk.CTkLabel(
                preview_frame,
                text="No preview yet -- select a video, then drag the slider.",
                height=280,
            )
            opts["preview_image_label"].pack(pady=10)

            status_row = ctk.CTkFrame(frame, fg_color="transparent")
            status_row.pack(fill="x")

            opts["preview_status_label"] = ctk.CTkLabel(
                status_row, text="", anchor="w", text_color=MUTED
            )
            opts["preview_status_label"].pack(side="left")

            opts["preview_status_label2"] = ctk.CTkLabel(
                status_row, text="", anchor="w", text_color=MUTED
            )
            opts["preview_status_label2"].pack(side="left")

            def set_time_display(seconds):
                state["syncing"] = True
                try:
                    opts["slider"].set(seconds)
                    opts["slider_label"].configure(text=self._format_seconds_as_timecode(seconds))
                    opts["timecode"].delete(0, "end")
                    opts["timecode"].insert(0, self._format_seconds_as_timecode(seconds))
                finally:
                    state["syncing"] = False

            def entry_to_slider(*_args):
                if state["syncing"] or state["duration"] is None:
                    return
                requested = self._parse_timecode_to_seconds(opts["timecode"].get().strip())
                if requested is None:
                    return
                requested = max(0.0, min(requested, state["duration"]))
                set_time_display(requested)
                schedule_preview(requested, opts, state)

            opts["timecode"].bind("<Return>", entry_to_slider)
            opts["timecode"].bind("<FocusOut>", entry_to_slider)

            def slider_moved(value):
                if state["syncing"] or state["duration"] is None:
                    return
                seconds = float(value)
                state["syncing"] = True
                try:
                    opts["slider_label"].configure(text=self._format_seconds_as_timecode(seconds))
                    opts["timecode"].delete(0, "end")
                    opts["timecode"].insert(0, self._format_seconds_as_timecode(seconds))
                finally:
                    state["syncing"] = False
                schedule_preview(seconds, opts, state)

            opts["slider"].configure(command=slider_moved)

            def nudge_slider(direction):
                if state["duration"] is None or state.get("slider_max") is None:
                    return
                current = float(opts["slider"].get())
                step = state.get("step_seconds", 1.0)
                new_value = max(0.0, min(current + direction * step, state["slider_max"]))
                set_time_display(new_value)
                schedule_preview(new_value, opts, state)

            key_target = getattr(opts["slider"], "_canvas", opts["slider"])
            opts["_slider_key_target"] = key_target
            key_target.bind("<Left>", lambda _e: nudge_slider(-1))
            key_target.bind("<Right>", lambda _e: nudge_slider(1))
            key_target.bind("<Button-1>", lambda _e: key_target.focus_set(), add="+")

        def schedule_preview(seconds, opts, state):
            if state.get("debounce_job"):
                try:
                    self.after_cancel(state["debounce_job"])
                except Exception:
                    pass
            state["debounce_job"] = self.after(
                120, lambda: extract_preview(seconds, opts, state)
            )

        def extract_preview(seconds, opts, state):
            input_path = state.get("current_input")
            if not input_path or not os.path.isfile(input_path):
                return
            if not self._ffmpeg_path or not os.path.isfile(self._ffmpeg_path):
                opts["preview_status_label"].configure(
                    text="ffmpeg not found -- set its location in Settings.",
                    text_color=MUTED,
                )
                opts["preview_status_label2"].configure(text="", text_color=MUTED)
                return

            state["request_id"] += 1
            my_request_id = state["request_id"]
            opts["preview_status_label"].configure(
                text=f"Extracting frame at {self._format_seconds_as_timecode(seconds)} ...",
                text_color=MUTED,
            )
            opts["preview_status_label2"].configure(text="", text_color=MUTED)

            def worker():
                timecode_str = self._format_seconds_as_timecode(seconds)
                preview_path = state["preview_path"]
                vf = self._picture_filters(self._picture_facts_for(input_path),
                                           jpeg=preview_path.lower().endswith(".jpg"))
                cmd = [
                    self._ffmpeg_path, "-hide_banner", "-y",
                    "-ss", timecode_str, "-i", input_path,
                    "-frames:v", "1",
                    *(["-vf", vf] if vf else []),
                    "-update", "1",
                    "-sws_flags", "accurate_rnd+spline",
                    preview_path,
                ]
                try:
                    # Windows console suppression applied to eliminate black window popup
                    result = subprocess.run(
                        cmd,
                        capture_output=True,
                        timeout=20,
                        **SUBPROCESS_WINDOW_KWARGS
                    )
                    ok = result.returncode == 0 and os.path.isfile(preview_path)
                except Exception:
                    ok = False
                self._run_on_main(lambda: apply_preview_result(ok, my_request_id, seconds, opts, state))

            threading.Thread(target=worker, daemon=True).start()

        def apply_preview_result(ok, request_id, seconds, opts, state):
            if request_id != state["request_id"]:
                return
            if not ok:
                opts["preview_status_label"].configure(
                    text=f"Couldn't extract a frame at {self._format_seconds_as_timecode(seconds)}.",
                    text_color=MUTED,
                )
                opts["preview_status_label2"].configure(text="", text_color=MUTED)
                return
            try:
                img = PilImage.open(state["preview_path"])
                img.load()
            except Exception:
                opts["preview_status_label"].configure(text="Preview extracted but couldn't be loaded.", text_color=MUTED)
                opts["preview_status_label2"].configure(text="", text_color=MUTED)
                return

            max_w, max_h = 480, 270
            width, height = img.size
            scale = min(max_w / width, max_h / height, 1.0)
            preview_size = (max(1, round(width * scale)), max(1, round(height * scale)))
            preview_image = ctk.CTkImage(light_image=img, dark_image=img, size=preview_size)
            opts["preview_image_label"].configure(image=preview_image, text="")
            opts["_preview_ctk_image"] = preview_image
            opts["preview_status_label"].configure(
                text=f"Previewing frame at {self._format_seconds_as_timecode(seconds)}.",
                text_color=AMBER,
            )
            opts["preview_status_label2"].configure(
                text=" Adjust slider, then click SAVE.",
                text_color=LINK,
            )

        def refresh_duration(input_path, opts, state):
            if not input_path or not os.path.isfile(input_path):
                return
            if input_path == state.get("current_input"):
                return

            state["current_input"] = input_path
            opts["duration_label"].configure(
                text="Reading video metadata...",
                text_color=AMBER
            )

            # Asynchronous background duration resolution to keep UI completely responsive
            def async_probe():
                duration = self._get_media_duration_seconds(input_path)
                self._run_on_main(lambda: on_duration_ready(duration, input_path, opts, state))

            threading.Thread(target=async_probe, daemon=True).start()

        def on_duration_ready(duration, input_path, opts, state):
            if state.get("current_input") != input_path:
                return
            state["duration"] = duration

            if duration is None:
                opts["duration_label"].configure(
                    text="Could not determine video length -- scrubber disabled, enter timecode manually.",
                    text_color=AMBER,
                )
                opts["slider"].configure(state="disabled")
                opts["preview_image_label"].configure(
                    image=None, text="No preview available -- enter a timecode and click Run."
                )
                opts["preview_status_label"].configure(text="", text_color=MUTED)
                opts["preview_status_label2"].configure(text="", text_color=MUTED)
                return

            opts["duration_label"].configure(
                text=f"Video length: {self._format_seconds_as_timecode(duration)}  -- drag slider to preview.",
                text_color=AMBER,
            )
            steps = max(100, min(2000, int(duration)))
            slider_max = max(duration - 0.05, 0.05)
            state["slider_max"] = slider_max
            state["step_seconds"] = slider_max / steps
            opts["slider"].configure(state="normal", from_=0, to=slider_max, number_of_steps=steps)

            opts["preview_image_label"].configure(image=None, text="Loading first-frame preview...")
            opts["preview_status_label"].configure(text="", text_color=MUTED)
            opts["preview_status_label2"].configure(text="", text_color=MUTED)
            opts["slider"].set(0)
            opts["slider_label"].configure(text="00:00:00.00")
            opts["timecode"].delete(0, "end")
            opts["timecode"].insert(0, "00:00:00")
            schedule_preview(0.0, opts, state)

            key_target = opts.get("_slider_key_target", opts["slider"])
            try:
                key_target.focus_set()
            except Exception:
                pass

        def cmd_builder(ffmpeg, inp, out, opts):
            timecode = opts["timecode"].get().strip()
            requested_seconds = self._parse_timecode_to_seconds(timecode) or 0.0

            FAST_SEEK_BUFFER = 5.0
            if requested_seconds > FAST_SEEK_BUFFER:
                fast_seek = requested_seconds - FAST_SEEK_BUFFER
                precise_seek = FAST_SEEK_BUFFER
            else:
                fast_seek = 0.0
                precise_seek = requested_seconds

            facts = self._picture_facts_for(inp)
            vf = self._picture_filters(facts, jpeg=out.lower().endswith((".jpg", ".jpeg")))
            opts["_notes"] = self._picture_notes(facts, tonemapped=bool(self._tonemap_filter(facts)))
            return [
                ffmpeg, "-hide_banner",
                "-ss", self._format_seconds_as_timecode(fast_seek), "-i", inp,
                "-ss", self._format_seconds_as_timecode(precise_seek),
                "-frames:v", "1",
                *(["-vf", vf] if vf else []),
                "-update", "1",
                "-sws_flags", "accurate_rnd+spline",
                out, "-y"
            ]

        def validate(input_path, opts):
            timecode_text = opts["timecode"].get().strip()
            if not timecode_text:
                return "Timecode is required."

            requested_seconds = self._parse_timecode_to_seconds(timecode_text)
            if requested_seconds is None:
                return f"'{timecode_text}' isn't a valid timecode (use HH:MM:SS or seconds)."
            if requested_seconds < 0:
                return "Timecode can't be negative."

            if state.get("current_input") == input_path and state.get("duration") is not None:
                duration_seconds = state["duration"]
            else:
                duration_seconds = self._get_media_duration_seconds(input_path)
            if duration_seconds is not None and requested_seconds >= duration_seconds:
                return (
                    f"NO SUCH TIME\n"
                    f"This video is only "
                    f"{self._format_seconds_as_timecode(duration_seconds)} long.\n"
                    f"You requested {timecode_text}."
                )
            return None

        def output_namer(inp, opts):
            refresh_duration(inp, opts, state)
            return self._suffixed_output(inp, "_frame", ext=EXT[opts["format"].get()])

        self._build_tool_panel(
            parent,
            help_text=(
                "\u2139\ufe0f  Still Frame Export\n"
                "Extracts a single frame from your video and saves it as an image.\n"
                "Useful for thumbnails, reference shots, or grabbing a frame for colour grading.\n\n"
                "Optimisations Applied:\n"
                "  - Frame-Accurate Output Seeking: Bypasses keyframe restrictions to extract the exact frame requested.\n"
                "  - High-Fidelity Color Retention: Disables basic bilinear filtering so reference shots stay color-accurate.\n\n"
                "ℹ️  FFmpeg command:\n"
                "ffmpeg.exe -hide_banner -i <input> -ss 00:01:30 -frames:v 1 -sws_flags accurate_rnd+spline <output>.png -y\n\n"
                "Select a file above and click Run to begin.\n"

            ),
            cmd_builder=cmd_builder,
            output_namer=output_namer,
            options_builder=options_builder,
            validate=validate,
            output_filetypes=[("PNG files", "*.png"), ("JPEG files", "*.jpg"), ("All files", "*.*")],
            on_success=lambda inp, out, opts: self._show_image_preview(out, opts.get("_log_box")),
            show_run_abort=False,
            save_label="Save",
            button_container=lambda: state["button_slot"],
        )

    def _build_extract_audio_tab(self, parent):
        FORMATS = {
            "WAV (PCM)": (".wav", ["-c:a", "pcm_s16le"]),
            "AAC (192k)": (".m4a", ["-c:a", "aac", "-b:a", "192k"]),
        }

        ALL_TRACKS_LABEL = "All tracks (one file each)"
        NO_TRACKS_LABEL = "First audio track"
        # Shared by every label in the left column (Input/Output File too),
        # so the boxes and menus all start at the same edge.
        LABEL_WIDTH = 120
        # ffmpeg channel layouts that include a front-centre (FC) channel,
        # where film mixes put most of the dialogue.
        CENTRE_LAYOUTS = {
            "3.0", "3.0(back)", "3.1", "4.0", "4.1", "5.0", "5.0(side)",
            "5.1", "5.1(side)", "6.0", "6.1", "6.1(back)", "7.0", "7.0(front)",
            "7.1", "7.1(wide)", "7.1(wide-side)", "7.1(top)", "hexagonal", "octagonal",
        }

        def has_centre(track):
            layout = track.get("layout") or ""
            if layout:
                return layout in CENTRE_LAYOUTS
            # No layout reported: 6+ channels is almost always 5.1 or wider.
            return isinstance(track.get("channels"), int) and track["channels"] >= 6

        def is_surround(track):
            return isinstance(track.get("channels"), int) and track["channels"] > 2

        ORIGINAL_LABEL = "Original channels"
        # Channels menu label -> (name suffix, ffmpeg args, which tracks it applies to).
        CHANNEL_MODES = {
            ORIGINAL_LABEL: ("", [], lambda t: True),
            # -ac 2 uses ffmpeg's standard downmix: centre and surrounds are
            # folded into left/right at reduced level, so nothing clips.
            "Stereo downmix": ("_stereo", ["-ac", "2"], is_surround),
            "Dialogue only (centre channel)": ("_dialogue", ["-af", "pan=mono|c0=FC"], has_centre),
        }

        def options_builder(frame, opts, on_change):
            top_row = ctk.CTkFrame(frame, fg_color="transparent")
            top_row.pack(fill="x")
            ctk.CTkLabel(top_row, text="Format:", width=LABEL_WIDTH, anchor="w").pack(
                side="left", padx=(0, 5)
            )
            opts["format"] = ctk.StringVar(value="WAV (PCM)")
            ctk.CTkOptionMenu(
                top_row, variable=opts["format"], values=list(FORMATS.keys()), width=140,
                command=lambda _v: on_change()
            ).pack(side="left")

            ctk.CTkLabel(top_row, text="Audio Track:", anchor="w").pack(side="left", padx=(20, 5))
            opts["track"] = ctk.StringVar(value=NO_TRACKS_LABEL)
            opts["_audio_tracks"] = []
            # Menu label -> track index, or "all".
            opts["_track_choices"] = {}
            track_menu = ctk.CTkOptionMenu(
                top_row, variable=opts["track"], values=[NO_TRACKS_LABEL], width=320,
                command=lambda _v: track_changed(),
            )
            track_menu.pack(side="left")

            channels_row = ctk.CTkFrame(frame, fg_color="transparent")
            channels_row.pack(fill="x", pady=(8, 0))
            ctk.CTkLabel(channels_row, text="Surround Options:", width=LABEL_WIDTH, anchor="w").pack(
                side="left", padx=(0, 5)
            )
            opts["channels"] = ctk.StringVar(value=ORIGINAL_LABEL)
            channels_menu = ctk.CTkOptionMenu(
                channels_row, variable=opts["channels"], values=[ORIGINAL_LABEL],
                width=260, command=lambda _v: on_change(), state="disabled",
            )
            channels_menu.pack(side="left")
            CTkToolTip(
                channels_menu,
                "Offered for surround (5.1 / 7.1) tracks:\n"
                "  Stereo downmix - folds all channels into ordinary left/right stereo.\n"
                "  Dialogue only - saves just the centre channel as mono,\n"
                "  which in most films is mainly the dialogue.",
            )

            def track_changed():
                # Only offer the channel modes the chosen track(s) can use.
                choice = selected_track(opts)
                tracks = opts["_audio_tracks"]
                if choice == "all":
                    chosen = tracks
                elif isinstance(choice, int):
                    chosen = [tracks[choice]]
                else:
                    chosen = []
                values = [
                    label for label, (_s, _a, applies) in CHANNEL_MODES.items()
                    if label == ORIGINAL_LABEL or any(applies(t) for t in chosen)
                ]
                channels_menu.configure(
                    values=values, state="normal" if len(values) > 1 else "disabled"
                )
                if opts["channels"].get() not in values:
                    opts["channels"].set(ORIGINAL_LABEL)
                on_change()

            probed = {"path": None}

            def refresh_tracks(input_path):
                # on_change (Format/Track) also fires this callback; only
                # re-probe and reset the track selection when the input changes.
                if input_path == probed["path"]:
                    return
                probed["path"] = input_path
                tracks = self._probe_audio_tracks(input_path)
                opts["_audio_tracks"] = tracks
                choices = {}
                for i, track in enumerate(tracks):
                    language = track["language"]
                    name = LANGUAGE_NAMES.get(language.lower())
                    label_bits = [f"Track {i}: {name} ({language})" if name else f"Track {i}: {language}"]
                    if track.get("title"):
                        label_bits.append(f"\"{track['title']}\"")
                    label_bits.append(f"({track['codec']}, {track['channels']}ch)")
                    choices[" ".join(label_bits)] = i
                if len(tracks) > 1:
                    choices[ALL_TRACKS_LABEL] = "all"
                if not choices:
                    choices[NO_TRACKS_LABEL] = None
                opts["_track_choices"] = choices
                values = list(choices)
                track_menu.configure(values=values)
                opts["track"].set(values[0])
                # Also regenerates the output name, which was generated
                # before the tracks were known.
                track_changed()

            opts["_input_change_callbacks"].append(refresh_tracks)

        def selected_track(opts):
            return opts["_track_choices"].get(opts["track"].get())

        def per_track_path(out, index, track):
            stem, ext = os.path.splitext(out)
            tag = f"{index}_{track['language']}"
            return f"{self._add_name_tag(stem, tag)}{ext}"

        def output_namer(inp, opts):
            ext = FORMATS[opts["format"].get()][0]
            tracks = opts["_audio_tracks"]
            choice = selected_track(opts)
            suffix = "_extracted"
            # Tag single-track picks with the language when there's a choice of several.
            if isinstance(choice, int) and len(tracks) > 1:
                suffix += f"_{tracks[choice]['language']}"
            suffix += CHANNEL_MODES[opts["channels"].get()][0]
            return self._suffixed_output(inp, suffix, ext=ext)

        def cmd_builder(ffmpeg, inp, out, opts):
            _ext, codec_args = FORMATS[opts["format"].get()]
            cmd = [ffmpeg, "-hide_banner", "-i", inp]
            choice = selected_track(opts)
            _suffix, mode_args, applies = CHANNEL_MODES[opts["channels"].get()]

            def filter_for(track):
                # With "All tracks", tracks the mode can't apply to are saved as-is.
                return mode_args if applies(track) else []

            if choice == "all":
                # One ffmpeg run, one output file per track.
                for i, track in enumerate(opts["_audio_tracks"]):
                    cmd.extend([
                        "-map", f"0:a:{i}", *filter_for(track), *codec_args,
                        per_track_path(out, i, track),
                    ])
            elif isinstance(choice, int):
                track = opts["_audio_tracks"][choice]
                cmd.extend(["-map", f"0:a:{choice}", *filter_for(track), *codec_args, out])
            else:
                # Tracks not probed -- WAV holds only one stream, so take the first.
                cmd.extend(["-map", "0:a:0?", *codec_args, out])
            cmd.append("-y")
            return cmd

        self._build_tool_panel(
            parent,
            help_text="ℹ️  Extract Audio\nPulls the audio track out of your video file.\n"
                "Pulls the audio track out of your video file as a standalone audio file.\n"
                "WAV gives you uncompressed audio; AAC gives you a smaller compressed file.\n\n"
                "Optimisations Applied:\n"
                "  - Safe Stream Mapping: Changed from a forced layout to a flexible tracking layout. This prevents extracting a director's commentary track by accident.\n"
                "  - True Container Packaging: AAC streams are now safely packaged into standard .m4a wrappers for wide compatibility.\n\n"
                "Audio Track:\n"
                "  - Lists every audio track (language) in the file. Pick one to save just that track; "
                "its language code is added to the output name (e.g. [extracted_eng].wav).\n"
                "  - \"All tracks (one file each)\" saves every track as its own file, named after the Output File "
                "with the track number and language added (e.g. [extracted_0_tur].wav, [extracted_1_eng].wav).\n\n"
                "Surround Options (offered when the chosen track is surround, e.g. 5.1 / 7.1):\n"
                "  - Original channels: saves the track exactly as it is.\n"
                "  - Stereo downmix: folds all the channels into ordinary left/right stereo, for playback "
                "on TVs, headphones or editing timelines that expect stereo (stereo is added to the name's tags). "
                "FFmpeg adds: -ac 2\n"
                "  - Dialogue only (centre channel): in surround film mixes, dialogue sits mostly in the centre channel, "
                "so this saves just that channel as mono (_dialogue is added to the name). Expect some music and "
                "effects to remain, as mixers often put a little of both in the centre. "
                "FFmpeg adds: -af \"pan=mono|c0=FC\"\n"
                "  - With \"All tracks\", tracks a mode can't apply to (e.g. stereo tracks) are saved as they are.\n\n"
                "ℹ️  FFmpeg commands (example extracting audio track 1):\n"
                "WAV: ffmpeg.exe -hide_banner -i <input> -map 0:a:1 -c:a pcm_s16le <output>.wav -y\n"
                "AAC: ffmpeg.exe -hide_banner -i <input> -map 0:a:1 -c:a aac -b:a 192k <output>.m4a -y\n\n"
                "Select a file above and click Run to begin.\n",

            cmd_builder=cmd_builder,
            output_namer=output_namer,
            options_builder=options_builder,
            output_filetypes=[("Audio files", "*.wav *.m4a"), ("All files", "*.*")],
            label_width=LABEL_WIDTH,
        )

    def _build_strip_audio_tab(self, parent):
        def cmd_builder(ffmpeg, inp, out, opts):
            return [
                ffmpeg, "-hide_banner", "-i", inp, 
                "-map", "0:v", 
                "-map", "0:s?", 
                "-c:v", "copy", 
                "-c:s", "copy", 
                "-an", 
                out, "-y"
            ]

        self._build_tool_panel(
            parent,
            help_text="ℹ️  Strip Audio\nRemoves audio tracks while keeping video and subtitles intact.\n"
                "Removes all audio tracks from the file, keeping the video and subtitles perfectly intact.\n"
                "Useful for preparing files when you plan to completely replace the audio timeline in DaVinci Resolve.\n\n"
                "Optimisations Applied:\n"
                "  - Complete Video Mapping: Preserves embedded cover art, posters, and alternate video thumbnails instead of dropping them.\n"
                "  - Subtitle Preservation: Automatically keeps embedded subtitle streams (-map 0:s?) untouched while isolating the video.\n\n"
                "ℹ️  FFmpeg command:\n"
                "ffmpeg.exe -hide_banner -i <input> -map 0:v -map 0:s? -c:v copy -c:s copy -an <output> -y\n\n"
                "Select a file above and click Run to begin.\n",


            cmd_builder=cmd_builder,
            output_namer=lambda inp, opts: self._suffixed_output(inp, "_noaudio"),
        )

    def _build_audio_accessibility_tab(self, parent):
        LOUDNESS_OPTIONS = [
            "-14 LUFS  (YouTube / Spotify)",
            "-16 LUFS  (Apple Music)",
            "-20 LUFS  (Custom Accentuation)",
            "-23 LUFS  (Broadcast / EBU R128)",
            "-27 LUFS  (Netflix / Amazon)",
        ]

        ALL_TRACKS_LABEL = "All Tracks (keep every audio track)"

        IMAGE_SUBTITLE_CODECS = {"hdmv_pgs_subtitle", "dvd_subtitle", "dvb_subtitle", "xsub"}

        CONTAINER_FORMATS = {
            "MKV (Matroska)": ".mkv",
            "MOV (QuickTime)": ".mov",
            "MP4 (Compatibility)": ".mp4",
        }

        button_holder = {}
        # Option labels share this width, and the Input/Output File labels
        # (plus their 5px gap) match it, so every box and menu lines up.
        LABEL_WIDTH = 105

        def options_builder(frame, opts, on_change):
            track_frame = ctk.CTkFrame(frame, fg_color="transparent")
            track_frame.pack(fill="x", pady=(0, 4))
            ctk.CTkLabel(track_frame, text="Audio Track:", width=LABEL_WIDTH, anchor="w").pack(side="left")
            opts["track"] = ctk.StringVar(value=ALL_TRACKS_LABEL)
            opts["_audio_tracks"] = []
            track_menu = ctk.CTkOptionMenu(
                track_frame, values=[ALL_TRACKS_LABEL], variable=opts["track"], width=320
            )
            track_menu.pack(side="left")

            multi_lang_icon = ctk.CTkLabel(
                track_frame, text="", image=self._multi_lang_icon_image
            )
            if self._multi_lang_icon_image is not None:
                CTkToolTip(multi_lang_icon, "Multiple languages detected in this file")

            probed = {"path": None}

            def refresh_tracks(input_path):
                # on_change (Mode/Codec/Format etc.) also fires this callback; only
                # re-probe and reset the track selection when the input file changes.
                if input_path == probed["path"]:
                    return
                probed["path"] = input_path
                tracks = self._probe_audio_tracks(input_path)
                opts["_audio_tracks"] = tracks
                values = [ALL_TRACKS_LABEL]
                for i, track in enumerate(tracks):
                    label_bits = [f"Track {i}: {track['language']}"]
                    if track.get("title"):
                        label_bits.append(f"\"{track['title']}\"")
                    label_bits.append(f"({track['codec']}, {track['channels']}ch)")
                    values.append(" ".join(label_bits))
                track_menu.configure(values=values)
                opts["track"].set(values[0])

                distinct_langs = {
                    t.get("language") for t in tracks
                    if t.get("language") and t.get("language") != "und"
                }
                if self._multi_lang_icon_image is not None and len(distinct_langs) > 1:
                    multi_lang_icon.pack(side="left", padx=(8, 0))
                else:
                    multi_lang_icon.pack_forget()

                data = self._probe_full(input_path) or {}
                opts["_subtitle_streams"] = [
                    s for s in data.get("streams", []) if s.get("codec_type") == "subtitle"
                ]
                # Video streams (a cover picture is one, marked attached_pic) and MKV
                # attachments (e.g. subtitle fonts), for MKV saves (see cover_args).
                opts["_video_streams"] = [s for s in data.get("streams", []) if s.get("codec_type") == "video"]
                opts["_attachments"] = sum(1 for s in data.get("streams", []) if s.get("codec_type") == "attachment")
                fill_subtitle_list()
                if opts["_subtitle_streams"]:
                    subs_frame.pack(fill="x", pady=(0, 4), after=mix_frame)
                else:
                    subs_frame.pack_forget()

            opts["_input_change_callbacks"].append(refresh_tracks)

            mode_frame = ctk.CTkFrame(frame, fg_color="transparent")
            mode_frame.pack(fill="x", pady=(0, 4))
            ctk.CTkLabel(mode_frame, text="Mode:", width=LABEL_WIDTH, anchor="w").pack(side="left")
            opts["mode"] = ctk.StringVar(value="Dynamic Normaliser")

            loudness_frame = ctk.CTkFrame(frame, fg_color="transparent")
            ctk.CTkLabel(loudness_frame, text="Target Loudness:", width=LABEL_WIDTH, anchor="w").pack(side="left")
            opts["loudness"] = ctk.StringVar(value="-16 LUFS  (Apple Music)")
            ctk.CTkOptionMenu(
                loudness_frame, values=LOUDNESS_OPTIONS, variable=opts["loudness"], width=260,
                command=lambda _v: on_change(),
            ).pack(side="left")

            def toggle_loudness(mode):
                if mode == "Loudness Compression":
                    loudness_frame.pack(fill="x", pady=(0, 4), before=codec_frame)
                else:
                    loudness_frame.pack_forget()
                on_change()

            ctk.CTkSegmentedButton(
                mode_frame,
                values=["Dynamic Normaliser", "Loudness Compression"],
                variable=opts["mode"],
                command=toggle_loudness,
            ).pack(side="left")

            codec_frame = ctk.CTkFrame(frame, fg_color="transparent")
            codec_frame.pack(fill="x", pady=(0, 4))
            ctk.CTkLabel(codec_frame, text="Output Codec:", width=LABEL_WIDTH, anchor="w").pack(side="left")
            opts["codec"] = ctk.StringVar(value="PCM (Resolve/Editing)")
            ctk.CTkSegmentedButton(
                codec_frame,
                values=["PCM (Resolve/Editing)", "AAC (Server Storage)"],
                variable=opts["codec"],
                command=lambda _v: on_change(),
            ).pack(side="left")

            format_frame = ctk.CTkFrame(frame, fg_color="transparent")
            format_frame.pack(fill="x", pady=(0, 4))
            ctk.CTkLabel(format_frame, text="Output Format:", width=LABEL_WIDTH, anchor="w").pack(side="left")
            opts["format"] = ctk.StringVar(value="MKV (Matroska)")
            ctk.CTkSegmentedButton(
                format_frame,
                values=list(CONTAINER_FORMATS.keys()),
                variable=opts["format"],
                command=lambda _v: on_change(),
            ).pack(side="left")

            mix_frame = ctk.CTkFrame(frame, fg_color="transparent")
            mix_frame.pack(fill="x", pady=(0, 4))
            ctk.CTkLabel(mix_frame, text="Channels:", width=LABEL_WIDTH, anchor="w").pack(side="left")
            opts["channels"] = ctk.StringVar(value="Original Layout")
            ctk.CTkSegmentedButton(
                mix_frame,
                values=["Original Layout", "Stereo Downmix (Clear Dialogue)"],
                variable=opts["channels"]
            ).pack(side="left")

            button_holder["frame"] = ctk.CTkFrame(mix_frame, fg_color="transparent")
            button_holder["frame"].pack(side="right")

            # Only shown (by refresh_tracks) when the input has subtitle tracks:
            # a tick box per track (all ticked to start with), like the Clip &
            # Track Editor's, with All / None and the Important Subtitle Info.
            opts["_subtitle_streams"] = []
            opts["_subtitle_vars"] = []
            subs_frame = ctk.CTkFrame(frame, fg_color="transparent")
            ctk.CTkLabel(subs_frame, text="Subtitles:", width=LABEL_WIDTH, anchor="nw").pack(
                side="left", anchor="n")
            subs_list = ctk.CTkFrame(subs_frame, fg_color="transparent")
            subs_list.pack(side="left", anchor="n", fill="x", expand=True)
            subs_side = ctk.CTkFrame(subs_frame, fg_color="transparent")
            subs_side.pack(side="right", anchor="n")
            ctk.CTkButton(
                subs_side, text="\u26A0  Important Subtitle Info", width=210,
                fg_color=WARN_FILL, hover_color=WARN_HOVER, border_color="#6b5a2e",
                text_color=AMBER, font=ctk.CTkFont(size=12, weight="bold"),
                command=lambda: show_subtitle_info(),
            ).pack(anchor="e")
            subs_all_none = ctk.CTkFrame(subs_side, fg_color="transparent")
            ctk.CTkButton(subs_all_none, text="All", width=60, height=24,
                          command=lambda: set_all_subtitles(True)).pack(side="left", padx=(0, 6))
            ctk.CTkButton(subs_all_none, text="None", width=60, height=24,
                          command=lambda: set_all_subtitles(False)).pack(side="left")

            def fill_subtitle_list():
                for child in subs_list.winfo_children():
                    child.destroy()
                opts["_subtitle_vars"] = []
                streams = opts["_subtitle_streams"]
                for i, stream in enumerate(streams):
                    var = ctk.BooleanVar(value=True)
                    box = ctk.CTkCheckBox(subs_list, text=subtitle_label(i, stream), variable=var,
                                          checkbox_width=18, checkbox_height=18,
                                          font=ctk.CTkFont(size=12))
                    box.pack(fill="x", pady=2)
                    title = (stream.get("tags", {}) or {}).get("title", "")
                    if title:
                        CTkToolTip(box, title)
                    opts["_subtitle_vars"].append(var)
                if len(streams) > 1:
                    subs_all_none.pack(anchor="e", pady=(6, 0))
                else:
                    subs_all_none.pack_forget()

            def set_all_subtitles(keep):
                for var in opts["_subtitle_vars"]:
                    var.set(keep)

            def show_subtitle_info():
                streams = opts.get("_subtitle_streams", [])
                track_lines = []
                has_image = has_non_mov_text = False
                for i, s in enumerate(streams):
                    codec = s.get("codec_name", "?")
                    language = (s.get("tags", {}) or {}).get("language", "und")
                    is_image = codec in IMAGE_SUBTITLE_CODECS
                    has_image = has_image or is_image
                    has_non_mov_text = has_non_mov_text or codec != "mov_text"
                    kind = "image" if is_image else "text"
                    track_lines.append(f"  • Subtitle {i}: {language} — {codec} ({kind})")

                safe = ["MKV"]
                if not has_non_mov_text:
                    safe.append("MOV")
                if not has_image:
                    safe.append("MP4")

                self._center_next_messagebox("Important Subtitle Info")
                messagebox.showinfo(
                    "Important Subtitle Info",
                    f"This file contains {len(streams)} subtitle track"
                    f"{'s' if len(streams) != 1 else ''}:\n"
                    + "\n".join(track_lines) + "\n\n"
                    f"Output formats that will succeed for this file: {', '.join(safe)}\n\n"
                    "The ticked subtitle tracks are carried into the converted file, whichever "
                    "Audio Track is selected. What happens to them depends on the Output Format:\n\n"
                    "MKV (Matroska)\n"
                    "  • Text subtitles (SRT, ASS): copied unchanged.\n"
                    "  • Image subtitles (PGS from Blu-ray, VobSub from DVD): copied unchanged.\n"
                    "  • Embedded fonts are not kept, so styled (ASS) subtitles fall back "
                    "to a plain font.\n\n"
                    "MOV (QuickTime)\n"
                    "  • Text subtitles: CONVERSION FAILS. Subtitles are copied as-is, but MOV "
                    "only accepts its own text subtitle format (mov_text), so SRT/ASS are rejected "
                    "with a \"codec not supported in container\" error.\n"
                    "  • Image subtitles: CONVERSION FAILS for the same reason.\n\n"
                    "MP4 (Compatibility)\n"
                    "  • Text subtitles: converted to MP4's own subtitle format (mov_text). "
                    "ASS styling (fonts, colours, positioning) is lost.\n"
                    "  • Image subtitles: CONVERSION FAILS. FFmpeg can't turn a picture "
                    "into text.\n\n"
                    "In all formats, subtitle language tags are preserved.\n\n"
                    "A failed conversion stops with an error, which can happen after a long PCM "
                    "encode. If in doubt, choose MKV.",
                    parent=self,
                )

        def subtitle_label(i, stream):
            """e.g. '2: English  "English (SDH)"  (PGS, forced)'."""
            tags = stream.get("tags", {}) or {}
            language = tags.get("language", "und")
            lang = LANGUAGE_NAMES.get(language, language)
            codec = SUBTITLE_CODEC_NAMES.get(stream.get("codec_name", "?"), stream.get("codec_name", "?"))
            disposition = stream.get("disposition", {}) or {}
            extras = [codec] + (["forced"] if disposition.get("forced") else []) + (
                ["default"] if disposition.get("default") else [])
            title = tags.get("title", "")
            named = f"  \"{title}\"" if title and title.lower() != lang.lower() else ""
            return f"{i}: {lang}{named}  ({', '.join(extras)})"

        def ticked_subtitles(opts):
            """Indexes (0:s:N) of the ticked subtitle tracks."""
            ticked = [var.get() for var in opts.get("_subtitle_vars", [])]
            return [i for i in range(len(opts.get("_subtitle_streams", [])))
                    if i >= len(ticked) or ticked[i]]

        def kept_subtitles(opts):
            """The ticked tracks, less any left out because the format can't hold them."""
            dropped = set(opts.get("_drop_subtitles") or ())
            return [i for i in ticked_subtitles(opts) if i not in dropped]

        def aac_rate(channels):
            """AAC bitrate (kb/s) for a track with this many channels: mono 128,
            stereo 256 (as before), surround up to 5.1 448, 7.1 512. A flat
            256k was too little for 5.1 kept as 5.1. (From Little Freddy 2.0.)"""
            try:
                channels = int(channels)
            except (TypeError, ValueError):
                channels = 2
            return 128 if channels <= 1 else 256 if channels == 2 else 448 if channels <= 6 else 512

        def aac_rates(opts):
            """[(channels, kb/s)] for each sound track in the new file, in order:
            the channels it will have (2 with Stereo Downmix)."""
            tracks = opts.get("_audio_tracks", [])
            selection = opts.get("track", ALL_TRACKS_LABEL)
            selection = selection.get() if hasattr(selection, "get") else selection
            if selection != ALL_TRACKS_LABEL and tracks:
                index = int(selection.split(":")[0].replace("Track", "").strip())
                tracks = tracks[index:index + 1]
            stereo = opts["channels"].get() == "Stereo Downmix (Clear Dialogue)"
            return [(2 if stereo else t.get("channels"), aac_rate(2 if stereo else t.get("channels")))
                    for t in (tracks or [{}])]

        def is_cover(stream):
            return bool((stream.get("disposition") or {}).get("attached_pic"))

        def cover_file(inp, stream, n):
            """A cover picture copied out of the video into a temporary file."""
            ext = ".png" if stream.get("codec_name") == "png" else ".jpg"
            path = os.path.join(tempfile.gettempdir(), f"fft_cover_{os.getpid()}_{n}{ext}")
            try:
                subprocess.run([self._ffmpeg_path, "-hide_banner", "-v", "error", "-i", inp,
                                "-map", f"0:{stream['index']}", "-c", "copy", "-frames:v", "1", "-update", "1",
                                path, "-y"], capture_output=True, timeout=30, **SUBPROCESS_WINDOW_KWARGS)
            except (OSError, subprocess.SubprocessError):
                return None
            if not os.path.isfile(path) or not os.path.getsize(path):
                return None
            self._temp_covers.add(path)
            return path

        def cover_args(inp, opts):
            """MKV only: keep the cover art and any other attachments (e.g. the
            fonts styled subtitles use). A cover is copied out into a small
            picture file and attached to the new MKV as an attachment named
            e.g. cover.jpg, the way Kodi, Plex and MKVToolNix expect: copying it
            across as a stream made it a second video track. (From Little Freddy 2.0.)"""
            attachments = opts.get("_attachments", 0)
            args = ["-map", "0:t?"] if attachments else []
            n = attachments  # the new attachments come after the copied ones
            for k, stream in enumerate([s for s in opts.get("_video_streams", []) if is_cover(s)], 1):
                picture = cover_file(inp, stream, k)
                if not picture:
                    continue
                png = picture.endswith(".png")
                tags = stream.get("tags", {}) or {}
                name = tags.get("filename") or f"cover{k if k > 1 else ''}.{'png' if png else 'jpg'}"
                mimetype = tags.get("mimetype") or ("image/png" if png else "image/jpeg")
                args += ["-attach", picture, f"-metadata:s:t:{n}", f"filename={name}",
                         f"-metadata:s:t:{n}", f"mimetype={mimetype}"]
                n += 1
            return args

        def cmd_builder(ffmpeg, inp, out, opts):
            if opts["mode"].get() == "Dynamic Normaliser":
                af = "dynaudnorm"
            else:
                lufs = opts["loudness"].get().split()[0]
                af = f"loudnorm=I={lufs}:LRA=7:TP=-2"
            if opts["channels"].get() == "Stereo Downmix (Clear Dialogue)":
                # Downmix FIRST, so the loudness target applies to the stereo that's
                # heard (downmixing afterwards left it several dB quieter).
                af = "aformat=channel_layouts=stereo," + af

            mkv = CONTAINER_FORMATS[opts["format"].get()] == ".mkv"
            videos = opts.get("_video_streams")
            if mkv and videos:
                # Only the main picture as a video track; covers become attachments (cover_args).
                main = next((k for k, s in enumerate(videos) if not is_cover(s)), None)
                cmd = [ffmpeg, "-i", inp] + (["-map", f"0:v:{main}"] if main is not None else []) + ["-c:v", "copy"]
            else:
                # MP4 / MOV keep a cover as their own cover picture when it's copied with the video.
                cmd = [ffmpeg, "-i", inp, "-map", "0:v", "-c:v", "copy"]

            selection = opts.get("track", ALL_TRACKS_LABEL)
            selection = selection.get() if hasattr(selection, "get") else selection
            tracks = opts.get("_audio_tracks", [])

            def with_rate(i):
                """loudnorm resamples to 192 kHz; put the track back to its own rate."""
                if "loudnorm" not in af:
                    return af
                rate = tracks[i].get("sample_rate") if i < len(tracks) else None
                return f"{af},aresample={rate or 48000}"

            if selection == ALL_TRACKS_LABEL or not tracks:
                cmd.extend(["-map", "0:a"])
                for i in range(max(len(tracks), 1)):
                    cmd.extend([f"-filter:a:{i}", with_rate(i)])
            else:
                track_index = int(selection.split(":")[0].replace("Track", "").strip())
                cmd.extend(["-map", f"0:a:{track_index}"])
                cmd.extend(["-af", with_rate(track_index)])

            if opts["channels"].get() == "Stereo Downmix (Clear Dialogue)":
                cmd.extend(["-ac", "2"])

            if opts["codec"].get() == "PCM (Resolve/Editing)":
                cmd.extend(["-c:a", "pcm_s16le"])
            else:
                # Each track its own bitrate, by the channels it will have.
                cmd.extend(["-c:a", "aac"])
                for i, (_channels, rate) in enumerate(aac_rates(opts)):
                    cmd.extend([f"-b:a:{i}", f"{rate}k"])

            kept = kept_subtitles(opts)
            if kept:
                for i in kept:
                    cmd.extend(["-map", f"0:s:{i}"])
                subtitle_codec = "mov_text" if opts["format"].get() == "MP4 (Compatibility)" else "copy"
                cmd.extend(["-c:s", subtitle_codec])
            else:
                cmd.append("-sn")
            if mkv:
                cmd.extend(cover_args(inp, opts))
            cmd.extend([out, "-y"])
            return cmd

        def output_namer(inp, opts):
            if opts["mode"].get() == "Loudness Compression":
                label = opts["loudness"].get().split()[0] + " LUFS"
            else:
                label = "Dynamic Normalised"
            ext = CONTAINER_FORMATS[opts["format"].get()]
            return self._suffixed_output(inp, f" ({label})", ext=ext)

        def unsupported_subtitles(opts):
            """(index, stream) of the ticked subtitle tracks the chosen Output
            Format can't take (see the Important Subtitle Info popup): MOV only
            copies mov_text, MP4 can't convert image subtitles to text. MKV
            accepts everything."""
            fmt = opts["format"].get()
            streams = opts.get("_subtitle_streams", [])
            ticked = [(i, streams[i]) for i in ticked_subtitles(opts)]
            if fmt == "MOV (QuickTime)":
                return [(i, s) for i, s in ticked if s.get("codec_name") != "mov_text"]
            if fmt == "MP4 (Compatibility)":
                return [(i, s) for i, s in ticked if s.get("codec_name") in IMAGE_SUBTITLE_CODECS]
            return []

        def confirm(input_path, opts):
            opts["_drop_subtitles"] = []
            bad_subs = unsupported_subtitles(opts)
            if bad_subs:
                fmt_short = opts["format"].get().split()[0]
                codecs = ", ".join(sorted({s.get("codec_name", "?") for _i, s in bad_subs}))
                title = "Subtitles Not Supported"
                self._center_next_messagebox(title)
                answer = messagebox.askyesnocancel(
                    title,
                    f"{len(bad_subs)} subtitle track{'s' if len(bad_subs) != 1 else ''} "
                    f"in this file ({codecs}) can't be carried into {fmt_short}, "
                    "so FFmpeg would stop with an error.\n\n"
                    "Yes  -  switch Output Format to MKV and keep all the ticked subtitles\n"
                    f"No  -  stay with {fmt_short} and leave out just those tracks\n"
                    "Cancel  -  don't run",
                    parent=self,
                )
                if answer is None:
                    return False
                if answer:
                    opts["format"].set("MKV (Matroska)")
                    # Keeps a typed name (just changing its extension to .mkv).
                    opts["_update_output"]()
                else:
                    opts["_drop_subtitles"] = [i for i, _s in bad_subs]

            if opts["format"].get() == "MP4 (Compatibility)" and opts["codec"].get() == "PCM (Resolve/Editing)":
                return messagebox.askyesno(
                    "PCM in MP4",
                    "MP4 does not reliably support PCM audio - most players won't recognise it.\n\n"
                    "Use MKV or MOV for PCM output, or switch the codec to AAC.\n\n"
                    "Continue anyway?",
                )
            return True

        def subtitles_report(opts):
            """The report's Subtitles line: which tracks went into the new file."""
            streams = opts.get("_subtitle_streams", [])
            if not streams:
                return "none in this video"
            ticked = ticked_subtitles(opts)
            kept = kept_subtitles(opts)
            dropped = [i for i in ticked if i not in kept]
            if not kept:
                return "left out (not supported by this format)" if ticked else "left out"
            text = "all carried over" if len(kept) == len(streams) else "kept " + "; ".join(
                subtitle_label(i, streams[i]) for i in kept)
            if dropped:
                text += (f" (track{'s' if len(dropped) != 1 else ''} {', '.join(map(str, dropped))} "
                         "left out: not supported by this format)")
            return text

        def cover_lines(opts):
            """The report's line about cover art and attachments, if the video has any."""
            covers = sum(1 for s in opts.get("_video_streams", []) if is_cover(s))
            attachments = opts.get("_attachments", 0)
            if not covers and not attachments:
                return []
            what = ", ".join(bit for bit in (
                f"{covers} cover picture{'s' if covers != 1 else ''}" if covers else "",
                f"{attachments} attachment{'s' if attachments != 1 else ''} (e.g. fonts)" if attachments else "") if bit)
            if CONTAINER_FORMATS[opts["format"].get()] == ".mkv":
                return [f"  Cover art and attachments: {what}, kept (covers as MKV attachments)"]
            kept = "the cover kept as the file's cover picture" if covers else ""
            dropped = "attachments left out (only MKV can hold them)" if attachments else ""
            return [f"  Cover art and attachments: {what}; " + "; ".join(b for b in (kept, dropped) if b)]

        def on_success(input_path, output_path, opts):
            log_box = opts.get("_log_box")
            try:
                selection = opts.get("track", ALL_TRACKS_LABEL)
                selection = selection.get() if hasattr(selection, "get") else selection

                if opts["mode"].get() == "Loudness Compression":
                    mode_desc = f"Loudness Compression, target {opts['loudness'].get()}"
                else:
                    mode_desc = "Dynamic Normaliser"

                tracks = opts.get("_audio_tracks", [])
                if not tracks:
                    sound = ["  Sound: none in this video"]
                else:
                    if selection == ALL_TRACKS_LABEL:
                        which = (f"all {len(tracks)} tracks" if len(tracks) != 1 else "the only track")
                    else:
                        which = f"only {selection} (the other tracks left out)"
                    codec = opts["codec"].get()
                    if codec.startswith("AAC"):
                        rates = [str(rate) for _channels, rate in aac_rates(opts)]
                        codec += f" (AAC {' / '.join(rates)} kb/s)"
                    sound = [
                        f"  Sound: adjusted ({which})",
                        f"    Loudness Mode: {mode_desc}",
                        f"    Channels: {opts['channels'].get()}",
                        f"    Output Codec: {codec}",
                    ]

                report_lines = [
                    "FF-Toolkit Conversion Report",
                    f"Generated: {time.strftime('%Y-%m-%d %H:%M:%S')}",
                    "Tool: Audio Accessibility",
                    "",
                    "=== Input File ===",
                    self._describe_media(input_path),
                    "",
                    "=== Changes Applied ===",
                    "  Picture: copied as it is (no re-encoding)",
                    *cover_lines(opts),
                    *sound,
                    f"  Output Format: {opts['format'].get()}",
                    "  Subtitles: " + subtitles_report(opts),
                    "",
                    "=== Output File ===",
                    self._describe_media(output_path),
                    "",
                ]

                report_dir = os.path.dirname(output_path) or "."
                report_path = os.path.join(report_dir, "FF-Toolkit Conversion Report.txt")
                with open(report_path, "w", encoding="utf-8") as f:
                    f.write("\n".join(report_lines))

                if log_box is not None:
                    self._log(log_box, f"Report saved: {report_path}\n")
            except Exception as exc:
                if log_box is not None:
                    self._log(log_box, f"Warning: could not write conversion report ({exc}).\n")

        self._build_tool_panel(
            parent,
            help_text="ℹ️  Audio Accessibility Tool\nNormalise loudness ranges safely before editing.\n"
                "Normalise loudness ranges safely before importing your MKV assets into DaVinci Resolve.\n"
                "Optimised explicitly for users who are hard of hearing.\n\n"
                "Profiles:\n"
                "  - A range of LUF settings to suit different listening environments including...\n"
                "    -20 LUFS: Custom mid-ground balance. Excellent for older film dialogue preservation.\n"
                "  - PCM Codec: Massive uncompressed files. Fixes missing audio timelines in Resolve instantly.\n"
                "  - AAC Codec: Compact compressed streams. Highly recommended for Plex / Jellyfin servers. "
                "Each track gets a bitrate to suit its channels: mono 128k, stereo 256k, 5.1 448k, 7.1 512k.\n\n"
                "Channels:\n"
                "  - Stereo Downmix: Flattens multi-channel sound to a clean 2.0 space, pinning dialogue heavily to the front speakers.\n\n"
                "Audio Track:\n"
                "  - For multi-language files (e.g. dual Turkish/English), pick the exact track to process, "
                "or leave on \"All Tracks\" to keep and process every language track instead of losing the others.\n\n"
                "Subtitles:\n"
                "  - Each subtitle track has a tick box (all ticked to start with). Untick any you don't want "
                "in the new file; All / None tick or untick them all.\n\n"
                "Conversion Report:\n"
                "  - Every run writes FF-Toolkit Conversion Report.txt next to the new file, listing each change "
                "on its own line: the sound settings, the format and which subtitle tracks were kept.\n\n"
                "Output Format:\n"
                "  - MKV: recommended default. Accepts any video/subtitle codec plus PCM or AAC audio.\n"
                "  - MOV: pairs well with PCM audio for editing/delivery workflows.\n"
                "  - MP4: widest player compatibility, best paired with AAC. PCM audio isn't reliably "
                "supported in MP4, and non-text subtitles (e.g. PGS/VobSub) can't be carried over.\n",


            cmd_builder=cmd_builder,
            output_namer=output_namer,
            options_builder=options_builder,
            button_container=lambda: button_holder["frame"],
            confirm=confirm,
            on_success=on_success,
            output_filetypes=[
                ("MKV files", "*.mkv"), ("MOV files", "*.mov"), ("MP4 files", "*.mp4"),
                ("All files", "*.*"),
            ],
            label_width=LABEL_WIDTH - 5,
        )

    def _build_subtitles_extractor_tab(self, parent):
        ORIGINAL_LABEL = "Keep original format"
        # Format menu label -> (extension, ffmpeg args); None = each track's own format.
        FORMATS = {
            ORIGINAL_LABEL: None,
            "SRT (SubRip)": (".srt", ["-c:s", "srt"]),
            "WebVTT": (".vtt", ["-c:s", "webvtt"]),
            "ASS (Advanced SubStation)": (".ass", ["-c:s", "ass"]),
        }
        # Subtitle codec -> (extension, ffmpeg args) for "Keep original format".
        # Picture subtitles can't be turned into text (that needs OCR), so PGS
        # is copied to a .sup file and any other format into a subtitle-only
        # Matroska file (.mks), which can hold every subtitle type.
        MKS = (".mks", ["-c:s", "copy", "-f", "matroska"])
        ORIGINAL_FORMATS = {
            "subrip": (".srt", ["-c:s", "copy"]),
            "ass": (".ass", ["-c:s", "copy"]),
            "ssa": (".ass", ["-c:s", "ass"]),
            "webvtt": (".vtt", ["-c:s", "copy"]),
            # MP4's mov_text has no file of its own; SRT is its plain-text twin.
            "mov_text": (".srt", ["-c:s", "srt"]),
            "hdmv_pgs_subtitle": (".sup", ["-c:s", "copy"]),
        }

        ALL_TRACKS_LABEL = "All tracks (one file each)"
        NO_TRACKS_LABEL = "No subtitle tracks found"
        # Shared by every label in the left column (Input/Output File too).
        LABEL_WIDTH = 120

        def is_picture(track):
            return track["codec"] in PICTURE_SUBTITLE_CODECS

        def format_for(track, opts):
            """(extension, ffmpeg args) for one track under the chosen Format.
            Picture tracks always keep their own format."""
            chosen = FORMATS[opts["format"].get()]
            if chosen is None or is_picture(track):
                return ORIGINAL_FORMATS.get(track["codec"], MKS)
            return chosen

        def track_tag(track):
            # Language plus forced / SDH flags, so e.g. a full English track and
            # its forced-only twin don't overwrite each other.
            tag = track["language"]
            if track["forced"]:
                tag += "_forced"
            if track["hearing_impaired"]:
                tag += "_sdh"
            return tag

        def probe_tracks(input_path):
            """Subtitle streams in `0:s:N` order."""
            data = self._probe_full(input_path) or {}
            tracks = []
            for stream in data.get("streams", []):
                if stream.get("codec_type") != "subtitle":
                    continue
                tags = stream.get("tags", {}) or {}
                disposition = stream.get("disposition") or {}
                tracks.append({
                    "language": tags.get("language", "und"),
                    "title": tags.get("title", ""),
                    "codec": stream.get("codec_name", "?"),
                    "forced": bool(disposition.get("forced")),
                    "hearing_impaired": bool(disposition.get("hearing_impaired")),
                })
            return tracks

        def track_label(i, track):
            language = track["language"]
            name = LANGUAGE_NAMES.get(language.lower())
            label_bits = [f"Track {i}: {name} ({language})" if name else f"Track {i}: {language}"]
            if track["title"]:
                label_bits.append(f"\"{track['title']}\"")
            details = [SUBTITLE_CODEC_NAMES.get(track["codec"], track["codec"])]
            if is_picture(track):
                details.append("picture")
            if track["forced"]:
                details.append("forced")
            if track["hearing_impaired"]:
                details.append("SDH")
            label_bits.append(f"({', '.join(details)})")
            return " ".join(label_bits)

        def options_builder(frame, opts, on_change):
            track_row = ctk.CTkFrame(frame, fg_color="transparent")
            track_row.pack(fill="x")
            ctk.CTkLabel(track_row, text="Subtitle Track:", width=LABEL_WIDTH, anchor="w").pack(
                side="left", padx=(0, 5)
            )
            opts["track"] = ctk.StringVar(value=NO_TRACKS_LABEL)
            opts["_sub_tracks"] = []
            # Menu label -> track index, or "all".
            opts["_track_choices"] = {}
            track_menu = ctk.CTkOptionMenu(
                track_row, variable=opts["track"], values=[NO_TRACKS_LABEL], width=420,
                command=lambda _v: track_changed(),
            )
            track_menu.pack(side="left")

            format_row = ctk.CTkFrame(frame, fg_color="transparent")
            format_row.pack(fill="x", pady=(8, 0))
            ctk.CTkLabel(format_row, text="Format:", width=LABEL_WIDTH, anchor="w").pack(
                side="left", padx=(0, 5)
            )
            opts["format"] = ctk.StringVar(value=ORIGINAL_LABEL)
            format_menu = ctk.CTkOptionMenu(
                format_row, variable=opts["format"], values=list(FORMATS), width=240,
                command=lambda _v: on_change(), state="disabled",
            )
            format_menu.pack(side="left")
            CTkToolTip(
                format_menu,
                "Keep original format - saves each track as it is (SRT stays .srt,\n"
                "ASS stays .ass, PGS becomes .sup, other picture subtitles .mks).\n"
                "SRT / WebVTT / ASS - converts text subtitles to that format.\n"
                "Picture subtitles (PGS, VobSub, DVB) can't be converted to text,\n"
                "so they are always saved in their original format.",
            )

            def track_changed():
                # Converting is only offered when the chosen track(s) include text subtitles.
                choice = selected_track(opts)
                tracks = opts["_sub_tracks"]
                if choice == "all":
                    chosen = tracks
                elif isinstance(choice, int):
                    chosen = [tracks[choice]]
                else:
                    chosen = []
                can_convert = any(not is_picture(t) for t in chosen)
                values = list(FORMATS) if can_convert else [ORIGINAL_LABEL]
                format_menu.configure(values=values, state="normal" if can_convert else "disabled")
                if opts["format"].get() not in values:
                    opts["format"].set(ORIGINAL_LABEL)
                on_change()

            probed = {"path": None}

            def refresh_tracks(input_path):
                # on_change (Format/Track) also fires this callback; only
                # re-probe and reset the track selection when the input changes.
                if input_path == probed["path"]:
                    return
                probed["path"] = input_path
                tracks = probe_tracks(input_path)
                opts["_sub_tracks"] = tracks
                choices = {track_label(i, track): i for i, track in enumerate(tracks)}
                if len(tracks) > 1:
                    choices[ALL_TRACKS_LABEL] = "all"
                if not choices:
                    choices[NO_TRACKS_LABEL] = None
                opts["_track_choices"] = choices
                values = list(choices)
                track_menu.configure(values=values)
                opts["track"].set(values[0])
                # Also regenerates the output name, which was generated
                # before the tracks were known.
                track_changed()

            opts["_input_change_callbacks"].append(refresh_tracks)

        def selected_track(opts):
            return opts["_track_choices"].get(opts["track"].get())

        def per_track_path(out, index, track, opts):
            stem, _ext = os.path.splitext(out)
            tag = f"{index}_{track_tag(track)}"
            return f"{self._add_name_tag(stem, tag)}{format_for(track, opts)[0]}"

        def output_namer(inp, opts):
            tracks = opts["_sub_tracks"]
            choice = selected_track(opts)
            if isinstance(choice, int):
                track = tracks[choice]
                return self._suffixed_output(
                    inp, f"_subs_{track_tag(track)}", ext=format_for(track, opts)[0]
                )
            # "All tracks" (each file gets its own number, language and
            # extension added) or nothing probed yet.
            chosen = FORMATS[opts["format"].get()]
            if chosen is not None:
                ext = chosen[0]
            elif tracks:
                ext = format_for(tracks[0], opts)[0]
            else:
                ext = ".srt"
            return self._suffixed_output(inp, "_subs", ext=ext)

        def validate(input_path, opts):
            if opts["_sub_tracks"]:
                return None
            if not self._ffprobe_path or not os.path.isfile(self._ffprobe_path):
                return "ffprobe is needed to list the subtitle tracks. Set its location in Settings."
            return "This file has no subtitle tracks to extract."

        def cmd_builder(ffmpeg, inp, out, opts):
            cmd = [ffmpeg, "-hide_banner", "-i", inp]
            tracks = opts["_sub_tracks"]
            choice = selected_track(opts)
            if choice == "all":
                # One ffmpeg run, one output file per track.
                for i, track in enumerate(tracks):
                    cmd.extend([
                        "-map", f"0:s:{i}", *format_for(track, opts)[1],
                        per_track_path(out, i, track, opts),
                    ])
            else:
                cmd.extend(["-map", f"0:s:{choice}", *format_for(tracks[choice], opts)[1], out])
            cmd.append("-y")
            return cmd

        self._build_tool_panel(
            parent,
            help_text="ℹ️  Subtitles Extractor\nSaves the subtitle tracks inside a video file as standalone subtitle files.\n"
                "Handy for editing or correcting subtitles, loading them into DaVinci Resolve, "
                "or keeping a separate .srt next to the video for your media player or Plex/Jellyfin server.\n\n"
                "Subtitle Track:\n"
                "  - Lists every subtitle track in the file with its language, format and flags "
                "(\"forced\" = only translates foreign dialogue or signs; \"SDH\" = for the deaf and hard of hearing). "
                "Pick one to save just that track; its language is added to the output name (e.g. [subs_eng].srt).\n"
                "  - \"All tracks (one file each)\" saves every track as its own file, named after the Output File "
                "with the track number and language added (e.g. [subs_0_eng].srt, [subs_1_fre_forced].srt).\n\n"
                "Format:\n"
                "  - Keep original format: saves each track exactly as it is stored - SRT stays .srt, ASS stays .ass "
                "(keeping its fonts, colours and positioning), WebVTT stays .vtt. MP4 (mov_text) subtitles are saved as .srt.\n"
                "  - SRT (SubRip): the most widely supported format - works in almost every player, TV and editor. "
                "Converting from ASS drops the styling and keeps just the text and timing.\n"
                "  - WebVTT: for web / HTML5 video players.\n"
                "  - ASS (Advanced SubStation): for styled subtitles, e.g. to restyle them in Aegisub.\n\n"
                "Picture subtitles (PGS from Blu-ray, VobSub from DVD, DVB from TV):\n"
                "  - These are stored as images, not text, so they can't be converted to SRT / WebVTT / ASS "
                "(that needs OCR software such as Subtitle Edit). They are always saved in their original form: "
                "PGS as a .sup file, VobSub and DVB as a subtitle-only Matroska file (.mks).\n"
                "  - With \"All tracks\", text tracks are converted to the chosen Format and picture tracks are kept as they are.\n\n"
                "ℹ️  FFmpeg commands (example extracting subtitle track 1):\n"
                "Original: ffmpeg.exe -hide_banner -i <input> -map 0:s:1 -c:s copy <output>.srt -y\n"
                "SRT:      ffmpeg.exe -hide_banner -i <input> -map 0:s:1 -c:s srt <output>.srt -y\n"
                "WebVTT:   ffmpeg.exe -hide_banner -i <input> -map 0:s:1 -c:s webvtt <output>.vtt -y\n"
                "ASS:      ffmpeg.exe -hide_banner -i <input> -map 0:s:1 -c:s ass <output>.ass -y\n\n"
                "Select a file above and click Run to begin.\n",

            cmd_builder=cmd_builder,
            output_namer=output_namer,
            options_builder=options_builder,
            file_filters=[
                ("Video files", "*.mp4 *.mov *.mkv *.avi *.mxf *.m4v *.wmv *.webm *.ts *.m2ts"),
                ("All files", "*.*"),
            ],
            output_filetypes=[
                ("Subtitle files", "*.srt *.vtt *.ass *.sup *.mks"), ("All files", "*.*"),
            ],
            validate=validate,
            label_width=LABEL_WIDTH,
        )

    def _build_inspect_tab(self, parent):
        # 11.6: the file comes from the global Files bar (Input File only).
        input_entry = self._global_input
        self._register_files_tool("input", file_filters=VIDEO_FILTERS)

        inspect_actions = ctk.CTkFrame(parent, fg_color="transparent")
        inspect_actions.pack(anchor="center", pady=(0, 5))

        inspect_btn = AccentButton(inspect_actions, text="Inspect", width=150)
        inspect_btn.pack(side="left", padx=(0, 6))

        abort_btn = AccentButton(
            inspect_actions, text="Abort", width=110, kind="danger", state="disabled",
            command=self._abort_current_operation
        )
        abort_btn.pack(side="left")

        progress = ActivityBar(parent, mode="indeterminate", height=6)
        progress.pack(fill="x", padx=4, pady=(2, 8))
        progress.set(0)

        log_box = ctk.CTkTextbox(parent, font=ctk.CTkFont(family=MONO_FONT, size=12))
        log_box.pack(fill="both", expand=True)
        log_box.configure(state="disabled")
        self._add_log_context_menu(log_box)
        self._log_with_info_icon(log_box, (
            "ℹ️  Inspect File\n"
            "Reads and displays all stream information from the file. \n"
            "codec, resolution, bitrate, audio format, aspect ratio without modifying it.\n"
            "Also lists every audio (language) track and subtitle track, with its language, "
            "format and flags (default, forced, SDH, commentary).\n\n"
            "Select a file above and click Inspect to begin.\n"
        ))


        def run_inspect():
            input_path = input_entry.get().strip()
            if not input_path:
                self._log(log_box, "Error: No input file selected.\n")
                return

            ffprobe_path = self._ffprobe_path
            if not ffprobe_path or not os.path.isfile(ffprobe_path):
                self._log(log_box, "Error: ffprobe.exe not found alongside ffmpeg.\n")
                return

            cmd = [
                ffprobe_path,
                "-hide_banner",
                "-v", "error",
                "-show_entries", "stream=index,codec_name,codec_type,channels,channel_layout",
                "-of", "default=noprint_wrappers=1",
                input_path
            ]

            def _log_aspect_ratio():
                probe_cmd = [
                    ffprobe_path,
                    "-hide_banner",
                    "-v", "error",
                    "-select_streams", "v:0",
                    "-show_entries", "stream=width,height",
                    "-of", "default=noprint_wrappers=1",
                    input_path
                ]
                try:
                    result = subprocess.run(
                        probe_cmd,
                        capture_output=True,
                        text=True,
                        timeout=15,
                        **SUBPROCESS_WINDOW_KWARGS
                    )
                except Exception:
                    return

                width = height = None
                for line in result.stdout.splitlines():
                    width_match = re.match(r"\s*width=(\d+)", line)
                    if width_match:
                        width = int(width_match.group(1))
                        continue
                    height_match = re.match(r"\s*height=(\d+)", line)
                    if height_match:
                        height = int(height_match.group(1))

                if width is None or height is None:
                    return
                try:
                    ratio = calculate_aspect_ratio(width, height)
                except (ValueError, ZeroDivisionError):
                    return
                self._log(log_box, (
                    f"Aspect Ratio: {ratio['raw_mathematical_ratio']} "
                    f"({ratio['industry_standard_match']}) \u2014 {ratio['dimensions']}\n"
                ))

            def _log_tracks():
                data = self._probe_full(input_path)
                if not data:
                    return
                streams = data.get("streams", [])
                audio = [s for s in streams if s.get("codec_type") == "audio"]
                subtitles = [s for s in streams if s.get("codec_type") == "subtitle"]

                def language_of(stream):
                    code = ((stream.get("tags") or {}).get("language") or "und").lower()
                    name = LANGUAGE_NAMES.get(code)
                    return f"{name} ({code})" if name else code

                def flags_of(stream):
                    disposition = stream.get("disposition") or {}
                    flags = [f for f in ("default", "forced") if disposition.get(f)]
                    if disposition.get("hearing_impaired"):
                        flags.append("SDH")
                    if disposition.get("comment"):
                        flags.append("commentary")
                    return f" [{', '.join(flags)}]" if flags else ""

                def title_of(stream):
                    title = (stream.get("tags") or {}).get("title")
                    return f" \"{title}\"" if title else ""

                lines = [f"\nAudio Tracks: {len(audio) or 'none'}"]
                for i, s in enumerate(audio):
                    layout = s.get("channel_layout") or f"{s.get('channels', '?')}ch"
                    lines.append(
                        f"  {i}: {language_of(s)} \u2014 {s.get('codec_name', '?')}, "
                        f"{layout}, {s.get('sample_rate', '?')} Hz"
                        f"{flags_of(s)}{title_of(s)}"
                    )

                lines.append(f"\nSubtitle Tracks: {len(subtitles) or 'none'}")
                for i, s in enumerate(subtitles):
                    codec = s.get("codec_name", "?")
                    kind = "picture" if codec in PICTURE_SUBTITLE_CODECS else "text"
                    lines.append(
                        f"  {i}: {language_of(s)} \u2014 "
                        f"{SUBTITLE_CODEC_NAMES.get(codec, codec)} ({kind})"
                        f"{flags_of(s)}{title_of(s)}"
                    )
                self._log(log_box, "\n".join(lines) + "\n\n")

            def _pre_process():
                _log_aspect_ratio()
                _log_tracks()

            self._run_ffmpeg(
                cmd, log_box, inspect_btn, progress,
                expect_error=True, abort_btn=abort_btn,
                pre_process=_pre_process,
            )

        inspect_btn.configure(command=run_inspect)

    def _build_custom_tab(self, parent):
        file_filters = [
            ("Video files", "*.mp4 *.mov *.mkv *.avi *.mxf *.m4v *.wmv"),
            ("Audio files", "*.wav *.mp3 *.aac *.flac *.ogg *.m4a"),
            ("All files", "*.*"),
        ]

        # 11.6: the files come from the global Files bar; the output is
        # suggested as "<name> [custom].<ext>" and can be changed there.
        input_entry = self._global_input
        output_entry = self._global_output
        self._register_files_tool(
            "file",
            namer=lambda inp: self._suffixed_output(inp, "_custom"),
            file_filters=file_filters,
            output_filetypes=file_filters,
        )

        _cmd_card, cmd_body = dashboard_card(parent, "Command")
        cmd_box = ctk.CTkTextbox(cmd_body, height=80, font=ctk.CTkFont(family=MONO_FONT, size=12))
        cmd_box.pack(fill="x")
        cmd_box.insert("1.0", "ffmpeg.exe -i <input> -c copy -y <output>")

        custom_actions = ctk.CTkFrame(cmd_body, fg_color="transparent")
        custom_actions.pack(anchor="e", pady=(10, 0))

        run_btn = AccentButton(custom_actions, text="Run Custom Command", width=190)
        run_btn.pack(side="left", padx=(0, 6))

        abort_btn = AccentButton(
            custom_actions, text="Abort", width=110, kind="danger", state="disabled",
            command=self._abort_current_operation
        )
        abort_btn.pack(side="left")

        progress = ActivityBar(parent, mode="indeterminate", height=6)
        progress.pack(fill="x", padx=4, pady=(2, 8))
        progress.set(0)

        log_box = ctk.CTkTextbox(parent, font=ctk.CTkFont(family=MONO_FONT, size=12))
        log_box.pack(fill="both", expand=True)
        log_box.configure(state="disabled")
        self._add_log_context_menu(log_box)
        self._log_with_info_icon(log_box, (
            "\U0001F6E0\ufe0f  Custom Command\n"
            "Build and run any FFmpeg command you like.\n\n"
            "\u2022 Use <input> and <output> as placeholders -- they will be replaced with your selected files.\n"
            "\u2022 Tick the Quick Build checkboxes and click 'Build from Checkboxes' for a head start.\n"
            "\u2022 Or type/paste your own full command string directly.\n\n"
            "\u26A0\ufe0f  The command runs via shell -- double-check before executing!\n\n"
            "Select your files, write your command, and click Run.\n"
        ))

        def run_command():
            input_path = input_entry.get().strip()
            output_path = output_entry.get().strip()
            raw_cmd = cmd_box.get("1.0", "end").strip()

            if not raw_cmd:
                self._log(log_box, "Error: No command entered.\n")
                return

            final_cmd = raw_cmd.replace("<input>", f'"{input_path}"').replace("<output>", f'"{output_path}"')

            self._clear_log(log_box)
            self._abort_event.clear()
            self._set_operation_running(True)
            run_btn.configure(state="disabled")
            abort_btn.configure(state="normal")
            progress.start()

            def worker():
                try:
                    self._log_running_cmd(log_box, final_cmd)

                    process = subprocess.Popen(
                        final_cmd,
                        shell=True,
                        stdout=subprocess.PIPE,
                        stderr=subprocess.STDOUT,
                        universal_newlines=True,
                        errors="replace",
                        **SUBPROCESS_WINDOW_KWARGS
                    )
                    self._active_process = process

                    for line in process.stdout:
                        self._log(log_box, line)

                    process.wait()
                    returncode = process.returncode

                    self._log(log_box, f"\n{'=' * 60}\n")
                    if self._abort_event.is_set():
                        self._log(log_box, "Aborted.\n")
                    elif returncode == 0:
                        self._log(log_box, "Done!\n")
                    else:
                        self._log(log_box, f"Error \u2014 check log (exit code: {returncode})\n")

                except Exception as e:
                    self._log(log_box, f"Error: {e}\n")
                finally:
                    self._run_on_main(lambda: run_btn.configure(state="normal"))
                    self._run_on_main(lambda: abort_btn.configure(state="disabled"))
                    self._run_on_main(lambda: progress.stop())
                    self._run_on_main(lambda: progress.set(0))
                    self._run_on_main(lambda: self._set_operation_running(False))
                    self._active_process = None

            threading.Thread(target=worker, daemon=True).start()

        run_btn.configure(command=run_command)

    def _build_batch_audio_tab(self, parent):
        import glob
        FORMATS = ["WAV", "MP3", "FLAC", "M4A", "OGG", "AC3"]
        EXT = {"WAV": "wav", "MP3": "mp3", "FLAC": "flac", "M4A": "m4a", "OGG": "ogg", "AC3": "ac3"}
        CODEC = {
            "WAV": ["-c:a", "pcm_s16le"], "MP3": ["-c:a", "libmp3lame"],
            "FLAC": ["-c:a", "flac"], "M4A": ["-c:a", "aac"],
            "OGG": ["-c:a", "libvorbis"], "AC3": ["-c:a", "ac3"],
        }
        SEP = "=" * 52

        log_box = ctk.CTkTextbox(parent, font=ctk.CTkFont(family=MONO_FONT, size=12))
        self._add_log_context_menu(log_box)

        # 11.6: the Source / Output Folder are the global Files bar's (folder mode).
        folder_ent = self._global_folder
        self._register_files_tool("folder", subfolder="CONVERTED", on_folder=lambda: scan())

        _source_card, source_body = dashboard_card(parent, "Options")
        r1 = ctk.CTkFrame(source_body, fg_color="transparent")
        r1.pack(fill="x", pady=(0, 4))
        ctk.CTkLabel(r1, text="Input Format:", width=110, anchor="w").pack(side="left")
        in_fmt = ctk.StringVar(value="WAV")
        ctk.CTkOptionMenu(r1, values=FORMATS, variable=in_fmt, width=120,
                          command=lambda v: parent.after(150, scan)).pack(side="left")

        r3 = ctk.CTkFrame(source_body, fg_color="transparent")
        r3.pack(fill="x")
        ctk.CTkLabel(r3, text="Output Format:", width=110, anchor="w").pack(side="left")
        out_fmt = ctk.StringVar(value="MP3")
        ctk.CTkOptionMenu(r3, values=FORMATS, variable=out_fmt, width=120).pack(side="left")

        _files_card, files_body = dashboard_card(parent)
        list_header = ctk.CTkFrame(files_body, fg_color="transparent")
        list_header.pack(fill="x", pady=(0, 6))
        ctk.CTkLabel(list_header, text="Files", font=ctk.CTkFont(size=14, weight="bold")).pack(
            side="left", padx=(0, 12))
        selection_label = ctk.CTkLabel(list_header, text="No folder scanned yet.", anchor="w",
                                       text_color=MUTED)
        selection_label.pack(side="left")
        select_none_btn = ctk.CTkButton(list_header, text="Select None", width=90, state="disabled")
        select_none_btn.pack(side="right", padx=(6, 0))
        select_all_btn = ctk.CTkButton(list_header, text="Select All", width=90, state="disabled")
        select_all_btn.pack(side="right")

        file_list = ctk.CTkScrollableFrame(files_body, height=150, fg_color=INSET,
                                           border_width=1, border_color=BORDER, corner_radius=10)
        file_list.pack(fill="x", pady=(0, 4))

        batch_actions = ctk.CTkFrame(files_body, fg_color="transparent")
        batch_actions.pack(anchor="e", pady=(4, 0))
        run_btn = AccentButton(batch_actions, text="Convert Selected", width=150, state="disabled")
        run_btn.pack(side="left", padx=(0, 6))
        abort_btn = AccentButton(
            batch_actions, text="Abort", width=110, kind="danger", state="disabled",
            command=self._abort_current_operation
        )
        abort_btn.pack(side="left")

        progress = ActivityBar(parent, mode="indeterminate", height=6)
        progress.pack(fill="x", padx=4, pady=(2, 8))
        progress.stop()

        log_box.pack(fill="both", expand=True)
        log_box.configure(state="disabled")
        self._log_with_info_icon(log_box, (
            "ℹ️  Batch Audio Convert\n"
            "Converts all audio files of a chosen format in a folder to a new format.\n"
            "Converted files are saved in the Output Folder above -- a CONVERTED subfolder of the\n"
            "source folder unless you choose another.\n\n"
            "Optimisations Applied:\n"
            "  - Case-Insensitive Path Scanning: Resolves duplicate asset detection bugs on Windows systems.\n"
            "  - Live Log Pipelines: Subprocess executions now output rendering frame progress markers interactively.\n\n"
            "1. Choose input audio format\n"
            "2. Click Browse beside Source Folder -- the folder picker lists both subfolders and files as you navigate, so you can "
            "see what's actually in each folder, then click \"Select This Folder\" at any point (no need to "
            "click a specific file) -- the folder is then scanned automatically and matching files are listed "
            "below with checkboxes\n"
            "3. Tick/untick individual files -- untick everything except one to convert just a single file\n"
            "4. Choose output format (and bitrate/quality if MP3)\n"
            "5. Click Convert Selected to begin\n"
        ))

        files = []
        file_vars = {}

        def update_selection_count():
            total = len(files)
            selected = sum(1 for v in file_vars.values() if v.get())
            if total == 0:
                selection_label.configure(text="No folder scanned yet.")
            else:
                selection_label.configure(text=f"{selected} of {total} file(s) selected")
            run_btn.configure(state="normal" if selected else "disabled")

        def select_all():
            for v in file_vars.values():
                v.set(True)
            update_selection_count()

        def select_none():
            for v in file_vars.values():
                v.set(False)
            update_selection_count()

        select_all_btn.configure(command=select_all)
        select_none_btn.configure(command=select_none)

        def scan():
            nonlocal files
            for child in file_list.winfo_children():
                child.destroy()
            file_vars.clear()

            folder = folder_ent.get().strip()
            if not folder or not os.path.isdir(folder):
                files = []
                select_all_btn.configure(state="disabled")
                select_none_btn.configure(state="disabled")
                update_selection_count()
                return
            ext = EXT[in_fmt.get()]
            seen, files = set(), []
            glob_pattern = os.path.join(folder, f"*.{ext}")
            for f in sorted(glob.glob(glob_pattern) + glob.glob(os.path.join(folder, f"*.{ext.upper()}"))):
                normalized_path = os.path.abspath(f)
                if normalized_path.lower() not in seen:
                    seen.add(normalized_path.lower())
                    files.append(normalized_path)

            self._clear_log(log_box)
            if not files:
                self._log(log_box, f"No .{ext.upper()} files found in:\n{folder}\n")
                select_all_btn.configure(state="disabled")
                select_none_btn.configure(state="disabled")
                update_selection_count()
                return

            for f in files:
                var = ctk.BooleanVar(value=True)
                file_vars[f] = var
                ctk.CTkCheckBox(
                    file_list, text=os.path.basename(f), variable=var,
                    command=update_selection_count,
                ).pack(anchor="w", padx=6, pady=2)

            select_all_btn.configure(state="normal")
            select_none_btn.configure(state="normal")
            update_selection_count()

        def convert_all():
            selected = [f for f in files if file_vars.get(f) and file_vars[f].get()]
            if not selected:
                return
            fmt = out_fmt.get()
            ext = EXT[fmt]
            out_dir = self._batch_output_dir()  # 11.6: the Files bar's Output Folder
            os.makedirs(out_dir, exist_ok=True)
            args = list(CODEC[fmt])
            self._abort_event.clear()
            self._set_operation_running(True)
            run_btn.configure(state="disabled")
            abort_btn.configure(state="normal")
            progress.stop()
            progress.configure(mode="determinate")
            progress.set(0)

            def set_progress(fraction):
                parent.after(0, lambda: progress.set(max(0.0, min(1.0, fraction))))

            def worker():
                count = len(selected)
                self._log(log_box, f"\n{SEP}\nConverting {count} file(s) -> {fmt}\n{SEP}\n\n")
                ok = fail = 0

                for i, inp in enumerate(selected, 1):
                    if self._abort_event.is_set():
                        break
                    base = os.path.splitext(os.path.basename(inp))[0]
                    outp = os.path.join(out_dir, f"{base}.{ext}")
                    self._log(log_box, f"[{i}/{count}] {os.path.basename(inp)} -> {base}.{ext}\n")
                    set_progress((i - 1) / count)

                    try:
                        duration = float(((self._probe_full(inp) or {}).get("format") or {}).get("duration") or 0)
                    except (TypeError, ValueError):
                        duration = 0

                    # Quiet ffmpeg; machine-readable progress on stdout, errors still come through.
                    # stdout must be drained continuously or ffmpeg blocks once the pipe buffer fills.
                    cmd = [self._ffmpeg_path, "-v", "error", "-nostats", "-progress", "pipe:1",
                           "-hide_banner", "-i", inp] + args + [outp, "-y"]
                    cmd, kwargs = quick_pc(cmd, SUBPROCESS_WINDOW_KWARGS, self._settings.get("keep_pc_quick", True))
                    try:
                        proc = subprocess.Popen(
                            cmd,
                            stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT,
                            universal_newlines=True,
                            errors="replace",
                            **kwargs
                        )
                        full_speed(proc)  # full speed even with the window behind another
                        self._active_process = proc
                        for line in proc.stdout:
                            line = line.strip()
                            key, sep, value = line.partition("=")
                            if sep and re.fullmatch(r"[a-z0-9_]+", key):
                                if key == "out_time_us" and duration:
                                    try:
                                        frac = max(0.0, int(value) / 1_000_000 / duration)
                                    except ValueError:
                                        continue
                                    set_progress((i - 1 + min(frac, 1.0)) / count)
                            elif line:
                                self._log(log_box, f"         {line}\n")
                        proc.wait()
                        self._active_process = None

                        if self._abort_event.is_set():
                            self._remove_partial(outp)
                            break
                        if proc.returncode == 0:
                            self._log(log_box, "         OK Done\n")
                            ok += 1
                        else:
                            self._log(log_box, f"         FAILED ({proc.returncode})\n")
                            self._remove_partial(outp)
                            fail += 1
                    except Exception as e:
                        self._active_process = None
                        self._log(log_box, f"         ERROR: {str(e)}\n")
                        self._remove_partial(outp)
                        fail += 1

                if self._abort_event.is_set():
                    self._log(log_box, "\nAborted -- the unfinished file was removed.\n")
                else:
                    set_progress(1.0)
                self._log(log_box, f"\n{SEP}\n{ok} converted, {fail} failed\nOutput folder: {out_dir}\n{SEP}\n")
                parent.after(0, update_selection_count)
                parent.after(0, lambda: abort_btn.configure(state="disabled"))
                parent.after(0, lambda: self._set_operation_running(False))

            threading.Thread(target=worker, daemon=True).start()

        run_btn.configure(command=convert_all)

    def _build_settings_tab(self, parent):
        _ffmpeg_card, ffmpeg_body = dashboard_card(parent, "FFmpeg")
        ffmpeg_frame = ctk.CTkFrame(ffmpeg_body, fg_color="transparent")
        ffmpeg_frame.pack(fill="x")

        ctk.CTkLabel(
            ffmpeg_frame, text="FFmpeg Location:", width=160, anchor="w"
        ).pack(side="left", padx=(0, 5))

        ffmpeg_entry = ctk.CTkEntry(
            ffmpeg_frame,
            placeholder_text="Auto-detected next to app or on PATH -- browse to override"
        )
        ffmpeg_entry.pack(side="left", fill="x", expand=True, padx=(0, 5))

        if self._settings.get("ffmpeg_path"):
            ffmpeg_entry.insert(0, self._settings["ffmpeg_path"])

        def browse_ffmpeg():
            filetypes = (
                [("ffmpeg.exe", "ffmpeg.exe"), ("All files", "*.*")]
                if sys.platform == "win32"
                else [("ffmpeg", "ffmpeg"), ("All files", "*.*")]
            )
            path = filedialog.askopenfilename(filetypes=filetypes)
            if path:
                ffmpeg_entry.delete(0, "end")
                ffmpeg_entry.insert(0, path)

        ctk.CTkButton(ffmpeg_frame, text="Browse", width=80, command=browse_ffmpeg).pack(
            side="left"
        )

        resolved = self._ffmpeg_path if (self._ffmpeg_path and os.path.isfile(self._ffmpeg_path)) else None
        ffmpeg_status_label = ctk.CTkLabel(
            ffmpeg_body,
            text=(f"Currently using: {resolved}" if resolved
                  else "Not found -- checked app folder, then system PATH, then this setting."),
            font=ctk.CTkFont(size=11),
            text_color=MUTED if resolved else AMBER,
            anchor="w",
        )
        ffmpeg_status_label.pack(fill="x", padx=(165, 0), pady=(4, 0))

        self._settings_ffmpeg_entry = ffmpeg_entry
        self._settings_ffmpeg_status_label = ffmpeg_status_label

        _output_card, output_body = dashboard_card(parent, "Output")
        folder_frame = ctk.CTkFrame(output_body, fg_color="transparent")
        folder_frame.pack(fill="x")

        ctk.CTkLabel(
            folder_frame, text="Default Output Folder:", width=160, anchor="w"
        ).pack(side="left", padx=(0, 5))

        folder_entry = ctk.CTkEntry(
            folder_frame, placeholder_text="Leave empty to use input file's folder"
        )
        folder_entry.pack(side="left", fill="x", expand=True, padx=(0, 5))

        if self._settings.get("default_output_folder"):
            folder_entry.insert(0, self._settings["default_output_folder"])

        def browse_folder():
            path = filedialog.askdirectory()
            if path:
                folder_entry.delete(0, "end")
                folder_entry.insert(0, path)

        ctk.CTkButton(folder_frame, text="Browse", width=80, command=browse_folder).pack(
            side="left"
        )

        _prefs_card, prefs_body = dashboard_card(parent, "Preferences")
        remember_var = ctk.BooleanVar(value=self._settings.get("remember_last_folder", True))
        ctk.CTkCheckBox(
            prefs_body, text="Remember last input folder", variable=remember_var
        ).pack(anchor="w", pady=(0, 8))

        ctk.CTkCheckBox(
            prefs_body, text="Show welcome screen at startup", variable=self._show_splash_var
        ).pack(anchor="w")

        # 11.5 (from Little Freddy 2.6): saved straight away, like Freddy's.
        quick_var = ctk.BooleanVar(value=bool(self._settings.get("keep_pc_quick", True)))

        def save_quick(*_args):
            self._settings["keep_pc_quick"] = quick_var.get()
            self._save_settings()

        quick_var.trace_add("write", save_quick)
        quick = ctk.CTkCheckBox(
            prefs_body, text="Keep the PC quick while converting (FFmpeg gives way and leaves some cores free)",
            variable=quick_var)
        quick.pack(anchor="w", pady=(8, 0))
        CTkToolTip(quick, "Conversions run at low priority, and FFmpeg uses "
                          f"{ffmpeg_threads()} of this PC's {os.cpu_count() or 2} threads, so other programs "
                          "stay quicker. Jobs with heavy filters are just as fast; plain ones take about a "
                          "fifth longer. Untick for full speed. Saved straight away.")

        def save_settings():
            self._settings["default_output_folder"] = folder_entry.get().strip()
            self._settings["remember_last_folder"] = remember_var.get()
            self._settings["ffmpeg_path"] = ffmpeg_entry.get().strip()
            self._save_settings()

            self._ffmpeg_path = self._resolve_ffmpeg_path()
            found = bool(self._ffmpeg_path) and os.path.isfile(self._ffmpeg_path)
            self._detect_gpu()  # another FFmpeg may or may not have GPU encoding

            ffmpeg_status_label.configure(
                text=(f"Currently using: {self._ffmpeg_path}" if found
                      else "Not found -- checked app folder, then system PATH, then this setting."),
                text_color=MUTED if found else AMBER,
            )
            self._set_ffmpeg_status(found)
            if found:
                self._check_ffmpeg_version_and_warn()

            status_label.configure(text="Settings saved!", text_color=GREEN)
            self.after(3000, lambda: status_label.configure(text=""))

        save_row = ctk.CTkFrame(parent, fg_color="transparent")
        save_row.pack(fill="x", pady=(4, 0))
        AccentButton(save_row, text="Save Settings", width=170, command=save_settings).pack(side="right")

        status_label = ctk.CTkLabel(save_row, text="", font=ctk.CTkFont(size=12))
        status_label.pack(side="right", padx=12)

    def _log(self, textbox, text):
        if threading.current_thread() is not threading.main_thread():
            self._run_on_main(lambda: self._log(textbox, text))
            return
        textbox.configure(state="normal")
        textbox.insert("end", text)
        textbox.see("end")
        textbox.configure(state="disabled")

    def _clear_log(self, textbox):
        if threading.current_thread() is not threading.main_thread():
            self._run_on_main(lambda: self._clear_log(textbox))
            return
        textbox.configure(state="normal")
        textbox.delete("1.0", "end")
        textbox.configure(state="disabled")

    def _add_log_context_menu(self, log_box):
        menu = self._dark_menu()
        menu.add_command(
            label=f"Launch Log Info with {TEXT_EDITOR_NAME.upper()}",
            command=lambda: self._open_log_in_notepad(log_box),
        )
        menu.add_separator()
        menu.add_command(
            label="Clear Logs",
            command=lambda: self._clear_log(log_box),
        )

        def show_menu(event):
            try:
                menu.tk_popup(event.x_root, event.y_root)
            finally:
                menu.grab_release()

        log_box.bind("<Button-3>", show_menu)
        log_box.bind("<Control-Button-1>", show_menu)
        return menu

    def _open_log_in_notepad(self, log_box):
        content = log_box.get("1.0", "end-1c")
        try:
            fd, temp_path = tempfile.mkstemp(prefix="ffmpeg_toolkit_log_", suffix=".txt")
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                f.write(content)
        except Exception as exc:
            messagebox.showerror("Couldn't open log", f"Failed to write log file:\n{exc}")
            return

        try:
            if sys.platform == "win32":
                subprocess.Popen(["notepad.exe", temp_path])
            elif sys.platform == "darwin":
                subprocess.Popen(["open", "-a", "TextEdit", temp_path])
            else:
                subprocess.Popen(["xdg-open", temp_path])
        except Exception as exc:
            messagebox.showerror("Couldn't open log", f"Failed to launch editor:\n{exc}")

    def _display_cmd(self, cmd):
        if isinstance(cmd, (list, tuple)):
            parts = [
                os.path.basename(tok) if isinstance(tok, str) and re.search(r"[\\/]", tok) else tok
                for tok in cmd
            ]
            return " ".join(parts)
        return cmd

    def _log_running_cmd(self, log_box, cmd):
        full_cmd = " ".join(cmd) if isinstance(cmd, (list, tuple)) else cmd
        self._log(log_box, f"SIMPLIFIED COMMAND STRING\nRunning: {self._display_cmd(cmd)}\n\n")
        self._log(log_box, f"COMPLETE COMMAND STRING\nRunning: {full_cmd}\n\n")

    def _exec_ffmpeg_command(self, cmd, log_box, expect_error=False):
        try:
            # Keep the PC quick (Settings, 11.5): capped before it's logged, so the
            # log shows what really ran.
            cmd, kwargs = quick_pc(cmd, SUBPROCESS_WINDOW_KWARGS, self._settings.get("keep_pc_quick", True))
            self._log_running_cmd(log_box, cmd)
            self._last_run_suspected_old_ffmpeg = False

            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                universal_newlines=True,
                errors="replace",
                **kwargs
            )
            full_speed(process)  # full speed even with the window behind another
            self._active_process = process

            for line in process.stdout:
                if expect_error and "At least one output file must be specified" in line:
                    continue
                if any(sig in line for sig in OLD_FFMPEG_ERROR_SIGNATURES):
                    self._last_run_suspected_old_ffmpeg = True
                self._log(log_box, line)

            process.wait()
            if self._abort_event.is_set():
                return "aborted"
            return process.returncode

        except FileNotFoundError:
            self._log(log_box, "Error: ffmpeg not found. Set its location in Settings.\n")
            return None
        except Exception as e:
            self._log(log_box, f"Error: {e}\n")
            return None
        finally:
            self._active_process = None

    def _run_ffmpeg(
        self, cmd, log_box, btn, progress, expect_error=False, abort_btn=None,
        pre_process=None, on_success=None,
    ):
        self._clear_log(log_box)
        self._abort_event.clear()
        self._set_operation_running(True)
        btn.configure(state="disabled")
        if abort_btn is not None:
            abort_btn.configure(state="normal")
        progress.start()

        def worker():
            if pre_process is not None:
                pre_process()

            returncode = self._exec_ffmpeg_command(cmd, log_box, expect_error=expect_error)

            if returncode is not None:
                self._log(log_box, f"\n{'=' * 60}\n")
                if returncode == "aborted":
                    self._log(log_box, "Aborted.\n")
                elif returncode == 0:
                    self._log(log_box, "Done!\n")
                    if on_success is not None:
                        self._run_on_main(on_success)
                elif expect_error and returncode == 1:
                    self._log(log_box, "Inspection complete.\n")
                else:
                    self._log(log_box, f"Error \u2014 check log (exit code: {returncode})\n")
                    if self._last_run_suspected_old_ffmpeg:
                        self._run_on_main(self._show_old_ffmpeg_warning)

            self._run_on_main(lambda: btn.configure(state="normal"))
            if abort_btn is not None:
                self._run_on_main(lambda: abort_btn.configure(state="disabled"))
            self._run_on_main(lambda: progress.stop())
            self._run_on_main(lambda: progress.set(0))
            self._run_on_main(lambda: self._set_operation_running(False))

        threading.Thread(target=worker, daemon=True).start()

    def _run_ffmpeg_with_fallback(
        self, primary_cmd, fallback_cmd, log_box, btn, progress, abort_btn=None
    ):
        self._clear_log(log_box)
        self._abort_event.clear()
        self._set_operation_running(True)
        btn.configure(state="disabled")
        if abort_btn is not None:
            abort_btn.configure(state="normal")
        progress.start()

        def worker():
            returncode = self._exec_ffmpeg_command(primary_cmd, log_box)

            if returncode == "aborted":
                self._log(log_box, "Aborted.\n")
            elif returncode == 0:
                self._log(log_box, f"\n{'=' * 60}\nDone!\n")
            elif returncode is not None:
                self._log(
                    log_box,
                    f"\n{'=' * 60}\nStream copy failed (exit code: {returncode}) \u2014 retrying with re-encode...\n{'=' * 60}\n",
                )
                if self._abort_event.is_set():
                    self._log(log_box, "Aborted.\n")
                else:
                    returncode2 = self._exec_ffmpeg_command(fallback_cmd, log_box)
                    self._log(log_box, f"\n{'=' * 60}\n")
                    if returncode2 == 0:
                        self._log(log_box, "Done (re-encoded)!\n")
                    elif returncode2 is not None:
                        self._log(log_box, f"Error (exit code: {returncode2})\n")

            self._run_on_main(lambda: btn.configure(state="normal"))
            if abort_btn is not None:
                self._run_on_main(lambda: abort_btn.configure(state="disabled"))
            self._run_on_main(lambda: progress.stop())
            self._run_on_main(lambda: progress.set(0))
            self._run_on_main(lambda: self._set_operation_running(False))

        threading.Thread(target=worker, daemon=True).start()


if __name__ == "__main__":
    apply_dashboard_theme()
    app = FFmpegToolkit()
    app.mainloop()
