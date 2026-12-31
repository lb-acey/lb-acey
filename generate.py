#!/usr/bin/env python3
"""Baut alle Grafiken der Profil-Readme. Nur Python-Standardbibliothek.

    python generate.py            # holt Live-Daten (braucht GITHUB_TOKEN)
    python generate.py --offline  # nutzt nur assets/data.json

Texte, Projekte und Skills stehen oben und lassen sich frei ändern.
"""
import datetime as dt, json, os, sys, urllib.request
from html import escape
from pathlib import Path
from zoneinfo import ZoneInfo

USER = "lb-acey"
RELEASE = dt.date(2027, 3, 25)          # RiotNetwork
LAT, LON = 51.5, 7.5                    # grob Mitte NRW, für das Wetter im Fenster

PROJECTS = [  # datei, jahr, status, titel, zeile 1, zeile 2, tags, icon
    ("p-portfolio", "2026", "Live", "lb-acey.xyz", "Mein Portfolio – handgeschrieben,", "ohne Framework, ausgeliefert über nginx.", ["HTML", "CSS", "nginx"], "globe"),
    ("p-angel", "2026", "Live", "Angel-Scripts", "Hochwertige FiveM Scripts", "für deinen Roleplay-Server.", ["Lua", "Node.js"], "wing"),
    ("p-riot", "2027", "In Entwicklung", "RiotNetwork", "Mein eigener Minecraft-Server.", "Erster Spielmodus: School.", ["Java", "Paper", "Velocity"], "cube"),
    ("p-fosstekk", "2023", "Aktiv", "Fosstekk", "Feinster Hardtekk von mir :D", "", ["FL Studio", "Electribe 2S"], "wave"),
]
SKILLS = {
    "Frontend": ["HTML", "CSS", "JavaScript", "TypeScript", "React"],
    "Backend & Server": ["Linux", "nginx", "Docker", "Node.js", "Python", "MySQL", "PHP"],
    "Tools": ["Git", "VS Code", "CI/CD", "Cloudflare", "Bash", "JetBrains"],
}

TERMINAL = [  # läuft auf dem linken Monitor
    "$ whoami", "Lucas aka Acey",
    "$ cat fokus.txt", "Web · Self-Hosting · Infra",
    "$ systemctl is-active nginx", "active",
    "$ cat stack.txt", "Linux · nginx · Docker",
    "$ play fosstekk", "♪ Hardtekk ♪",
    "$ energy --count", "∞",
]

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "assets"
BG, ELEV, TEXT, DIM, MUTE = "#07050b", "#0f0b17", "#ece8f5", "#9c94b0", "#6b6480"
P3, P4, P5, P6, P8 = "#c4b5fd", "#a78bfa", "#8b5cf6", "#7c3aed", "#3b1d6e"
SANS = "ui-sans-serif,system-ui,-apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif"
MONO = "ui-monospace,'JetBrains Mono','SF Mono','Cascadia Code',Consolas,monospace"

# ---------------------------------------------------------------- Bausteine

def R(x, y, w, h, fill, rx=0, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" rx="{rx}" {extra}/>'

def T(x, y, s, size=14, fill=TEXT, weight=400, font=SANS, extra=""):
    return f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}" fill="{fill}" {extra}>{escape(str(s))}</text>'

GLYPHS = {
    "A": "01110 10001 10001 11111 10001 10001 10001", "B": "11110 10001 11110 10001 10001 10001 11110",
    "C": "01111 10000 10000 10000 10000 10000 01111", "D": "11110 10001 10001 10001 10001 10001 11110",
    "E": "11111 10000 11110 10000 10000 10000 11111", "H": "10001 10001 11111 10001 10001 10001 10001",
    "I": "11111 00100 00100 00100 00100 00100 11111", "K": "10001 10010 11100 10010 10001 10001 10001",
    "N": "10001 11001 10101 10011 10001 10001 10001", "O": "01110 10001 10001 10001 10001 10001 01110",
    "R": "11110 10001 10001 11110 10100 10010 10001", "T": "11111 00100 00100 00100 00100 00100 00100",
    "W": "10001 10001 10001 10101 10101 11011 10001", "Y": "10001 01010 00100 00100 00100 00100 00100",
    "S": "01111 10000 01110 00001 00001 00001 11110", "G": "01111 10000 10000 10011 10001 10001 01111",
    "L": "10000 10000 10000 10000 10000 10000 11111", "P": "11110 10001 10001 11110 10000 10000 10000",
    "0": "01110 10001 10011 10101 11001 10001 01110", "1": "00100 01100 00100 00100 00100 00100 01110",
    "2": "01110 10001 00001 00110 01000 10000 11111", "3": "11110 00001 00001 01110 00001 00001 11110",
    "4": "00010 00110 01010 10010 11111 00010 00010", "5": "11111 10000 11110 00001 00001 10001 01110",
    "6": "00110 01000 10000 11110 10001 10001 01110", "7": "11111 00001 00010 00100 01000 01000 01000",
    "8": "01110 10001 10001 01110 10001 10001 01110", "9": "01110 10001 10001 01111 00001 00010 01100",
    "+": "00000 00100 00100 11111 00100 00100 00000", ",": "00000 00000 00000 00000 00110 00100 01000",
    ".": "00000 00000 00000 00000 00000 01100 01100", "°": "01100 10010 01100 00000 00000 00000 00000",
    "-": "00000 00000 00000 11111 00000 00000 00000", " ": "00000 00000 00000 00000 00000 00000 00000",
}

def pw(s, px):
    return len(s) * 6 * px - px

def pix(x, y, s, px, fill):
    out = []
    for i, ch in enumerate(s):
        for r, row in enumerate(GLYPHS.get(ch, GLYPHS[" "]).split()):
            for c, bit in enumerate(row):
                if bit == "1":
                    out.append(f"M{x + (i * 6 + c) * px} {y + r * px}h{px}v{px}h-{px}z")
    return f'<path d="{"".join(out)}" fill="{fill}"/>'

def svg(name, w, h, body, css="", label=""):
    motion = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
    (OUT / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label or name)}">'
        f"<style>{css}{motion}</style>{body}</svg>", encoding="utf-8")

def card(x, y, w, h, fill=ELEV):
    return R(x + .5, y + .5, w - 1, h - 1, fill, 16, 'stroke="#a78bfa" stroke-opacity=".16"')

def heading(num, title, width=840):
    tw = 62 + int(len(title) * 13.6)
    return (T(24, 40, num, 13, P4, 700, MONO) + T(52, 41, title, 24, TEXT, 700, extra='letter-spacing="-.5"')
            + f'<line x1="{tw + 24}" y1="33" x2="{width - 24}" y2="33" stroke="#a78bfa" stroke-opacity=".18"/>')

# ---------------------------------------------------------------- Zimmer

def weather_window(w):
    x, y, ww, wh = 44, 66, 150, 128
    day = bool(w and w.get("day"))
    code = w.get("code", 0) if w else 0
    b = [R(x - 7, y - 7, ww + 14, wh + 14, "#2a1f40"), R(x, y, ww, wh, "#6d8fe8" if day else "#140d2b")]
    if day:
        b.append(R(x + 112, y + 16, 20, 20, "#ffd86b"))
    else:
        b.append(f'<circle cx="{x + 121}" cy="{y + 27}" r="11" fill="#e9e2ff"/><circle cx="{x + 127}" cy="{y + 22}" r="10" fill="#140d2b"/>')
        for i, (sx, sy) in enumerate([(16, 18), (44, 40), (88, 14), (62, 74), (130, 62), (20, 88), (100, 52)]):
            b.append(R(x + sx, y + sy, 3, 3, P3, extra=f'class="tw" style="animation-delay:{i * .4}s"'))
    if code >= 2:
        for i, (cx, cy) in enumerate([(12, 26), (70, 56)]):
            b.append(f'<g class="cl" style="animation-delay:-{i * 7}s">' + R(x + cx, y + cy, 40, 9, "#b9b0d6") + R(x + cx + 8, y + cy - 7, 20, 7, "#b9b0d6") + "</g>")
    snow = 71 <= code <= 77 or code in (85, 86)
    rain = 51 <= code <= 67 or 80 <= code <= 82 or code >= 95
    if snow or rain:
        for i in range(16):
            b.append(R(x + 6 + (i * 37) % 138, y, 2, 3 if snow else 8, "#fff" if snow else "#8fb4ff",
                       extra=f'class="fall" style="animation-duration:{3 if snow else .9}s;animation-delay:-{(i * 7 % 10) / 10}s"'))
    for bx, bh in [(0, 30), (22, 46), (48, 24), (70, 38), (98, 20), (118, 34)]:  # Skyline
        b.append(R(x + bx, y + wh - bh, 24, bh, "#0b0716"))
        b += [R(x + bx + 6, y + wh - bh + 7, 3, 3, "#ffd86b"), R(x + bx + 14, y + wh - bh + 15, 3, 3, "#ffd86b")]
    b += [R(x + ww // 2 - 3, y, 6, wh, "#2a1f40"), R(x, y + wh // 2 - 3, ww, 6, "#2a1f40")]
    label = f'NRW {round(w["temp"])}°C' if w else "NRW"
    b.append(pix(x + (ww - pw(label, 2)) // 2, y + wh + 16, label, 2, DIM))
    return f'<clipPath id="win">{R(x, y, ww, wh, "#000")}</clipPath>' + b[0] + '<g clip-path="url(#win)">' + "".join(b[1:]) + "</g>"

def hero(d, today):
    W, H = 840, 420
    b = [f'<clipPath id="all">{R(0, 0, W, H, "#000", 16)}</clipPath><g clip-path="url(#all)">', R(0, 0, W, H, BG)]
    b.append(f'<radialGradient id="glow"><stop offset="0" stop-color="{P6}" stop-opacity=".38"/><stop offset="1" stop-color="{P6}" stop-opacity="0"/></radialGradient>')
    b.append('<ellipse cx="420" cy="30" rx="430" ry="290" fill="url(#glow)"/>')
    for gx in range(0, W, 56):
        b.append(R(gx, 0, 1, 318, P4, extra='opacity=".05"'))
    for gy in range(0, 318, 56):
        b.append(R(0, gy, W, 1, P4, extra='opacity=".05"'))
    # Boden
    b.append(R(0, 318, W, H - 318, "#1a1228"))
    b.append(R(0, 318, W, 5, "#2e2147"))
    for i, fy in enumerate(range(343, H, 24)):
        b.append(R(0, fy, W, 2, "#110b1b"))
        for fx in range(40 + i * 70, W, 210):
            b.append(R(fx, fy - 22, 2, 22, "#110b1b"))
    # Namensschild
    s = "HI, ICH BIN ACEY"
    sw = pw(s, 3)
    b.append(R(420 - sw // 2 - 16, 22, sw + 32, 45, ELEV, extra=f'stroke="{P5}" stroke-width="3"'))
    b.append(pix(420 - sw // 2, 34, s, 3, TEXT))
    b.append(weather_window(d.get("weather")))
    # Regal mit Büchern (= Sprachen)
    b.append(R(640, 138, 172, 8, "#4a3570"))
    cols = ["#e34c26", "#663399", "#f1e05a", "#3178c6", "#3572a5", "#4f5d95", "#b07219", "#5b5bd6"]
    for i, lang in enumerate(["HTML", "CSS", "JS", "TS", "PY", "PHP", "JAVA", "LUA"]):
        h = 58 + (i * 13) % 17
        x = 646 + i * 20
        b.append(R(x, 138 - h, 18, h, cols[i]))
        b.append(T(x + 13, 132, lang, 10, "#111" if lang == "JS" else "#fff", 700, MONO, f'transform="rotate(-90 {x + 13} 132)"'))
    # Regal mit Energy-Dosen
    b.append(R(640, 214, 172, 8, "#4a3570"))
    for i in range(6):
        x = 650 + i * 22
        b += [R(x, 182, 16, 32, P8 if i % 2 else P6), R(x + 2, 179, 12, 3, "#b9b0d6"), R(x + 4, 192, 8, 4, TEXT), R(x + 6, 198, 4, 6, P3)]
    b.append(pix(782, 186, "+", 3, P3))
    # Monitor links: Terminal
    b += [R(236, 98, 238, 150, "#05040a"), R(240, 102, 230, 142, "#0d0918"), R(344, 248, 22, 16, "#2a1f40"), R(320, 262, 70, 6, "#2a1f40")]
    b.append(f'<clipPath id="scr">{R(244, 108, 222, 130, "#000")}</clipPath><g clip-path="url(#scr)"><g class="scroll">')
    for i, line in enumerate(TERMINAL * 2):
        b.append(T(248, 122 + i * 18, line, 10.5, "#4ade80" if line.startswith("$") else P3, 400, MONO))
    b.append("</g></g>")
    # Monitor rechts: Countdown
    left = (RELEASE - today).days
    b += [R(482, 112, 140, 136, "#05040a"), R(486, 116, 132, 128, "#160f26"), R(542, 248, 20, 16, "#2a1f40"), R(522, 262, 60, 6, "#2a1f40")]
    b.append(pix(552 - pw("RIOT", 3) // 2, 128, "RIOT", 3, P4))
    if left > 0:
        num = str(left)
        b.append(pix(552 - pw(num, 7) // 2, 160, num, 7, TEXT))
        b.append(T(552, 232, "Tage bis Release", 11, DIM, 400, MONO, 'text-anchor="middle"'))
    else:
        b.append(pix(552 - pw("LIVE", 5) // 2, 172, "LIVE", 5, "#4ade80"))
    # Tisch
    b += [R(204, 268, 440, 14, "#6d4a9e"), R(204, 282, 440, 5, "#4a3570"), R(220, 287, 10, 62, "#3b2a5c"), R(618, 287, 10, 62, "#3b2a5c")]
    # Mikrofon mit Arm
    b.append('<path d="M214 268V206L232 176" stroke="#4a4360" stroke-width="5" fill="none"/>')
    b += [R(224, 160, 18, 32, "#8d86a3", 7), R(224, 174, 18, 4, "#4a4360")]
    # Tastatur, Maus, Audio-Interface, Kopfhörer
    b.append(R(300, 256, 108, 12, "#241a38"))
    for i in range(12):
        b.append(R(304 + i * 8.6, 259, 6, 3, P5, extra=f'class="rgb" style="animation-delay:{i * .15}s"'))
    b += [R(420, 259, 14, 9, "#c9c2dc", 4), R(446, 250, 30, 18, "#15101f"), R(450, 254, 3, 9, P4), R(457, 252, 3, 11, P4), R(464, 256, 3, 7, P4)]
    b.append('<path d="M592 262v-2a14 14 0 0 1 28 0v2" stroke="#c9c2dc" stroke-width="5" fill="none"/>')
    b += [R(586, 256, 11, 12, "#4a4360", 3), R(615, 256, 11, 12, "#2a1f40", 3)]
    # Electribe
    b.append(R(492, 253, 82, 15, "#3f3a4e"))
    for i in range(8):
        b.append(R(496 + i * 9.6, 260, 6, 5, "#60a5fa", extra=f'class="beat" style="animation-delay:{i * .12}s"'))
    b += [R(498, 255, 14, 3, "#4ade80"), R(556, 255, 4, 3, TEXT), R(565, 255, 4, 3, TEXT)]
    # Stuhl
    b += [R(352, 286, 100, 62, "#120d1d", 10), R(362, 292, 80, 6, P6), R(396, 348, 12, 26, "#2a2438"), R(366, 372, 72, 7, "#2a2438"), R(364, 379, 10, 8, "#0b0810"), R(430, 379, 10, 8, "#0b0810")]
    # Serverschrank (Self-Hosting)
    b.append(R(704, 244, 92, 130, "#181225", extra='stroke="#4a3570" stroke-width="3"'))
    for row in range(5):
        y = 254 + row * 23
        b.append(R(712, y, 76, 17, "#0b0813"))
        for i in range(3):
            b.append(R(718 + i * 9, y + 6, 5, 5, "#4ade80" if (row + i) % 3 else P4, extra=f'class="tw" style="animation-delay:{(row * 3 + i) % 7 * .3}s"'))
        b.append(R(754, y + 6, 28, 2, "#2e2147") + R(754, y + 10, 28, 2, "#2e2147"))
    # PC-Tower
    b += [R(108, 272, 56, 96, "#15101f", extra='stroke="#3b2a5c" stroke-width="3"'), R(118, 284, 36, 36, "#0b0813")]
    b.append(f'<circle class="spin" cx="136" cy="302" r="13" fill="none" stroke="{P5}" stroke-width="5" stroke-dasharray="12 8"/>')
    b.append(R(118, 334, 36, 4, P6, extra='class="rgb"'))
    b.append(T(826, 410, "lb-acey.xyz", 11, MUTE, 400, MONO, 'text-anchor="end"'))
    b.append("</g>")
    css = (".scroll{animation:up 16s linear infinite}@keyframes up{to{transform:translateY(-%dpx)}}" % (len(TERMINAL) * 18) +
           ".tw{animation:tw 2.4s ease-in-out infinite}@keyframes tw{50%{opacity:.2}}"
           ".rgb{animation:rgb 2.6s ease-in-out infinite}@keyframes rgb{50%{opacity:.3}}"
           ".beat{animation:beat .96s steps(1) infinite}@keyframes beat{50%{opacity:.25}}"
           ".cl{animation:cl 18s ease-in-out infinite alternate}@keyframes cl{to{transform:translateX(34px)}}"
           ".fall{animation:fall 1s linear infinite}@keyframes fall{to{transform:translateY(130px)}}"
           ".spin{transform-origin:136px 302px;animation:spin 3s linear infinite}@keyframes spin{to{transform:rotate(360deg)}}")
    svg("hero", W, H, "".join(b), css, "Pixel-Zimmer von Acey mit Wetter, Terminal und RiotNetwork-Countdown")

# ---------------------------------------------------------------- Karten

def portrait(x, y, px=4):
    """Pixel-Version des Profilbilds (36x36): von hinten, mit Cap und Rucksack."""
    def q(cx, cy, w, h, fill):
        return R(x + cx * px, y + cy * px, w * px, h * px, fill)
    b = [q(0, 0, 36, 7, "#2a1854"), q(0, 7, 36, 6, "#46277f"), q(0, 13, 36, 6, "#6d3fc0"), q(0, 19, 36, 5, "#a374e8")]
    b += [q(28, 3, 3, 5, "#f1eaff"), q(27, 4, 5, 3, "#f1eaff")]                     # Mond
    b += [q(cx, cy, 1, 1, P3) for cx, cy in [(4, 3), (11, 6), (22, 2), (33, 11), (18, 9)]]
    b += [q(0, 12, 9, 12, "#1d1233"), q(1, 11, 7, 1, "#8b4a86"), q(2, 14, 2, 2, "#ffd86b"), q(5, 17, 2, 2, "#ffd86b")]  # Gebäude
    for cx, cy, w in [(24, 17, 4), (27, 14, 6), (32, 16, 4), (6, 21, 6), (0, 20, 7), (23, 20, 13)]:  # Büsche
        b.append(q(cx, cy, w, 24 - cy, "#171029"))
    b += [q(0, 24, 36, 12, "#231838"), q(9, 28, 18, 8, "#56418a"), q(12, 24, 12, 4, "#47346f")]  # Weg
    b += [q(cx, cy, 2, 1, "#5b3f8f") for cx, cy in [(2, 27), (6, 31), (30, 26), (27, 32), (3, 34), (32, 30)]]
    # Person
    b += [q(13, 31, 4, 5, "#1b1628"), q(19, 31, 4, 5, "#1b1628")]                    # Beine
    b += [q(11, 18, 14, 14, "#0c0913"), q(10, 20, 16, 9, "#0c0913")]                 # Jacke
    b += [q(9, 21, 2, 9, "#0c0913"), q(25, 21, 2, 9, "#0c0913"), q(9, 30, 2, 2, "#e0a98c"), q(25, 30, 2, 2, "#e0a98c")]
    b += [q(13, 20, 10, 11, "#3b2a5c"), q(14, 19, 8, 1, "#3b2a5c"), q(14, 25, 8, 5, "#4a3570"),  # Rucksack
          q(14, 25, 8, 1, P5), q(13, 18, 2, 3, "#6d4a9e"), q(21, 18, 2, 3, "#6d4a9e"), q(17, 26, 2, 2, P3)]
    b += [q(16, 16, 4, 3, "#e0a98c"), q(14, 12, 8, 5, "#3a2418"), q(13, 13, 1, 2, "#e0a98c"), q(22, 13, 1, 2, "#e0a98c")]  # Kopf
    b += [q(14, 9, 8, 4, "#b9b0d6"), q(15, 8, 6, 1, "#b9b0d6"), q(13, 11, 10, 2, "#9c94b0"), q(17, 12, 2, 1, "#3a2418")]   # Cap
    return f'<clipPath id="av">{R(x, y, 36 * px, 36 * px, "#000", 16)}</clipPath><g clip-path="url(#av)" shape-rendering="crispEdges">{"".join(b)}</g>'

def about(d):
    b = [card(0, 0, 840, 312), heading("01", "Über mich")]
    b += [R(24, 66, 196, 30, P8, 15, f'fill-opacity=".35" stroke="{P4}" stroke-opacity=".35"'), R(38, 77, 8, 8, "#4ade80", 4, 'class="p"'),
          T(54, 86, "Verfügbar für Projekte", 12, P3, 700, MONO)]
    b.append(f'<text x="24" y="138" font-family="{SANS}" font-size="28" font-weight="700" fill="{TEXT}" letter-spacing="-.8">Hi, ich bin <tspan fill="{P5}">Acey</tspan>. <tspan fill="{DIM}">Ich baue Websites.</tspan></text>')
    lines = ["Ich bin Lucas, online meist als Acey unterwegs. Mich begeistert alles, was",
             "zwischen Code und Server passiert – von der ersten Zeile HTML bis zur",
             "fertig konfigurierten Maschine, auf der alles läuft."]
    b += [T(24, 170 + i * 22, l, 14.5, DIM) for i, l in enumerate(lines)]
    b += [T(24, 250, "Einfach, schnell, ohne Schnickschnack.", 14.5, TEXT, 600),
          T(24, 284, "NRW, Germany  ·  @Angel-Scripts  ·  lb-acey.xyz", 12, MUTE, 400, MONO)]
    x, y, s = 664, 100, 144
    b.append(R(x - 4, y - 4, s + 8, s + 8, P8, 20))
    b.append(portrait(x, y))
    svg("about", 840, 312, "".join(b), ".p{animation:p 2s ease-in-out infinite}@keyframes p{50%{opacity:.3}}", "Über mich")

def streaks(days, today):
    best = run = 0
    d = today - dt.timedelta(days=364)
    while d <= today:
        run = run + 1 if days.get(d.isoformat(), 0) else 0
        best = max(best, run)
        d += dt.timedelta(days=1)
    window = [n for k, n in days.items() if (today - dt.timedelta(days=364)).isoformat() <= k <= today.isoformat()]
    return sum(window), sum(1 for n in window if n), best

def stats(d, today):
    total, _, best = streaks(d["days"], today)
    items = [(f"{total}", "Contributions"), ("5+", "Jahre am Coden"), ("20+", "Projekte"), (f"{best}", "Tage beste Serie")]
    b = [card(0, 0, 840, 96)]
    for i, (v, l) in enumerate(items):
        x = 36 + i * 204
        b += [pix(x, 24, v, 4, P3), T(x, 76, l, 12.5, DIM)]
        if i:
            b.append(R(x - 24, 22, 1, 52, P4, extra='opacity=".16"'))
    svg("stats", 840, 96, "".join(b), label=", ".join(f"{v} {l}" for v, l in items))

def title_bar(name, num, title):
    svg(name, 840, 64, card(0, 0, 840, 64) + heading(num, title), label=title)

def now():
    b = [card(0, 0, 840, 214), heading("02", "Woran ich gerade arbeite")]
    blocks = [(24, "RiotNetwork", ["Mein Minecraft-Netzwerk bekommt mit School", "seinen ersten Spielmodus: eigenes Levelsystem,",
                                   "Quests und freischaltbare Minen.", f"Release geplant: {RELEASE:%d.%m.%Y}"]),
              (426, "Dieses Portfolio", ["Neu ist die Setup-Seite.", "Und irgendwo auf der Seite hat sich",
                                        "noch etwas versteckt.", "lb-acey.xyz/setup"])]
    for x, title, lines in blocks:
        b += [card(x, 66, 390, 126, BG), T(x + 18, 93, title, 15, TEXT, 700)]
        b += [T(x + 18, 118 + i * 18 + (8 if i == 3 else 0), l, 12.5, P4 if i == 3 else DIM, 400, MONO if i == 3 else SANS) for i, l in enumerate(lines)]
    svg("h-work", 840, 214, "".join(b), label="Woran ich gerade arbeite: RiotNetwork und dieses Portfolio")

ICONS = {  # 9x9
    "globe": "..#####.. .#..#..#. #..#.#..# ######### #..#.#..# ######### #..#.#..# .#..#..#. ..#####..",
    "wing": "#.......# ##.....## ###...### ####.#### .###.###. ..##.##.. ...###... ....#.... .........",
    "cube": "....#.... ..##.##.. ##.....## #.##.##.# #...#...# #...#...# ##..#..## ..#.#.#.. ....#....",
    "wave": "....#.... ....#.... ..#.#.... ..#.#.#.. #.#.#.#.# ..#.#.#.. ..#.#.... ....#.... ....#....",
}

def project(p):
    name, year, status, title, l1, l2, tags, icon = p
    b = [card(0, 0, 414, 172), R(20, 20, 56, 56, P8, 10, 'fill-opacity=".45"')]
    for r, row in enumerate(ICONS[icon].split()):
        b += [R(26 + c * 5, 26 + r * 5, 5, 5, P3) for c, ch in enumerate(row) if ch == "#"]
    live = status in ("Live", "Aktiv")
    col = "#4ade80" if live else P4
    b += [T(92, 38, title, 18, TEXT, 700), T(92, 60, year, 12, MUTE, 400, MONO)]
    pill = int(len(status) * 6.7) + 30
    b += [R(394 - pill, 46, pill, 22, col, 11, 'fill-opacity=".1"'), R(403 - pill, 54, 6, 6, col, 3), T(415 - pill, 61, status, 11, col, 600, MONO)]
    b += [T(20, 103, l1, 13.5, DIM), T(20, 122, l2, 13.5, DIM)]
    x = 20
    for t in tags:
        w = int(len(t) * 6.8) + 18
        b += [R(x, 138, w, 22, BG, 6, f'stroke="{P4}" stroke-opacity=".18"'), T(x + 9, 153, t, 11, P3, 400, MONO)]
        x += w + 6
    svg(name, 414, 172, "".join(b), label=f"{title}: {l1} {l2}")

def skills():
    b = [card(0, 0, 840, 290), heading("03", "Skills")]
    for i, (group, items) in enumerate(SKILLS.items()):
        x = 24 + i * 272
        b.append(T(x, 82, group, 15, TEXT, 700))
        cx, cy = x, 98
        for s in items:
            w = int(len(s) * 7.6) + 24
            if cx + w > x + 248:
                cx, cy = x, cy + 40
            b += [R(cx, cy, w, 30, BG, 15, f'stroke="{P4}" stroke-opacity=".22"'), T(cx + w / 2, cy + 20, s, 12.5, P3, 400, MONO, 'text-anchor="middle"')]
            cx += w + 8
    b += [R(24, 236, 792, 1, P4, extra='opacity=".14"'),
          T(24, 266, "Ryzen 7 3700X · 32 GB RAM · DT 770 · GoXLR Mini · NT1-A · FL Studio · Korg Electribe 2S", 12, MUTE, 400, MONO)]
    svg("skills", 840, 290, "".join(b), label="Skills: " + ", ".join(s for v in SKILLS.values() for s in v))

def activity(d, today):
    days = d["days"]
    total, active, best = streaks(days, today)
    b = [card(0, 0, 840, 250), heading("05", "Aktivität")]
    start = today - dt.timedelta(days=52 * 7 + (today.weekday() + 1) % 7)  # Sonntag
    top = sorted(n for n in days.values() if n) or [1]
    q = [top[int(len(top) * f)] for f in (.25, .5, .75)]
    colors = ["#171124", "#3b1d6e", "#5b2bb5", "#8b5cf6", "#c4b5fd"]
    cur = start
    while cur <= today:
        i = (cur - start).days
        n = days.get(cur.isoformat(), 0)
        lvl = 0 if not n else 1 + sum(n > t for t in q)
        b.append(R(24 + (i // 7) * 11.4, 76 + (i % 7) * 11.4, 9, 9, colors[lvl], 2))
        cur += dt.timedelta(days=1)
    for i, (v, l) in enumerate([(total, "Contributions in 12 Monaten"), (active, "aktive Tage"), (f"{best} Tage", "beste Serie")]):
        x = 24 + i * 250
        b += [T(x, 196, v, 26, TEXT, 700), T(x, 218, l, 12, DIM, 400, MONO)]
    b.append(T(816, 218, f"Stand {today:%d.%m.%Y}", 11, MUTE, 400, MONO, 'text-anchor="end"'))
    b.append(T(660, 82, "weniger", 10, MUTE, 400, MONO))
    b += [R(712 + i * 14, 73, 10, 10, c, 2) for i, c in enumerate(colors)]
    b.append(T(786, 82, "mehr", 10, MUTE, 400, MONO))
    svg("activity", 840, 250, "".join(b), label=f"{total} Contributions, {active} aktive Tage, beste Serie {best} Tage")

def button(name, label, primary=False):
    w, h = 190, 50
    fill = f'url(#g)' if primary else ELEV
    b = (f'<linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{P5}"/><stop offset="1" stop-color="{P6}"/></linearGradient>'
         + R(1, 1, w - 2, h - 2, fill, 24, f'stroke="{P4}" stroke-opacity=".4"')
         + T(w / 2, 31, label, 15, "#fff" if primary else TEXT, 700, extra='text-anchor="middle"'))
    svg(name, w, h, b, label=label)

# ---------------------------------------------------------------- Live-Daten

def fetch(url, data=None, token=None):
    headers = {"User-Agent": USER}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, json.dumps(data).encode() if data else None, headers)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

def get_days(token):
    query = "query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}"
    res = fetch("https://api.github.com/graphql", {"query": query, "variables": {"u": USER}}, token)
    weeks = res["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return {x["date"]: x["contributionCount"] for w in weeks for x in w["contributionDays"] if x["contributionCount"]}

def get_weather():
    c = fetch(f"https://api.open-meteo.com/v1/forecast?latitude={LAT}&longitude={LON}&current=temperature_2m,weather_code,is_day")["current"]
    return {"temp": c["temperature_2m"], "code": c["weather_code"], "day": c["is_day"]}

def main():
    OUT.mkdir(exist_ok=True)
    path = OUT / "data.json"
    d = json.loads(path.read_text(encoding="utf-8"))
    if "--offline" not in sys.argv:
        token = os.environ.get("GITHUB_TOKEN")
        for key, fn in [("days", lambda: get_days(token)), ("weather", get_weather)]:
            try:
                value = fn()
                if value:
                    d[key] = value
            except Exception as e:  # alter Stand bleibt stehen
                print(f"{key}: {e}")
        path.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    today = dt.datetime.now(ZoneInfo("Europe/Berlin")).date()
    hero(d, today)
    about(d)
    stats(d, today)
    now()
    for p in PROJECTS:
        project(p)
    skills()
    title_bar("h-projects", "04", "Projekte")
    activity(d, today)
    button("b-web", "Portfolio ansehen", True)
    button("b-discord", "Discord")
    button("b-linkedin", "LinkedIn")
    button("b-soundcloud", "SoundCloud")

if __name__ == "__main__":
    main()
