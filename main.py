# -*- coding: utf-8 -*-
"""
Satellite - L'Orbite du Satellite (version Kivy)
Application du Professeur Abdoul Aziz Hassane
"""

import math
import re
import webbrowser
import os

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, Ellipse, Line, RoundedRectangle, Triangle
from kivy.metrics import dp, sp
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.checkbox import CheckBox
from kivy.uix.gridlayout import GridLayout
from kivy.uix.image import Image
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.spinner import Spinner, SpinnerOption
from kivy.uix.textinput import TextInput
from kivy.uix.widget import Widget
from kivy.utils import get_color_from_hex as hexc

# ───────────────────────── Constantes ─────────────────────────
G_CONST = 6.67e-11
R_TERRE = 6371000.0
M_TERRE = 5.972e24
G0_TERRE = 9.81

# ───────────────────────── Thème ──────────────────────────────
BG = hexc("#0f172a")
CARD = hexc("#1e293b")
CARD_HOVER = hexc("#334155")
ACCENT = hexc("#6366f1")
ACCENT_HOVER = hexc("#818cf8")
TEXT = hexc("#f1f5f9")
MUTED = hexc("#94a3b8")
OK = hexc("#22c55e")
ERR = hexc("#f87171")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOGO_PATH = os.path.join(BASE_DIR, "logo.png")

VAR_NAMES = {
    'M_T': "Masse de la Terre (M[sub]T[/sub])",
    'R_T': "Rayon de la Terre (R[sub]T[/sub])",
    'h': "Altitude du satellite (h)",
    'm': "Masse du satellite (m)",
    'r': "Rayon de l'orbite (r)",
    'g0': "Champ de gravitation au sol (g[sub]0[/sub])",
    'g': "Champ de gravitation à l'altitude h (g)",
    'F': "Force d'interaction gravitationnelle (F)",
    'v': "Vitesse orbitale (V)",
    'w': "Vitesse angulaire (W)",
    'T': "Période orbitale (T)",
    'K': "Constante de Kepler (T[sup]2[/sup]/r[sup]3[/sup])",
    'Ec': "Énergie cinétique (Ec)",
    'Ep': "Énergie potentielle (Ep)",
    'Em': "Énergie mécanique (Em)",
}

VAR_UNITS = {
    'M_T': "kg", 'R_T': "m", 'h': "m", 'm': "kg", 'r': "m",
    'g0': "N/kg", 'g': "N/kg",
    'F': "N",
    'v': "m.s[sup]-1[/sup]", 'w': "rad.s[sup]-1[/sup]", 'T': "s",
    'K': "s[sup]2[/sup].m[sup]-3[/sup]",
    'Ec': "J", 'Ep': "J", 'Em': "J",
    'r1': "m", 'r2': "m", 'T1': "s", 'T2': "s",
}

UNIT_OPTIONS = {
    'len': [("m", 1.0), ("km", 1000.0)],
    'mass': [("kg", 1.0), ("tonne", 1000.0)],
    'speed': [("m/s", 1.0), ("km/h", 1.0 / 3.6)],
}

KIND = {
    'M_T': 'mass', 'R_T': 'len', 'h': 'len', 'm': 'mass', 'r': 'len',
    'v': 'speed', 'T': 'time',
    'r1': 'len', 'r2': 'len', 'T1': 'time', 'T2': 'time',
}

POSITIVE = {'M_T', 'R_T', 'm', 'r', 'g0', 'g', 'F', 'v', 'w', 'T', 'K', 'Ec',
            'r1', 'r2', 'T1', 'T2'}
NEGATIVE = {'Ep', 'Em'}

TWO_PI = 2 * math.pi
FOUR_PI2 = 4 * math.pi ** 2

RULES = [
    ('r', ['R_T', 'h'], lambda v: v['R_T'] + v['h']),
    ('h', ['r', 'R_T'], lambda v: v['r'] - v['R_T']),
    ('R_T', ['r', 'h'], lambda v: v['r'] - v['h']),

    ('g0', ['M_T', 'R_T'], lambda v: G_CONST * v['M_T'] / v['R_T'] ** 2),
    ('M_T', ['g0', 'R_T'], lambda v: v['g0'] * v['R_T'] ** 2 / G_CONST),
    ('R_T', ['M_T', 'g0'], lambda v: math.sqrt(G_CONST * v['M_T'] / v['g0'])),

    ('g', ['M_T', 'r'], lambda v: G_CONST * v['M_T'] / v['r'] ** 2),
    ('g', ['g0', 'R_T', 'r'], lambda v: v['g0'] * v['R_T'] ** 2 / v['r'] ** 2),
    ('g', ['v', 'r'], lambda v: v['v'] ** 2 / v['r']),
    ('g', ['w', 'r'], lambda v: v['w'] ** 2 * v['r']),
    ('r', ['M_T', 'g'], lambda v: math.sqrt(G_CONST * v['M_T'] / v['g'])),
    ('M_T', ['g', 'r'], lambda v: v['g'] * v['r'] ** 2 / G_CONST),
    ('g0', ['g', 'r', 'R_T'], lambda v: v['g'] * v['r'] ** 2 / v['R_T'] ** 2),
    ('R_T', ['g0', 'g', 'r'], lambda v: v['r'] * math.sqrt(v['g'] / v['g0'])),
    ('r', ['g0', 'g', 'R_T'], lambda v: v['R_T'] * math.sqrt(v['g0'] / v['g'])),
    ('r', ['g', 'v'], lambda v: v['v'] ** 2 / v['g']),
    ('r', ['g', 'w'], lambda v: v['g'] / v['w'] ** 2),

    ('F', ['M_T', 'm', 'r'], lambda v: G_CONST * v['M_T'] * v['m'] / v['r'] ** 2),
    ('M_T', ['F', 'm', 'r'], lambda v: v['F'] * v['r'] ** 2 / (G_CONST * v['m'])),
    ('m', ['F', 'M_T', 'r'], lambda v: v['F'] * v['r'] ** 2 / (G_CONST * v['M_T'])),
    ('r', ['F', 'M_T', 'm'], lambda v: math.sqrt(G_CONST * v['M_T'] * v['m'] / v['F'])),

    ('v', ['g', 'r'], lambda v: math.sqrt(v['g'] * v['r'])),
    ('v', ['M_T', 'r'], lambda v: math.sqrt(G_CONST * v['M_T'] / v['r'])),
    ('v', ['g0', 'R_T', 'r'], lambda v: v['R_T'] * math.sqrt(v['g0'] / v['r'])),
    ('v', ['w', 'r'], lambda v: v['w'] * v['r']),
    ('v', ['T', 'r'], lambda v: TWO_PI * v['r'] / v['T']),
    ('r', ['M_T', 'v'], lambda v: G_CONST * v['M_T'] / v['v'] ** 2),
    ('M_T', ['v', 'r'], lambda v: v['v'] ** 2 * v['r'] / G_CONST),
    ('r', ['g0', 'R_T', 'v'], lambda v: v['g0'] * v['R_T'] ** 2 / v['v'] ** 2),
    ('g0', ['v', 'r', 'R_T'], lambda v: v['v'] ** 2 * v['r'] / v['R_T'] ** 2),
    ('R_T', ['g0', 'v', 'r'], lambda v: v['v'] * math.sqrt(v['r'] / v['g0'])),
    ('r', ['v', 'w'], lambda v: v['v'] / v['w']),
    ('r', ['v', 'T'], lambda v: v['v'] * v['T'] / TWO_PI),

    ('w', ['v', 'r'], lambda v: v['v'] / v['r']),
    ('w', ['g', 'r'], lambda v: math.sqrt(v['g'] / v['r'])),
    ('w', ['M_T', 'r'], lambda v: math.sqrt(G_CONST * v['M_T'] / v['r'] ** 3)),
    ('w', ['g0', 'R_T', 'r'],
     lambda v: v['R_T'] * math.sqrt(v['g0'] / v['r'] ** 3)),
    ('w', ['T'], lambda v: TWO_PI / v['T']),
    ('T', ['w'], lambda v: TWO_PI / v['w']),
    ('r', ['M_T', 'w'], lambda v: (G_CONST * v['M_T'] / v['w'] ** 2) ** (1 / 3)),
    ('M_T', ['w', 'r'], lambda v: v['w'] ** 2 * v['r'] ** 3 / G_CONST),
    ('g0', ['w', 'r', 'R_T'], lambda v: v['w'] ** 2 * v['r'] ** 3 / v['R_T'] ** 2),
    ('R_T', ['g0', 'w', 'r'],
     lambda v: v['w'] * v['r'] ** 1.5 / math.sqrt(v['g0'])),
    ('r', ['g0', 'R_T', 'w'],
     lambda v: (v['g0'] * v['R_T'] ** 2 / v['w'] ** 2) ** (1 / 3)),

    ('K', ['T', 'r'], lambda v: v['T'] ** 2 / v['r'] ** 3),
    ('K', ['M_T'], lambda v: FOUR_PI2 / (G_CONST * v['M_T'])),
    ('K', ['g0', 'R_T'], lambda v: FOUR_PI2 / (v['g0'] * v['R_T'] ** 2)),
    ('T', ['K', 'r'], lambda v: math.sqrt(v['K'] * v['r'] ** 3)),
    ('r', ['K', 'T'], lambda v: (v['T'] ** 2 / v['K']) ** (1 / 3)),
    ('M_T', ['K'], lambda v: FOUR_PI2 / (G_CONST * v['K'])),
    ('g0', ['K', 'R_T'], lambda v: FOUR_PI2 / (v['K'] * v['R_T'] ** 2)),
    ('R_T', ['g0', 'K'], lambda v: TWO_PI / math.sqrt(v['K'] * v['g0'])),
    ('r', ['M_T', 'T'],
     lambda v: (G_CONST * v['M_T'] * v['T'] ** 2 / FOUR_PI2) ** (1 / 3)),
    ('M_T', ['r', 'T'],
     lambda v: FOUR_PI2 * v['r'] ** 3 / (G_CONST * v['T'] ** 2)),

    ('Ec', ['m', 'v'], lambda v: 0.5 * v['m'] * v['v'] ** 2),
    ('v', ['Ec', 'm'], lambda v: math.sqrt(2 * v['Ec'] / v['m'])),
    ('m', ['Ec', 'v'], lambda v: 2 * v['Ec'] / v['v'] ** 2),

    ('Ep', ['m', 'M_T', 'r'], lambda v: -G_CONST * v['M_T'] * v['m'] / v['r']),
    ('Ep', ['m', 'g', 'r'], lambda v: -v['m'] * v['g'] * v['r']),
    ('Ep', ['m', 'g0', 'R_T', 'r'],
     lambda v: -v['m'] * v['g0'] * v['R_T'] ** 2 / v['r']),
    ('Em', ['m', 'M_T', 'r'],
     lambda v: -G_CONST * v['M_T'] * v['m'] / (2 * v['r'])),
    ('Em', ['m', 'g', 'r'], lambda v: -v['m'] * v['g'] * v['r'] / 2),
    ('Em', ['m', 'g0', 'R_T', 'r'],
     lambda v: -v['m'] * v['g0'] * v['R_T'] ** 2 / (2 * v['r'])),

    ('Ec', ['Em'], lambda v: -v['Em']),
    ('Em', ['Ec'], lambda v: -v['Ec']),
    ('Ec', ['Ep'], lambda v: -v['Ep'] / 2),
    ('Ep', ['Ec'], lambda v: -2 * v['Ec']),
    ('Em', ['Ep'], lambda v: v['Ep'] / 2),
    ('Ep', ['Em'], lambda v: 2 * v['Em']),
    ('Ep', ['Em', 'Ec'], lambda v: v['Em'] - v['Ec']),
    ('Em', ['Ep', 'Ec'], lambda v: v['Ep'] + v['Ec']),
    ('Ec', ['Em', 'Ep'], lambda v: v['Em'] - v['Ep']),

    ('m', ['Ep', 'M_T', 'r'], lambda v: -v['Ep'] * v['r'] / (G_CONST * v['M_T'])),
    ('m', ['Em', 'M_T', 'r'],
     lambda v: -2 * v['Em'] * v['r'] / (G_CONST * v['M_T'])),
    ('m', ['Ep', 'g', 'r'], lambda v: -v['Ep'] / (v['g'] * v['r'])),
    ('r', ['m', 'M_T', 'Em'],
     lambda v: -G_CONST * v['M_T'] * v['m'] / (2 * v['Em'])),
    ('r', ['m', 'M_T', 'Ep'],
     lambda v: -G_CONST * v['M_T'] * v['m'] / v['Ep']),
    ('M_T', ['m', 'r', 'Em'],
     lambda v: -2 * v['Em'] * v['r'] / (G_CONST * v['m'])),
]

def solve(knowns):
    vals = dict(knowns)
    changed = True
    while changed:
        changed = False
        for target, needs, f in RULES:
            if target in vals or any(k not in vals for k in needs):
                continue
            try:
                x = f(vals)
            except (ZeroDivisionError, ValueError, OverflowError, TypeError):
                continue
            if isinstance(x, (int, float)) and math.isfinite(x):
                vals[target] = x
                changed = True
    return vals

def parse(text):
    x = float(text.strip().replace(",", ".").replace(" ", ""))
    if not math.isfinite(x):
        raise ValueError
    return x

def plain(name):
    return re.sub(r"\[/?(sub|sup)\]", "", name)

def sign_error(key, x):
    if key in POSITIVE and x <= 0:
        return "doit être strictement positive"
    if key == 'h' and x < 0:
        return "ne peut pas être négative"
    if key in NEGATIVE and x >= 0:
        return "doit être négative"
    return None

def format_val(val):
    if val is None:
        return "Inconnu"
    if val == 0:
        return "0"
    a = abs(val)
    if a >= 1e5 or a < 1e-3:
        mant, exp = f"{val:.3e}".split("e")
        mant = mant.rstrip("0").rstrip(".")
        exp = int(exp)
        if exp == 0:
            return mant
        return f"{mant} × 10[sup]{exp}[/sup]"
    if a < 1:
        return f"{val:.4f}".rstrip("0").rstrip(".")
    return f"{val:.2f}".rstrip("0").rstrip(".")

def fmt_time(T):
    if T is None or not math.isfinite(T):
        return "Inconnu"
    j = int(T // 86400)
    rest = T - j * 86400
    h = int(rest // 3600)
    rest -= h * 3600
    mn = int(rest // 60)
    s = round(rest - mn * 60, 2)
    if s >= 60:
        s -= 60
        mn += 1
    if mn >= 60:
        mn -= 60
        h += 1
    if h >= 24:
        h -= 24
        j += 1
    s_txt = f"{s:.2f}".rstrip("0").rstrip(".") or "0"
    return "%d j %d h %d min %s s" % (j, h, mn, s_txt)

def conversion_lines(res):
    out = []
    for key in VAR_NAMES:
        if key not in res:
            continue
        val = res[key]
        if key in ('M_T', 'm'):
            out.append((VAR_NAMES[key], format_val(val / 1000.0) + " t"))
        elif key in ('R_T', 'h', 'r'):
            out.append((VAR_NAMES[key], format_val(val / 1000.0) + " km"))
        elif key == 'v':
            out.append((VAR_NAMES[key], format_val(val * 3.6) + " km/h"))
        elif key == 'T':
            out.append((VAR_NAMES[key], fmt_time(val)))
        elif key == 'F':
            out.append((VAR_NAMES[key], format_val(val / 1000.0) + " kN"))
    return out

def si_text(key, val):
    return "%s %s" % (format_val(val), VAR_UNITS[key])

def paint(w, bg, border=None, radius=None):
    radius = radius or dp(14)
    with w.canvas.before:
        col = Color(*bg)
        rect = RoundedRectangle(pos=w.pos, size=w.size, radius=[radius])
        if border:
            Color(*border)
            ln = Line(rounded_rectangle=(w.x, w.y, w.width, w.height, radius),
                      width=dp(1.5))

    def upd(*_):
        rect.pos, rect.size = w.pos, w.size
        if border:
            ln.rounded_rectangle = (w.x, w.y, w.width, w.height, radius)

    w.bind(pos=upd, size=upd)
    return col

class RoundButton(ButtonBehavior, Label):
    def __init__(self, text, on_tap, bg=CARD, align="center",
                 font_size=16, height=52, **kw):
        super().__init__(text=text, color=TEXT, bold=True, markup=True,
                         font_size=sp(font_size), size_hint_y=None,
                         height=dp(height), halign=align, valign="middle",
                         padding=(dp(16), 0), **kw)
        self._bg = bg
        self._col = paint(self, bg)
        self.bind(size=lambda i, s: setattr(i, "text_size", s))
        self.bind(state=self._on_state)
        self.bind(on_release=lambda *_: on_tap())

    def _on_state(self, *_):
        if self.state == "down":
            self._col.rgba = CARD_HOVER if self._bg == CARD else ACCENT_HOVER
        else:
            self._col.rgba = self._bg

def lbl(text, size=14, color=TEXT, bold=False, halign="left", markup=False, **kw):
    l = Label(text=text, font_size=sp(size), color=color, bold=bold,
              halign=halign, valign="middle", markup=markup,
              size_hint_y=None, **kw)
    l.bind(width=lambda i, w: setattr(i, "text_size", (w, None)))
    l.bind(texture_size=lambda i, s: setattr(i, "height", max(s[1], dp(20))))
    return l

def name_label(text, size=14):
    l = Label(text=text, markup=True, font_size=sp(size), color=TEXT,
              halign="left", valign="middle")
    l.bind(size=lambda i, s: setattr(i, "text_size", s))
    return l

def entry(hint="", bg=CARD, fs=18, h=48):
    return TextInput(
        multiline=False, hint_text=hint, font_size=sp(fs),
        size_hint_y=None, height=dp(h),
        background_normal="", background_active="", background_disabled_normal="",
        background_color=bg, foreground_color=TEXT, hint_text_color=MUTED,
        disabled_foreground_color=MUTED,
        cursor_color=ACCENT_HOVER, padding=[dp(10), dp(12)],
    )

def scroll_list():
    sv = ScrollView(do_scroll_x=False, bar_width=dp(3))
    box = BoxLayout(orientation="vertical", size_hint_y=None,
                    spacing=dp(6), padding=[dp(16), dp(8), dp(16), dp(40)])
    box.bind(minimum_height=box.setter("height"))
    sv.add_widget(box)
    return sv, box

class Card(GridLayout):
    def __init__(self, bg=CARD, border=None, **kw):
        super().__init__(cols=2, size_hint_y=None,
                         padding=[dp(12), dp(8)], spacing=dp(8), **kw)
        self.bind(minimum_height=self.setter("height"))
        paint(self, bg, border, dp(12))

class UnitOption(SpinnerOption):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.background_normal = ""
        self.background_down = ""
        self.background_color = CARD_HOVER
        self.color = TEXT
        self.font_size = sp(15)
        self.size_hint_y = None
        self.height = dp(44)

class UnitSpinner(Spinner):
    def __init__(self, names, **kw):
        super().__init__(text=names[0], values=tuple(names),
                         size_hint_x=None, width=dp(104),
                         background_normal="", background_down="",
                         background_disabled_normal="",
                         background_color=ACCENT, color=TEXT, bold=True,
                         font_size=sp(15), option_cls=UnitOption, **kw)
        with self.canvas.after:
            Color(*TEXT)
            self._tri = Triangle(points=[0, 0, 0, 0, 0, 0])
        self.bind(pos=self._arrow, size=self._arrow)

    def _arrow(self, *_):
        cx = self.right - dp(16)
        cy = self.center_y
        s = dp(5)
        self._tri.points = [cx - s, cy + s * 0.6, cx + s, cy + s * 0.6,
                            cx, cy - s * 0.6]

class InputRow(BoxLayout):
    def __init__(self, name, kind=None, unit="", with_check=True,
                 default="", **kw):
        super().__init__(orientation="vertical", size_hint_y=None,
                         padding=[dp(10), dp(6)], spacing=dp(4), **kw)
        self.name = name
        self.kind = kind
        self.cb = None
        self.entries = []
        self.spin = None
        self.bind(minimum_height=self.setter("height"))
        paint(self, CARD, radius=dp(12))

        top = BoxLayout(size_hint_y=None, height=dp(34), spacing=dp(4))
        if with_check:
            self.cb = CheckBox(size_hint_x=None, width=dp(40),
                               color=ACCENT_HOVER)
            top.add_widget(self.cb)
        top.add_widget(name_label(name))
        self.add_widget(top)

        line = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(4))
        if kind == 'time':
            for suffix, wd in (("j", 22), ("h", 22), ("min", 36), ("s", 18)):
                e = entry("0", BG, 16, 44)
                line.add_widget(e)
                self.entries.append(e)
                line.add_widget(Label(text=suffix, color=MUTED,
                                      font_size=sp(14),
                                      size_hint_x=None, width=dp(wd)))
        else:
            e = entry("valeur", BG, 18, 44)
            e.text = default
            line.add_widget(e)
            self.entries.append(e)
            if kind in UNIT_OPTIONS:
                self.spin = UnitSpinner([n for n, _ in UNIT_OPTIONS[kind]],
                                        height=dp(44))
                line.add_widget(self.spin)
            else:
                line.add_widget(Label(text=unit, markup=True, color=MUTED,
                                      font_size=sp(14), size_hint_x=None,
                                      width=dp(104)))
        self.add_widget(line)

        if self.cb:
            self._enable(False)
            self.cb.bind(active=lambda c, v: self._enable(v))

    def _enable(self, on):
        for e in self.entries:
            e.disabled = not on
        if self.spin:
            self.spin.disabled = not on
            self.spin.opacity = 1 if on else 0.45

    def filled(self):
        if self.cb:
            return self.cb.active
        return any(e.text.strip() for e in self.entries)

    def value(self):
        if self.kind == 'time':
            if not any(e.text.strip() for e in self.entries):
                raise ValueError
            j, h, mn, s = [parse(e.text) if e.text.strip() else 0.0
                           for e in self.entries]
            return j * 86400.0 + h * 3600.0 + mn * 60.0 + s
        x = parse(self.entries[0].text)
        if self.spin:
            x *= dict(UNIT_OPTIONS[self.kind])[self.spin.text]
        return x

    def snapshot(self):
        return (self.cb.active if self.cb else True,
                [e.text for e in self.entries],
                self.spin.text if self.spin else None)

    def restore(self, snap):
        active, texts, unit = snap
        if self.cb:
            self.cb.active = active
        for e, t in zip(self.entries, texts):
            e.text = t
        if self.spin and unit:
            self.spin.text = unit

class AstroAnimation(Widget):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.angle = 0.0
        self._ev = Clock.schedule_interval(self._tick, 1 / 30)
        self.bind(pos=self._draw, size=self._draw)

    def stop(self):
        self._ev.cancel()

    def _tick(self, dt):
        self.angle += 1.6 * dt
        self._draw()

    def _draw(self, *_):
        self.canvas.clear()
        cx, cy = self.center
        m = min(self.size)
        if m < 10:
            return
        er, orr = m * 0.12, m * 0.34
        sx = cx + orr * math.cos(self.angle)
        sy = cy + orr * math.sin(self.angle)
        sr = max(dp(5), er * 0.18)
        with self.canvas:
            Color(*MUTED)
            Line(circle=(cx, cy, orr), width=1)
            Color(0.11, 0.31, 0.85)
            Ellipse(pos=(cx - er, cy - er), size=(2 * er, 2 * er))
            Color(*ACCENT_HOVER)
            Line(points=[cx, cy, sx, sy], width=1)
            Color(*OK)
            Ellipse(pos=(sx - sr, sy - sr), size=(2 * sr, 2 * sr))

class AstroApp(App):
    title = "Satellite"
    icon = "icon.png"

    def build(self):
        Window.clearcolor = BG
        Window.softinput_mode = "below_target"
        Window.bind(on_keyboard=self._on_key)
        self.back_action = None
        self.anim = None
        self.target_var = None
        self.target_inputs = {}
        self.saved_inputs = {}
        self.std_rows = {}
        self.kep_rows = {}
        self.root_box = BoxLayout(orientation="vertical",
                                  padding=[0, dp(24), 0, 0])
        self.show_splash()
        return self.root_box

    def _on_key(self, window, key, *args):
        if key == 27 and self.back_action:
            self.back_action()
            return True
        return False

    def _clear(self):
        if self.anim:
            self.anim.stop()
            self.anim = None
        self.root_box.clear_widgets()

    def header(self, title, back):
        self.back_action = back
        box = BoxLayout(orientation="vertical", size_hint_y=None,
                        padding=[dp(16), dp(8), dp(16), 0], spacing=dp(6))
        box.bind(minimum_height=box.setter("height"))
        box.add_widget(RoundButton("< Retour", back, height=40, font_size=14,
                                   size_hint_x=None, width=dp(110)))
        box.add_widget(lbl(title, 20, bold=True, markup=True))
        self.root_box.add_widget(box)

    def read_rows(self, rows):
        vals, bad = {}, []
        for key, row in rows.items():
            if not row.filled():
                continue
            try:
                x = row.value()
            except ValueError:
                bad.append("%s : valeur invalide" % plain(row.name))
                continue
            msg = sign_error(key, x)
            if msg:
                bad.append("%s %s" % (plain(row.name), msg))
            else:
                vals[key] = x
        return vals, bad

    def show_splash(self):
        self._clear()
        self.back_action = None
        sv, box = scroll_list()

        # Logo : d'abord à côté de main.py (dans l'APK), puis dossiers usuels
        logo_candidates = [
            LOGO_PATH,
            os.path.join(os.getcwd(), "logo.png"),
            "/storage/emulated/0/python/logo.png",
        ]
        found_logo = next((p for p in logo_candidates if os.path.exists(p)), None)

        if found_logo:
            logo = Image(source=found_logo, size_hint_y=None, height=dp(280),
                         allow_stretch=True, keep_ratio=True)
            box.add_widget(logo)
        else:
            box.add_widget(lbl(
                "[b]Logo Satellite[/b]\nPlacez logo.png à côté de main.py",
                16, MUTED, halign="center", markup=True
            ))

        box.add_widget(lbl("L'Orbite du Satellite", 24, bold=True, halign="center"))

        importance = (
            "[b]Bienvenue sur l'application du Professeur Abdoul Aziz Hassane[/b]\n\n"
            "Cette application est un outil pédagogique conçu pour les élèves de "
            "Terminale Sciences Exactes  (TSE) et Terminale Sciences Experimentale (TSExp).\n\n"
            "Elle permet de :\n"
            "- Calculer les paramètres d'une orbite (vitesse, période, altitude...)\n"
            "- Appliquer la 3ème loi de Kepler\n"
            "- Calculer la force d'interaction gravitationnelle\n\n"
            "Un outil utile pour réussir en Physique-Chimie !"
        )
        lbl_imp = lbl(importance, 14, TEXT, markup=True)
        lbl_imp.text_size = (Window.width - dp(32), None)
        box.add_widget(lbl_imp)
        box.add_widget(Widget(size_hint_y=None, height=dp(20)))

        box.add_widget(RoundButton("Contacter sur WhatsApp : +223 69 25 72 30",
                                   self.open_whatsapp, bg=OK, height=50))

        box.add_widget(RoundButton("ENTRÉ", self.show_menu, bg=ACCENT, height=60,
                                   font_size=20))

        self.root_box.add_widget(sv)

    def open_whatsapp(self):
        webbrowser.open("https://wa.me/22369257230")

    def show_menu(self):
        self._clear()
        self.back_action = self.show_splash
        top = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(10))
        top.add_widget(lbl("L'Orbite du Satellite", 22, bold=True))
        self.anim = AstroAnimation()
        top.add_widget(self.anim)
        top.add_widget(RoundButton("Mode Standard", self.show_standard,
                                   bg=ACCENT, height=56))
        top.add_widget(RoundButton("Mode Inverse", self.show_inverse_target,
                                   height=56))
        top.add_widget(RoundButton("Loi de Kepler (2 satellites)",
                                   self.show_kepler, height=56))
        top.add_widget(RoundButton("< Retour à l'accueil", self.show_splash,
                                   height=44, font_size=14))
        self.root_box.add_widget(top)

    def show_standard(self):
        self._clear()
        self.header("Mode Standard", self.show_menu)
        sv, box = scroll_list()
        box.add_widget(lbl("Remplissez les cases et choisissez l'unité avec la "
                           "flèche. R[sub]T[/sub] et g[sub]0[/sub] sont "
                           "préremplis pour la Terre (modifiables). La masse "
                           "est facultative (sans elle : pas d'énergies ni de force).",
                           13, MUTED, markup=True))
        self.std_rows = {
            'm': InputRow("Masse du satellite (m)", 'mass', with_check=False),
            'h': InputRow("Altitude du satellite (h)", 'len', with_check=False),
            'R_T': InputRow(VAR_NAMES['R_T'], 'len', with_check=False,
                            default="6371000"),
            'g0': InputRow(VAR_NAMES['g0'], None, "N/kg", with_check=False,
                           default="9.81"),
        }
        for row in self.std_rows.values():
            box.add_widget(row)
        box.add_widget(RoundButton("Calculer", self.calc_standard, bg=ACCENT))
        self.std_msg = lbl("", 14, ERR)
        box.add_widget(self.std_msg)
        self.std_results = BoxLayout(orientation="vertical", size_hint_y=None,
                                     spacing=dp(4))
        self.std_results.bind(minimum_height=self.std_results.setter("height"))
        box.add_widget(self.std_results)
        self.root_box.add_widget(sv)

    def calc_standard(self):
        self.std_results.clear_widgets()
        self.std_msg.text = ""
        vals, bad = self.read_rows(self.std_rows)
        if bad:
            self.std_msg.text = "À corriger :\n" + "\n".join(bad)
            return
        missing = [plain(self.std_rows[k].name) for k in ('h', 'R_T', 'g0')
                   if k not in vals]
        if missing:
            self.std_msg.text = "Remplissez : " + ", ".join(missing)
            return
        self.display_results(self.std_results, solve(vals), None, vals)

    def show_inverse_target(self):
        self._clear()
        self.saved_inputs = {}
        self.header("Que voulez-vous calculer ?", self.show_menu)
        sv, box = scroll_list()
        for key, name in VAR_NAMES.items():
            box.add_widget(RoundButton(name,
                                       lambda k=key: self.show_inverse_input(k),
                                       align="left", font_size=15, height=48))
        self.root_box.add_widget(sv)

    def show_inverse_input(self, target_key, keep=False):
        self._clear()
        self.target_var = target_key
        self.target_inputs = {}
        self.header("Calculer : " + VAR_NAMES[target_key],
                    self.show_inverse_target)
        sv, box = scroll_list()
        box.add_widget(lbl("Cochez les valeurs connues, entrez-les et choisissez "
                           "l'unité avec la flèche :", 14, MUTED))
        box.add_widget(RoundButton(
            "Valeurs de la Terre (M[sub]T[/sub], R[sub]T[/sub])",
            self.fill_earth, height=44, font_size=14))

        for key, name in VAR_NAMES.items():
            if key == target_key:
                continue
            row = InputRow(name, KIND.get(key), VAR_UNITS[key])
            box.add_widget(row)
            self.target_inputs[key] = row
            if keep and key in self.saved_inputs:
                row.restore(self.saved_inputs[key])

        self.inv_msg = lbl("", 14, ERR)
        box.add_widget(self.inv_msg)
        box.add_widget(RoundButton("Résoudre", self.calc_inverse, bg=ACCENT))
        self.root_box.add_widget(sv)

    def fill_earth(self):
        for key, text, unit in (('M_T', "5.972e24", "kg"),
                                ('R_T', "6371000", "m")):
            row = self.target_inputs.get(key)
            if row:
                row.restore((True, [text], unit))

    def calc_inverse(self):
        self.saved_inputs = {k: row.snapshot()
                             for k, row in self.target_inputs.items()}
        knowns, bad = self.read_rows(self.target_inputs)
        if bad:
            self.inv_msg.text = "À corriger :\n" + "\n".join(bad)
            return
        if not knowns:
            self.inv_msg.text = "Cochez au moins une valeur connue."
            return
        self.show_inverse_results(solve(knowns), knowns)

    def show_inverse_results(self, vals, knowns):
        self._clear()
        self.header("Résultats",
                    lambda: self.show_inverse_input(self.target_var, keep=True))
        sv, box = scroll_list()

        if self.target_var not in vals:
            box.add_widget(lbl("VALEURS INSUFFISANTES", 20, ERR, bold=True,
                               halign="center"))
            box.add_widget(lbl("Impossible de calculer %s avec ces données."
                               % plain(VAR_NAMES[self.target_var]), 14, MUTED,
                               halign="center"))
            self.display_results(box, vals, None, knowns)
        else:
            self.display_results(box, vals, self.target_var, knowns)

        if 'm' not in vals and any(k not in vals for k in ('Ec', 'Ep', 'Em', 'F')):
            box.add_widget(lbl("Note : les énergies et la force sont impossibles "
                               "à calculer sans la masse du satellite (m).", 13, MUTED,
                               halign="center"))
        self.root_box.add_widget(sv)

    def show_kepler(self):
        self._clear()
        self.header("Loi de Kepler", self.show_menu)
        sv, box = scroll_list()
        box.add_widget(lbl("3ème loi de Kepler : T[sup]2[/sup] / r[sup]3[/sup] = "
                           "constante, pour deux satellites qui tournent autour "
                           "du même astre. Cochez 3 valeurs connues : le "
                           "programme calcule la 4ème. Ici r est la distance "
                           "au centre de l'astre.", 13, MUTED, markup=True))
        self.kep_rows = {
            'r1': InputRow("Rayon de l'orbite r[sub]1[/sub]", 'len'),
            'T1': InputRow("Période T[sub]1[/sub]", 'time'),
            'r2': InputRow("Rayon de l'orbite r[sub]2[/sub]", 'len'),
            'T2': InputRow("Période T[sub]2[/sub]", 'time'),
        }
        for row in self.kep_rows.values():
            box.add_widget(row)
        self.kep_msg = lbl("", 14, ERR)
        box.add_widget(self.kep_msg)
        box.add_widget(RoundButton("Calculer", self.calc_kepler, bg=ACCENT))
        self.root_box.add_widget(sv)

    def calc_kepler(self):
        vals, bad = self.read_rows(self.kep_rows)
        if bad:
            self.kep_msg.text = "À corriger :\n" + "\n".join(bad)
            return
        if len(vals) != 3:
            self.kep_msg.text = "Cochez exactement 3 valeurs connues."
            return
        miss = [k for k in self.kep_rows if k not in vals][0]
        r1, T1, r2, T2 = (vals.get(k) for k in ('r1', 'T1', 'r2', 'T2'))
        if miss == 'T2':
            T2 = T1 * (r2 / r1) ** 1.5
        elif miss == 'T1':
            T1 = T2 * (r1 / r2) ** 1.5
        elif miss == 'r2':
            r2 = r1 * (T2 / T1) ** (2 / 3)
        else:
            r1 = r2 * (T1 / T2) ** (2 / 3)
        self.show_kepler_results({'r1': r1, 'T1': T1, 'r2': r2, 'T2': T2}, miss)

    def show_kepler_results(self, res, miss):
        self._clear()
        self.header("Résultat", self.show_kepler)
        sv, box = scroll_list()
        names = {'r1': "Rayon de l'orbite r[sub]1[/sub]",
                 'T1': "Période T[sub]1[/sub]",
                 'r2': "Rayon de l'orbite r[sub]2[/sub]",
                 'T2': "Période T[sub]2[/sub]"}

        box.add_widget(lbl("Valeur recherchée (unités SI) :", 15,
                           ACCENT_HOVER, bold=True))
        self.row_text(box, names[miss], si_text(miss, res[miss]), big=True,
                      bg=CARD_HOVER, border=ACCENT_HOVER)
        box.add_widget(lbl("Autres valeurs (unités SI) :", 15, OK, bold=True))
        for key in ('r1', 'T1', 'r2', 'T2'):
            if key != miss:
                self.row_text(box, names[key] + " (saisi)",
                              si_text(key, res[key]))

        K = res['T1'] ** 2 / res['r1'] ** 3
        M = FOUR_PI2 * res['r1'] ** 3 / (G_CONST * res['T1'] ** 2)
        box.add_widget(lbl("Constante de Kepler et astre attracteur :", 15,
                           OK, bold=True))
        self.row_text(box, VAR_NAMES['K'], si_text('K', K))
        self.row_text(box, "Masse de l'astre (M = 4π²r³ / G·T²)",
                      si_text('M_T', M))

        box.add_widget(lbl("Conversions :", 15, ACCENT_HOVER, bold=True))
        for key in ('r1', 'r2'):
            self.row_text(box, names[key], format_val(res[key] / 1000.0) + " km")
        for key in ('T1', 'T2'):
            self.row_text(box, names[key], fmt_time(res[key]))
        self.row_text(box, "Masse de l'astre",
                      format_val(M / 1000.0) + " t")
        self.root_box.add_widget(sv)

    def row_text(self, parent, name, text, big=False, bg=CARD, border=None):
        c = Card(bg=bg, border=border)
        c.add_widget(lbl(name, 17 if big else 13, TEXT if big else MUTED,
                         bold=big, size_hint_x=0.5, markup=True))
        c.add_widget(lbl(text, 18 if big else 13,
                         ACCENT_HOVER if big else TEXT,
                         bold=True, halign="right", markup=True,
                         size_hint_x=0.5))
        parent.add_widget(c)

    def row(self, parent, name, val, key, big=False, bg=CARD, border=None):
        self.row_text(parent, name, si_text(key, val), big, bg, border)

    def display_results(self, parent, results, target=None, inputs=None):
        if target and target in results:
            parent.add_widget(lbl("Valeur recherchée (unités SI) :", 15,
                                  ACCENT_HOVER, bold=True))
            self.row(parent, VAR_NAMES[target], results[target], target,
                     big=True, bg=CARD_HOVER, border=ACCENT_HOVER)
            parent.add_widget(lbl("Autres valeurs (unités SI) :", 15, OK,
                                  bold=True))
        elif results:
            parent.add_widget(lbl("Toutes les valeurs (unités SI) :", 15, OK,
                                  bold=True))

        for key, name in VAR_NAMES.items():
            if key == target or results.get(key) is None:
                continue
            suffix = " (saisi)" if inputs and key in inputs else ""
            self.row(parent, name + suffix, results[key], key)

        lines = conversion_lines(results)
        if lines:
            parent.add_widget(lbl("Conversions :", 15, ACCENT_HOVER, bold=True))
            for name, text in lines:
                self.row_text(parent, name, text)

if __name__ == "__main__":
    AstroApp().run()
