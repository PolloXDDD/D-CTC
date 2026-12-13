"""Create the Spanish evidence report using the archived hardware tables."""

import csv
import json
import math
import os
from datetime import datetime
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / "results"
OUT = ROOT / "output" / "pdf" / "informe-dctc.pdf"
BASE = "https://github.com/PolloXDDD/D-CTC"
TREE = BASE + "/blob/main/"
SECOND = ROOT / "series2" / "data"
JOBS = list(csv.DictReader((R / "all-jobs.csv").open()))


def result(name):
    return json.loads((SECOND / name / "analysis.json").read_text())


MEM = result("p12-first")
SPINS = result("p14-spins")
RING = result("p15-rotation")
LIGHT = result("p16-switch")
MIRROR = result("p19-mirror")
EFFECTS = list(csv.DictReader((R / "sensitivity.csv").open()))
N = {row["run"].split("-")[0]: row for row in JOBS}
STATS = {
    key: json.loads((ROOT / row["folder"] / "analysis.json").read_text())["stats"]
    for key, row in N.items()
    if (ROOT / row["folder"] / "analysis.json").is_file()
}
TEMP = json.loads((R / "p06-temporal.json").read_text())
W, H = A4
L = 44
RIGHT = W - L
D = RIGHT - L
INK = "#102B3D"
BODY = "#243F50"
MUTED = "#496171"
LINE = "#CFDCE0"
PAPER = "#FFFFFF"
TEAL = "#006E67"
ORANGE = "#A44324"
BLUE = "#335897"
MINT = "#E7F4F0"
PALE = "#F0F5F8"
SAND = "#FCF0E9"
FONTDIR = Path(os.getenv("DCTC_FONT_DIR", "/usr/share/fonts/truetype"))
for tag, file in {
    "Body": "noto/NotoSans-Regular.ttf",
    "Bold": "noto/NotoSans-Bold.ttf",
    "Serif": "noto/NotoSerif-Regular.ttf",
    "Heavy": "noto/NotoSerif-Bold.ttf",
    "Mono": "dejavu/DejaVuSansMono.ttf",
    "Math": "dejavu/DejaVuSans.ttf",
}.items():
    pdfmetrics.registerFont(TTFont(tag, str(FONTDIR / file)))


def nfmt(v, d=3):
    return f"{v:.{d}f}".replace(".", ",")


def thousands(v):
    return f"{int(v):,}".replace(",", " ")


def m(prot, stat):
    return STATS[prot][stat]["mean"]


def interval(prot, stat, precision=4):
    obj = STATS[prot][stat]
    return nfmt(obj["lo"], precision) + " a " + nfmt(obj["hi"], precision)


def score(prot, stat, precision=4):
    return nfmt(m(prot, stat), precision)


def percent(v, precision=2):
    return nfmt(100 * v, precision) + " %"


def label(k):
    return k.upper().replace("R", "r")


def width(s, font="Body", size=10):
    return pdfmetrics.stringWidth(s, font, size)


def text(x, y, s, size=10, font="Body", color=INK, align="left", url=None):
    weight = width(s, font, size)
    x -= weight * {"left": 0, "right": 1, "center": 0.5}[align]
    if x < L - 1 or x + weight > RIGHT + 1 or y > H - 12:
        raise ValueError(
            ("text outside margins", round(x, 1), round(x + weight, 1), round(y, 1), s)
        )
    chars = pdfmetrics.getFont(font).face.charToGlyph
    missing = {c for c in s if ord(c) not in chars}
    if missing:
        raise ValueError((font, "missing", missing, s))
    c.setFillColor(HexColor(color))
    c.setFont(font, size)
    c.drawString(x, H - y, s)
    if url:
        c.linkURL(
            url, (x, H - y - 3, x + weight, H - y + size), relative=0, thickness=0
        )


def paragraph(x, y, s, w=D, size=10.6, leading=16, font="Body", color=BODY, limit=785):
    lines = []
    words = s.split()
    line = ""
    for word in words:
        candidate = (line + " " + word).strip()
        if width(candidate, font, size) > w and line:
            lines.append(line)
            line = word
        else:
            line = candidate
    if line:
        lines.append(line)
    for entry in lines:
        if y > limit + 0.001:
            raise ValueError(("paragraph overflow", round(y), limit, entry))
        text(x, y, entry, size, font, color)
        y += leading
    return y


def rule(x, y, x2, y2, color=LINE, thick=0.7, dash=None):
    c.saveState()
    c.setStrokeColor(HexColor(color))
    c.setLineWidth(thick)
    if dash:
        c.setDash(dash)
    c.line(x, H - y, x2, H - y2)
    c.restoreState()


def box(x, y, w, h, color=PALE):
    c.setFillColor(HexColor(color))
    c.rect(x, H - y - h, w, h, stroke=0, fill=1)


def dot(x, y, r=3, color=TEAL, square=False):
    c.setFillColor(HexColor(color))
    c.setStrokeColor(HexColor(PAPER))
    c.setLineWidth(0.7)
    if square:
        c.rect(x - r, H - y - r, 2 * r, 2 * r, stroke=1, fill=1)
    else:
        c.circle(x, H - y, r, stroke=1, fill=1)


def start(page, category, title=None, sub=None):
    c.bookmarkPage(f"p{page}")
    c.addOutlineEntry(category.capitalize(), f"p{page}")
    text(L, 36, "D-CTC", 11, "Bold", TEAL, url=BASE)
    rule(L + 44, 26, L + 44, 38, LINE, 1)
    text(L + 55, 36, category.upper(), 8.5, "Bold", MUTED)
    text(RIGHT, 36, "13 DIC 2026", 8.5, "Bold", MUTED, "right")
    rule(L, 49, RIGHT, 49)
    rule(L, 794, RIGHT, 794)
    text(L, 812, "PolloXDDD/D-CTC", 8.4, "Bold", TEAL, url=BASE)
    text(L + 90, 812, "Pruebas de retorno temporal", 8.4, "Body", MUTED)
    text(RIGHT, 812, f"{page:02d}   /   20", 8.4, "Mono", MUTED, "right")
    if title:
        text(L, 92, title, 23, "Heavy")
    if sub:
        paragraph(L, 120, sub, size=11, leading=16.5, limit=156)


def section(y, s):
    text(L, y, s, 14, "Bold")


def link(y, title, ref, x=L, align="left"):
    text(
        x,
        y,
        title,
        9,
        "Bold",
        TEAL,
        align,
        url=ref if ref.startswith("https") else TREE + ref,
    )
    span = width(title, "Bold", 9)
    start_x = x - span if align == "right" else x
    rule(start_x, y + 3, start_x + span, y + 3, "#92BFB5", 0.6)


def note(top, height, heading, s, fill=MINT):
    box(L, top, D, height, fill)
    box(L, top, 3.5, height, TEAL if fill == MINT else ORANGE)
    text(L + 15, top + 20, heading, 10, "Bold", TEAL if fill == MINT else ORANGE)
    paragraph(L + 15, top + 38, s, D - 30, 9.8, 14.5, limit=top + height - 7)


def table(y, headers, rows, positions, rowheight=25, sz=9.5):
    box(L, y, D, rowheight, INK)
    for (x, align), title in zip(positions, headers, strict=True):
        text(x, y + rowheight * 0.67, title, 8.2, "Bold", PAPER, align)
    for j, row in enumerate(rows):
        yy = y + (j + 1) * rowheight
        if j % 2 == 0:
            box(L, yy, D, rowheight, PALE)
        for i, ((x, align), v) in enumerate(zip(positions, row, strict=True)):
            text(
                x,
                yy + rowheight * 0.67,
                v,
                sz,
                "Bold" if i == 0 else "Body",
                INK if i == 0 else BODY,
                align,
            )
        rule(L, yy + rowheight, RIGHT, yy + rowheight)
    return y + (len(rows) + 1) * rowheight


def finish():
    c.showPage()


def summary():
    start(1, "Resultados experimentales")
    text(L, 102, "¿Puede un estado cuántico", 29, "Heavy")
    text(L, 140, "volver a su propio pasado?", 29, "Heavy")
    paragraph(
        L,
        179,
        "No se demostró una curva temporal cerrada. Probamos tres procesadores de IBM, memoria clásica y canales de mensajes. También revisamos datos de espines, interferómetros y un espejo temporal. Ninguna prueba aportó evidencia de un retorno al pasado.",
        size=11.8,
        leading=18,
        limit=241,
    )
    box(L, 257, D, 73, INK)
    for i, (number, caption) in enumerate(
        (
            (len(JOBS), "trabajos físicos en IBM"),
            (sum(int(r["shots"]) for r in JOBS), "ejecuciones en IBM"),
            (sum(int(r["qpu_seconds"]) for r in JOBS), "segundos de uso de QPU"),
        )
    ):
        x = L + 16 + i * D / 3
        if i:
            rule(x - 16, 269, x - 16, 317, "#3B5665")
        text(x, 291, thousands(number), 21, "Bold", PAPER)
        text(x, 312, caption, 9, "Body", "#D1E7E6")
    section(368, "La prueba con un reto futuro")
    paragraph(
        L,
        392,
        "Primero se publicaron los bits leídos en ibm_fez. Una señal pública posterior determinó qué bits escribir en el mismo chip. La escritura se ejecutó en otro trabajo, con una nueva preparación de los qubits.",
        limit=436,
    )
    left = L + 126
    end = RIGHT - 68
    for i, (name, val) in enumerate(
        (
            ("Registro anterior", TEMP["early_matches"] / TEMP["early_bits"]),
            ("Escritura posterior", TEMP["late_write_accuracy"]),
        )
    ):
        y = 473 + i * 40
        text(L, y + 4, name, 9.5, "Bold", BODY)
        box(left, y - 6, end - left, 13, PALE)
        box(left, y - 6, (end - left) * val, 13, TEAL if i == 0 else BLUE)
        text(RIGHT, y + 4, percent(val), 11, "Bold", INK, "right")
    rule((left + end) / 2, 455, (left + end) / 2, 528, INK, 1, [3, 2])
    text((left + end) / 2, 542, "50 % por azar", 8.7, "Bold", MUTED, "center")
    text(end, 542, "100 %", 8.7, "Body", MUTED, "center")
    text(left, 542, "0 %", 8.7, "Body", MUTED, "center")
    paragraph(
        L,
        575,
        "Las lecturas anteriores coincidieron con el reto en 8 211 de 16 384 comparaciones. Al tener en cuenta los 256 bits del reto, supuestos independientes y equiprobables, el valor p exacto fue 0,796. El resultado es compatible con el azar.",
        size=10.3,
        leading=15,
        limit=626,
    )
    note(
        645,
        90,
        "Qué se pudo comprobar",
        "Los resultados ponen a prueba mecanismos concretos. No se identificó un trayecto físico que lleve la salida a un evento anterior. El acceso de IBM permitió programar las interacciones y medir sus efectos, sin ofrecer ese trayecto.",
    )
    link(767, "Resultados completos", "README.es.md")
    link(767, "Datos públicos", BASE + "/tree/main/results", RIGHT, "right")
    finish()


def equation_page():
    start(
        2,
        "Condición física",
        "Qué tendría que ocurrir",
        "Deutsch separa un sistema ordinario R, preparado en el estado ρ, de un registro C que regresaría en el estado τ. Después de la interacción U, el estado reducido de C tendría que coincidir con el que entró.",
    )
    box(L, 178, D, 58, PALE)
    lhs, rhs = "τ = Tr", "[ U (ρ ⊗ τ) U† ]"
    eq_left = L + (D - width(lhs, "Math", 18) - width(rhs, "Math", 18) - 15) / 2
    subscript = eq_left + width(lhs, "Math", 18)
    text(eq_left, 213, lhs, 18, "Math")
    text(subscript + 1, 218, "R", 10, "Math")
    text(subscript + 15, 213, rhs, 18, "Math")
    for y, t in ((282, "R"), (322, "C")):
        text(L + 15, y + 4, t, 12, "Bold", INK)
        rule(L + 40, y, L + 216, y, BLUE, 1.8)
        rule(L + 289, y, RIGHT - 40, y, BLUE, 1.8)
        for xx in (L + 213, RIGHT - 40):
            rule(xx - 6, y - 4, xx, y, BLUE, 1.7)
            rule(xx - 6, y + 4, xx, y, BLUE, 1.7)
    box(L + 216, 260, 73, 84, INK)
    text(L + 252.5, 308, "U", 18, "Heavy", PAPER, "center")
    text(L + 96, 272, "Entrada", 9, "Body", MUTED)
    text(L + 96, 312, "Estado de C", 9, "Body", MUTED)
    text(L + 326, 272, "Registro observado", 9, "Body", MUTED)
    text(L + 326, 312, "Salida de C", 9, "Body", MUTED)
    a, b = L + 71, RIGHT - 71
    for x in (a, b):
        rule(x, 322, x, 363, ORANGE, 1.4, [4, 3])
    rule(a, 363, b, 363, ORANGE, 1.4, [4, 3])
    rule(a - 4, 329, a, 322, ORANGE, 1.5)
    rule(a + 4, 329, a, 322, ORANGE, 1.5)
    text(
        L + D / 2,
        383,
        "Retorno físico hipotético. No se observó este enlace.",
        9,
        "Bold",
        ORANGE,
        "center",
    )
    section(424, "La igualdad de estados no basta")
    paragraph(
        L,
        448,
        "Una evolución ordinaria también puede conservar una distribución. En P02, para una fuente con probabilidad 1/4, las poblaciones observadas fueron 0,4969 y 0,4875. Al cambiar la preparación, la curva dejó de seguir la predicción del retorno.",
        limit=494,
    )
    table(
        514,
        ["Prueba", "Medición", "Ordinario", "Retorno ideal"],
        [
            ("P01   Asociación con la escritura", score("p01", "A_vs_w", 5), "0", "1"),
            ("P02   Curvatura de la respuesta", score("p02", "D_A", 5), "0", "0,30"),
            (
                "P03   Acierto al distinguir estados",
                percent(m("p03", "accuracy_Z")),
                "50 %",
                "100 %",
            ),
        ],
        [
            (L + 9, "left"),
            (L + 311, "right"),
            (L + 401, "right"),
            (RIGHT - 10, "right"),
        ],
        26,
    )
    paragraph(
        L,
        652,
        "En P01 el registro inicial coincidió el 99,43 % de las veces con su preparación y el 49,997 % con el valor posterior. En P03, la medición de referencia acertó el 85,12 %, cerca del óptimo teórico del 85,36 %.",
        limit=710,
    )
    text(
        L,
        735,
        "Los protocolos definen cada contraste y sus condiciones de validez.",
        9.4,
        "Body",
        MUTED,
    )
    link(767, "Derivaciones y contraejemplos", "theory/boundaries.md")
    link(767, "Referencias", "theory/sources.md", RIGHT, "right")
    finish()


def parity_page():
    start(
        3,
        "P05 y P05r   /   dos procesadores",
        "Una curva para distinguir modelos",
        "Se varió la preparación de un par de qubits, desde estados producto hasta un par entrelazado. Solo uno interactuó con C. Dos puertas CNOT calcularon la paridad. C quedó sin medir.",
    )
    text(L, 188, "Probabilidad de obtener 1 en la salida de paridad", 11, "Bold")
    left = L + 36
    right = RIGHT - 16

    def px(p):
        return left + (right - left) * p

    def py(v):
        return 421 - 337 * v

    for q in (0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6):
        y = py(q)
        text(left - 10, y + 3, nfmt(q, 1), 8.3, "Body", MUTED, "right")
        rule(left, y, right, y)
    for k, txt in enumerate(("0", "1/4", "1/2", "3/4", "1")):
        x = px(k / 4)
        text(x, 438, txt, 9, "Bold", BODY, "center")
    rule(left, py(0.5), right, py(0.5), INK, 1.2, [3, 3])
    path = c.beginPath()
    path.moveTo(left, H - py(0))
    path.curveTo(px(1 / 3), H - py(2 / 3), px(2 / 3), H - py(2 / 3), right, H - py(0))
    c.setStrokeColor(HexColor(ORANGE))
    c.setLineWidth(1.8)
    c.drawPath(path, fill=0, stroke=1)
    for key, move, colour in (("p05", -3.4, TEAL), ("p05r", 3.4, BLUE)):
        for k in range(5):
            st = STATS[key][f"Y_{k}"]
            x = px(k / 4) + move
            rule(x, py(st["lo"]), x, py(st["hi"]), colour, 1.1)
            for e in ("lo", "hi"):
                rule(x - 2.2, py(st[e]), x + 2.2, py(st[e]), colour, 1)
            dot(x, py(st["mean"]), 3.3, colour, key == "p05r")
    text(
        (left + right) / 2,
        457,
        "Probabilidad p en la fuente",
        9,
        "Body",
        MUTED,
        "center",
    )
    for delta, col, txt, typ in (
        (0, TEAL, "ibm_fez", 0),
        (99, BLUE, "ibm_kingston", 1),
        (229, INK, "Ordinario", 2),
        (344, ORANGE, "Retorno ideal", 3),
    ):
        x = L + 9 + delta
        if typ < 2:
            dot(x, 480, 3.3, col, typ == 1)
        else:
            rule(x - 6, 480, x + 7, 480, col, 1.5, [3, 2] if typ == 2 else None)
        text(x + 13, 483, txt, 9, "Body", BODY)
    paragraph(
        L,
        507,
        "Las barras verticales son intervalos del 99 % por bloques. Los puntos se separaron levemente en horizontal para que se vean las dos mediciones de cada valor de p.",
        size=9,
        leading=13,
        color=MUTED,
        limit=524,
    )
    section(563, "La prueba está en los extremos")
    paragraph(
        L,
        586,
        "En el centro ambos modelos predicen 0,5. En los extremos, el retorno ideal baja a cero. Se midió la altura del centro sobre la media de los extremos. Debía valer 0,5 con retorno y cero con las operaciones ordinarias.",
        limit=630,
    )
    table(
        648,
        ["Procesador", "Altura medida", "Intervalo del 99 %"],
        [
            ("ibm_fez", score("p05", "H"), interval("p05", "H")),
            ("ibm_kingston", score("p05r", "H"), interval("p05r", "H")),
        ],
        [(L + 9, "left"), (L + 286, "right"), (RIGHT - 10, "right")],
        24,
    )
    text(
        L,
        742,
        "Dos copias ordinarias de la entrada podrían producir la misma curva que el retorno ideal.",
        9.3,
        "Body",
        BODY,
    )
    link(767, "Prueba con una sola copia", "protocols/05-parity.md")
    link(767, "Datos y controles", "reports/05-parity.md", RIGHT, "right")
    finish()


def temporal_page():
    start(
        4,
        "P06 y P08   /   orden temporal",
        "El momento de la elección",
        "En P06 se fijó por adelantado una regla para elegir el primer pulso de la red drand que se publicara al menos 90 segundos después del registro en GitHub. La regla dejó una única ronda admisible.",
    )
    text(L, 185, "Cronología del 13 de diciembre de 2026 en UTC", 11, "Bold")
    sequence = [
        (
            "03:20:17,078",
            "Terminó la ventana de las lecturas iniciales.",
            "results/p06-early/timing.json",
        ),
        (
            "03:20:45",
            "GitHub registró la publicación de los 16 384 bits.",
            BASE + "/commit/063e25f3a6032fc3ddda25e75ecde092398c6aa1",
        ),
        (
            "03:22:30",
            "Llegó la hora fijada para la ronda 6723371.",
            "results/p06-challenge.json",
        ),
        (
            "03:22:44,439",
            "IBM recibió el segundo trabajo después de verificarse la firma.",
            "results/p06-late/audit.json",
        ),
        (
            "03:22:49,290",
            "Comenzó la ventana de escritura del reto.",
            "results/p06-late/timing.json",
        ),
    ]
    rule(L + 103, 213, L + 103, 349, LINE, 1.8)
    for i, (stamp, s, url) in enumerate(sequence):
        y = 217 + i * 33
        text(L, y, stamp, 10, "Mono", INK)
        dot(L + 103, y - 4, 4.3, TEAL if i < 2 else ORANGE if i == 2 else BLUE)
        text(
            L + 120,
            y,
            s,
            10,
            "Body",
            BODY,
            url=url if url.startswith("https") else TREE + url,
        )
    note(
        372,
        92,
        "Por qué hay 256 elecciones y 16 384 comparaciones",
        "Cada bit del reto se comparó con 64 lecturas anteriores de la misma posición. La prueba exacta mantuvo fijas esas lecturas y contó todas las asignaciones posibles de signos. No necesitó suponer que las lecturas de una posición fueran independientes.",
    )
    section(505, "La segunda prueba usó un solo circuito")
    paragraph(
        L,
        529,
        "En P08 la elección se hizo dentro de un circuito. Tras la lectura inicial, dos qubits generaron bits aleatorios. En un grupo se usó el bit de la fuente variable y en el otro se usó una referencia. La tabla mide la diferencia entre grupos al variar la fuente.",
        limit=581,
    )
    table(
        598,
        ["Efecto de cambiar la fuente", "Medición", "Intervalo del 99 %"],
        [
            ("Registro inicial", score("p08", "delta_A"), interval("p08", "delta_A")),
            ("Registro final", score("p08", "delta_F"), interval("p08", "delta_F")),
        ],
        [(L + 9, "left"), (L + 288, "right"), (RIGHT - 10, "right")],
        24,
    )
    paragraph(
        L,
        702,
        "Con retorno ideal se esperaba 0,5 en ambos registros. P08 no permitió certificar el primer bit fuera del equipo antes de la elección. En P06 se publicó, pero no se conservó la continuidad cuántica.",
        size=10,
        leading=14,
        limit=739,
    )
    link(768, "Elección externa", "reports/06-temporal.md")
    link(768, "Elección en el chip", "reports/08-late-coin.md", RIGHT, "right")
    finish()


def controls():
    start(
        5,
        "P04, P07 y P10   /   calibración",
        "Qué revelan los controles",
        "Un resultado cercano a cero sería difícil de interpretar si las operaciones físicas hubieran fallado. Las pruebas de control midieron qué se podía transmitir y qué parte de la señal se perdía.",
    )
    section(188, "La teletransportación y los dos bits de Bell")
    paragraph(
        L,
        212,
        "En P07 se probaron seis estados de entrada. El receptor usó dos bits de una medición de Bell para corregir el estado. En otro grupo se omitió la corrección física. Se conservó cada lectura para calcular la tasa de aciertos de tres maneras.",
        limit=257,
    )
    left = L + 212
    right = RIGHT - 61
    for i, (name, key) in enumerate(
        (
            ("Con corrección física", "physical"),
            ("Sin corrección", "uncorrected"),
            ("Mismos datos, tras decodificarlos", "decoded"),
        )
    ):
        y = 288 + i * 31
        text(L, y + 3, name, 9.4, "Bold", BODY)
        box(left, y - 6, right - left, 13, PALE)
        box(left, y - 6, (right - left) * m("p07", key), 13, (TEAL, MUTED, BLUE)[i])
        text(RIGHT, y + 4, percent(m("p07", key)), 10, "Bold", INK, "right")
    paragraph(
        L,
        382,
        "El porcentaje de aciertos subió al interpretar los dos bits de Bell. Las lecturas originales de las dos últimas filas son idénticas. En la prueba con pérdidas, el efecto medido sobre el registro inicial fue 0,00049 frente al 0,26667 esperado con retorno.",
        size=10.2,
        leading=15,
        limit=428,
    )
    section(465, "Un medidor antes y después de la rotación")
    paragraph(
        L,
        488,
        "P10 usó un medidor de intensidad variable. El modelo incluye la perturbación que produce el propio medidor. La tabla muestra la señal en el eje X al cambiar el orden de las operaciones.",
        size=10.2,
        leading=15,
        limit=522,
    )
    rows = []
    for k in (1, 3, 6):
        a = k * math.pi / 12
        predicted = 0.75 * math.sin(a) / (1 + 0.125 * math.cos(a))
        rows.append(
            (
                str(k * 15) + "°",
                score("p10", f"arm0_X_{k}"),
                nfmt(predicted, 4),
                score("p10", f"arm1_X_{k}"),
                nfmt(0.75 * math.sin(a), 4),
            )
        )
    table(
        540,
        ["Ángulo", "Antes", "Retorno, antes", "Después", "Ordinario, después"],
        rows,
        [
            (L + 9, "left"),
            (L + 124, "right"),
            (L + 246, "right"),
            (L + 350, "right"),
            (RIGHT - 10, "right"),
        ],
        23,
    )
    note(
        656,
        85,
        "Una pérdida que sí se pudo medir",
        "En P04, al añadir 16,384 microsegundos de espera, la población excitada de la fuente bajó 6,58 puntos porcentuales. La caída es compatible con la relajación ordinaria. No se pudo atribuir la pérdida inicial a una causa única.",
    )
    link(768, "Tiempo de espera", "reports/04-loss.md")
    link(768, "Teletransportación", "reports/07-teleport.md", L + 185)
    link(768, "Medidor y perturbación", "reports/10-probe.md", RIGHT, "right")
    finish()


def whisker(st, axis, y, colour, square=False):
    a, b = axis(st["lo"]), axis(st["hi"])
    rule(a, y, b, y, colour, 1.5)
    for x in (a, b):
        rule(x, y - 4, x, y + 4, colour, 1.2)
    dot(axis(st["mean"]), y, 4.2, colour, square)


def repeat():
    start(
        6,
        "P09 y P11   /   comprobación en dos procesadores",
        "Una desviación que no se repitió",
        "P09 guardó una etiqueta en una memoria antes de intercambiar excitaciones con otra fuente. Se midió si la memoria anticipaba el bit de esa fuente. La concordancia es el doble de la tasa de aciertos menos uno.",
    )
    text(L, 187, "Concordancia de la memoria con un intercambio de 11,25°", 11, "Bold")
    text(
        L,
        207,
        "Cada línea muestra el intervalo del 99 % calculado por bloques.",
        9.2,
        "Body",
        MUTED,
    )
    x0 = L + 172
    x1 = RIGHT - 67

    def axis(val):
        return x0 + (val + 0.04) * (x1 - x0) / 0.14

    for v in (-0.04, -0.02, 0, 0.02, 0.04, 0.06, 0.08, 0.1):
        x = axis(v)
        rule(
            x,
            227,
            x,
            362,
            INK if v == 0 else LINE,
            0.95 if v == 0 else 0.6,
            [3, 2] if v == 0 else None,
        )
        text(x, 379, nfmt(v, 2) if v else "0", 8.4, "Body", MUTED, "center")
    for i, (k, name, device) in enumerate(
        (
            ("p09", "P09   Análisis exploratorio", "ibm_fez"),
            ("p11", "P11   Repetición", "ibm_fez"),
            ("p11r", "P11r   Segundo equipo", "ibm_kingston"),
        )
    ):
        y = 247 + i * 47
        text(L, y, name, 9.3, "Bold")
        text(L, y + 13, device, 8.6, "Body", MUTED)
        colour = (ORANGE, TEAL, BLUE)[i]
        whisker(STATS[k]["A_1"], axis, y, colour, i == 2)
        text(RIGHT, y + 3, score(k, "A_1", 5), 10, "Bold", colour, "right")
    paragraph(
        L,
        412,
        "Se eligió el mayor valor positivo después de mirar cinco ángulos. Su valor p bilateral fue 0,02254. Tras ajustar por los cinco ángulos con el método de Bonferroni, subió a 0,1127. El contraste principal de P09, que promedia los cuatro ángulos positivos, dio 0,00599.",
        size=10.3,
        leading=15.5,
        limit=469,
    )
    section(502, "¿Se produjo el intercambio físico?")
    paragraph(
        L,
        526,
        "Las repeticiones compararon el ángulo elegido con un ángulo nulo. Si la operación funcionaba, el doble de la tasa de cambios del bit de la fuente debía aumentar en 0,03806. Se midió ese cambio en los dos procesadores.",
        size=10.3,
        leading=15.5,
        limit=570,
    )
    table(
        589,
        ["Procesador", "Cambio medido", "Intervalo del 99 %"],
        [
            (
                N[k]["backend"],
                score(k, "Q_difference", 5),
                interval(k, "Q_difference", 5),
            )
            for k in ("p11", "p11r")
        ],
        [(L + 9, "left"), (L + 276, "right"), (RIGHT - 10, "right")],
        24,
    )
    paragraph(
        L,
        692,
        "Las dos repeticiones aportaron 81 920 ejecuciones nuevas. El criterio fijado exigía que los dos límites inferiores de la concordancia fueran positivos. Ninguno lo fue. Los equipos compartían proveedor y software.",
        size=10.2,
        leading=15,
        limit=737,
    )
    link(768, "Barrido de intercambio", "reports/09-exchange.md")
    link(768, "Criterio de repetición", "protocols/11-repeat.md", L + 187)
    link(768, "Resultados nuevos", "reports/11-repeat.md", RIGHT, "right")
    finish()


def family_page():
    start(
        7,
        "Primera serie   /   análisis posterior",
        "Las pruebas de la primera serie",
        "Para comparar magnitudes distintas, se situó en 0 la predicción del circuito ordinario y en 1 la del retorno ideal de cada prueba. El gráfico amplía la región cercana a cero. Las dos columnas de la derecha conservan las unidades originales.",
    )
    rows = [r for r in EFFECTS if r["family_low"]]
    names = {
        "p01": "SWAP",
        "p02": "Curvatura",
        "p03": "Distinción",
        "p05": "Paridad",
        "p05r": "Paridad",
        "p07": "Teletransporte",
        "p08": "Fuente tardía",
        "p09": "Memoria",
        "p10": "Medidor",
        "p11": "Repetición",
        "p11r": "Repetición",
    }
    start_x = L + 143
    end_x = RIGHT - 149

    def axis(v):
        return start_x + (end_x - start_x) * (v + 0.15) / 0.3

    box(L, 182, D, 26, INK)
    text(L + 9, 199, "Prueba", 8.8, "Bold", PAPER)
    text(axis(0), 199, "Señal normalizada", 8.8, "Bold", PAPER, "center")
    text(RIGHT - 82, 199, "Medición", 8.8, "Bold", PAPER, "right")
    text(RIGHT - 9, 199, "Retorno", 8.8, "Bold", PAPER, "right")
    for i in range(0, len(rows), 2):
        box(L, 208 + 24 * i, D, 24, PALE)
    for v in (-0.15, -0.1, -0.05, 0, 0.05, 0.1, 0.15):
        x = axis(v)
        rule(
            x,
            208,
            x,
            472,
            INK if not v else LINE,
            0.95 if not v else 0.5,
            [2, 2] if not v else None,
        )
        text(x, 488, nfmt(v, 2) if v else "0", 8, "Body", MUTED, "center")
    for i, row in enumerate(rows):
        protocol = row["run"].split("-")[0]
        y = 220 + 24 * i
        text(L + 9, y + 3.5, label(protocol), 9, "Bold")
        text(L + 42, y + 3.5, names[protocol], 9, "Body", BODY)
        obj = {
            "lo": float(row["family_low"]),
            "hi": float(row["family_high"]),
            "mean": float(row["normalized"]),
        }
        whisker(obj, axis, y, TEAL)
        text(
            RIGHT - 82,
            y + 3.5,
            nfmt(float(row["measured"]), 5),
            9,
            "Body",
            BODY,
            "right",
        )
        text(
            RIGHT - 9,
            y + 3.5,
            nfmt(float(row["full_return"]), 5),
            9,
            "Body",
            BODY,
            "right",
        )
    paragraph(
        L,
        515,
        "Los once intervalos incluyen 0. El mayor límite superior fue 0,1208. Este valor depende de las hipótesis elegidas y de los supuestos estadísticos. No mide una fracción universal de retorno ni la probabilidad de que exista una curva temporal.",
        size=10.1,
        leading=15,
        limit=563,
    )
    paragraph(
        L,
        580,
        "Se usaron intervalos t de Student por bloques, con ajuste de Bonferroni para una cobertura conjunta nominal del 99 %. P04 fue un diagnóstico y P06 tuvo su propia prueba exacta. Los bloques de cada trabajo comparten una sola ventana de ejecución y pueden compartir sesgos.",
        size=9.8,
        leading=14.5,
        limit=639,
    )
    note(
        654,
        90,
        "La prueba física pendiente",
        "Haría falta registrar un resultado antes de una elección externa, mantener la continuidad del sistema y poder interrumpir el supuesto trayecto de retorno. Una señal reproducible exigiría además verificar la trayectoria física y excluir filtraciones de información.",
        SAND,
    )
    link(768, "Tabla completa", "results/sensitivity.csv")
    link(768, "Análisis estadístico", "dctc/sensitivity.py", L + 185)
    link(768, "Próximo experimento", "theory/next-experiment.md", RIGHT, "right")
    finish()


def memory_page():
    start(
        8,
        "P12   /   prueba sin ordenador cuántico",
        "Una memoria ante un reto futuro",
        "Un proceso mantuvo abierta una misma zona de memoria durante 17 minutos y 43 segundos. Antes de tomar ninguna decisión externa, se publicaron los 8 192 valores leídos y los tiempos utilizados para prepararlos.",
    )
    section(194, "Qué posición se escribió")
    paragraph(
        L,
        219,
        "En cada par, dos bits de un pulso público eligieron la posición que se iba a escribir y su nuevo valor. La otra posición quedó intacta. Se verificaron las firmas y la secuencia de los 32 pulsos de drand antes de escribir.",
        limit=260,
    )
    pts = [
        ("07:50:13", "Publicación inicial"),
        ("07:52:00", "Primer pulso"),
        ("08:07:30", "Último pulso"),
        ("08:07:48,954", "Escritura"),
    ]
    x0 = L + 48
    span = D - 96
    rule(x0, 305, x0 + span, 305, LINE, 2)
    for j, (time_string, name) in enumerate(pts):
        x = x0 + span * j / 3
        dot(x, 305, 4.5, TEAL if j == 0 else ORANGE if j < 3 else BLUE)
        text(x, 291, time_string, 9.3, "Mono", INK, "center")
        text(x, 325, name, 8.7, "Bold", BODY, "center")
    text(
        L + D / 2,
        347,
        "13 de diciembre de 2026 en UTC. Los intervalos del diagrama no están a escala.",
        8.8,
        "Body",
        MUTED,
        "center",
    )
    section(390, "¿Estaba ya escrito el valor futuro?")
    n = MEM["pairs"]
    table(
        414,
        ["Comparación", "Coincidencias", "Porcentaje"],
        [
            (name, thousands(MEM[k]) + " de " + thousands(n), percent(MEM[k] / n))
            for name, k in [
                ("Lectura previa en la posición elegida", "early_selected_matches"),
                ("Lectura previa en la posición de control", "early_untouched_matches"),
                ("Valor recuperado tras la escritura", "writes_correct"),
                ("Conservación de la posición de control", "untouched_stable"),
            ]
        ],
        [(L + 9, "left"), (L + 378, "right"), (RIGHT - 10, "right")],
        24,
    )
    paragraph(
        L,
        568,
        "La diferencia fue de -1,25 puntos porcentuales. Se conservaron todos los pares, aunque solo 1 445 tenían valores distintos al principio. Con bits externos independientes y equiprobables, el valor p bilateral fue 0,188. Otra prueba que permite dependencia dentro de cada pulso dio 0,202.",
        size=10.4,
        leading=15.3,
        limit=630,
    )
    note(
        652,
        90,
        "Qué clase de continuidad se comprobó",
        "Las 8 192 posiciones mantuvieron sus valores hasta la intervención. La memoria virtual continuó en el mismo proceso. El sistema operativo podía cambiar las celdas físicas subyacentes. La prueba no certifica la continuidad de un portador cuántico.",
    )
    link(
        768,
        "Registro previo",
        BASE + "/commit/f14d01fab580879e7e2d84dfaa383f0c84ae0dd2",
    )
    link(768, "Pulsos firmados", "series2/data/p12-first/pulses.json", L + 198)
    link(768, "Resultados y método", "series2/reports/12-memory.md", RIGHT, "right")
    finish()


def probe_page():
    start(
        9,
        "P13 y P13r   /   medición en tres ejes",
        "Dos sondas y una misma interacción",
        "La primera sonda recoge información sobre el estado de entrada. La segunda recoge información sobre la salida. Ambas se leen después de terminar la interacción, sin medir directamente el portador en la prueba principal.",
    )
    box(L, 182, D, 138, PALE)
    line_y = 232
    rule(L + 25, line_y, RIGHT - 24, line_y, BLUE, 1.8)
    for x in (L + 125, L + 378):
        rule(x, 245, x, 282, TEAL, 1.5)
        rule(x - 4, 276, x, 282, TEAL, 1.5)
        rule(x + 4, 276, x, 282, TEAL, 1.5)
        box(x - 43, 214, 86, 36, INK)
        text(x, 236, "Divisor", 10.5, "Bold", PAPER, "center")
    text(L + 125, 300, "Sonda inicial E", 9.2, "Bold", TEAL, "center")
    text(L + 378, 300, "Sonda final F", 9.2, "Bold", TEAL, "center")
    box(L + D / 2 - 43, 214, 86, 36, BLUE)
    text(L + D / 2, 236, "Rotación", 10.5, "Bold", PAPER, "center")
    text(L + 23, 218, "Entrada", 9, "Body", MUTED)
    text(RIGHT - 22, 218, "Salida", 9, "Body", MUTED, "right")
    rule(RIGHT - 30, 228, RIGHT - 24, 232, BLUE, 1.5)
    rule(RIGHT - 30, 236, RIGHT - 24, 232, BLUE, 1.5)
    section(364, "Una condición necesaria")
    paragraph(
        L,
        389,
        "Cada divisor reparte una excitación entre dos qubits. Sus salidas tienen el mismo estado reducido, aunque no conservan íntegro el estado de entrada. Si el portador regresara, E tendría que coincidir con el resultado de aplicar a F la transformación del divisor. El contraste W sería cero.",
        size=10.4,
        leading=15.5,
        limit=451,
    )
    table(
        466,
        ["Contraste", "ibm_kingston", "ibm_fez", "Ordinario", "Cierre"],
        [
            (name, score("p13", key, 5), score("p13r", key, 5), nfmt(pred, 2), "0")
            for name, key, pred in [
                ("Eje X con signo", "signed_R_X", 0),
                ("Eje Y con signo", "signed_R_Y", -0.25),
                ("Eje Z", "signed_R_Z", -0.25),
                ("W, suma de Y y Z", "W", -0.5),
            ]
        ],
        [
            (L + 9, "left"),
            (L + 226, "right"),
            (L + 314, "right"),
            (L + 423, "right"),
            (RIGHT - 10, "right"),
        ],
        23,
    )
    paragraph(
        L,
        613,
        "Los intervalos del 99 % para W fueron de -0,5870 a -0,4129 en ibm_kingston y de -0,5170 a -0,4313 en ibm_fez. Ambos excluyen cero. El eje X por sí solo no habría separado las dos predicciones.",
        size=10.3,
        leading=15,
        limit=650,
    )
    note(
        668,
        77,
        "Alcance de la medición",
        "Las sondas superaron los controles. El argumento requiere que conserven su respuesta en el circuito completo. Una desviación sistemática común puede escapar a los intervalos por bloques.",
    )
    link(768, "Ecuación de las sondas", "series2/protocols/13-split.md")
    link(768, "Ambos procesadores", "series2/reports/13-split.md", RIGHT, "right")
    finish()


def external_page():
    start(
        10,
        "P14 y P16   /   datos de otros laboratorios",
        "Entrelazamiento y orden cuántico",
        "Se volvieron a analizar dos experimentos con espines de Delft y un experimento óptico con fotones. Los equipos originales hicieron las mediciones. Este estudio reconstruyó los recuentos y puso a prueba qué información se podía extraer.",
    )
    section(193, "¿Se puede leer a distancia una elección?")
    paragraph(
        L,
        216,
        "En Delft, dos estaciones separadas 1,3 kilómetros midieron espines. Al comparar ambos registros se ganaron 433 de 545 rondas del juego de Bell. Para enviar un bit haría falta recuperar la elección remota con la información disponible en una sola estación.",
        limit=269,
    )
    paragraph(
        L,
        298,
        "Se fijó una regla de lectura con el primer experimento. Se evaluó esa misma regla en las 300 rondas del segundo, sin reajustarla.",
        limit=334,
    )
    rows = []
    for direction, k in (("De A hacia B", "A_to_B"), ("De B hacia A", "B_to_A")):
        v = SPINS[k]
        rows.append(
            (
                direction,
                str(v["test_correct"]) + " de 300",
                nfmt(v["test_null_mean"], 2),
                nfmt(v["one_sided_p"], 4),
            )
        )
    table(
        349,
        ["Dirección", "Aciertos", "Media por azar", "Valor p unilateral"],
        rows,
        [
            (L + 9, "left"),
            (L + 208, "right"),
            (L + 351, "right"),
            (RIGHT - 10, "right"),
        ],
        24,
    )
    paragraph(
        L,
        447,
        "La media nula considera las frecuencias observadas por grupo. Ninguno de los dos receptores superó el umbral fijado. Es una comprobación retrospectiva de estas dos reglas.",
        size=10.1,
        leading=14.6,
        limit=489,
    )
    section(525, "Dos órdenes de paso en un mismo interferómetro")
    paragraph(
        L,
        549,
        "Un fotón pudo recorrer los elementos ópticos en una superposición de dos órdenes. La señal en las salidas permitió distinguir pares de operaciones que conmutan de pares que anticonmutan. Se revisaron 52 pares en seis sesiones.",
        size=10.2,
        leading=15,
        limit=600,
    )
    text(L, 644, percent(LIGHT["per_run_mean"], 3), 25, "Heavy", TEAL)
    paragraph(
        L + 146,
        627,
        "Acierto medio entre las coincidencias registradas tras calibrar los dos puertos por sesión. El promedio y los extremos coinciden con el artículo a la precisión publicada.",
        w=D - 146,
        size=9.7,
        leading=14.2,
        limit=671,
    )
    paragraph(
        L,
        700,
        "La tabla óptica contiene conteos integrados en los detectores finales. No permite medir si un mensaje llegó antes de que se preparase el fotón.",
        size=10.2,
        leading=15,
        limit=739,
    )
    link(768, "Espines y datos de Delft", "series2/reports/14-spins.md")
    link(
        768,
        "Interruptor cuántico y datos ópticos",
        "series2/reports/16-switch.md",
        RIGHT,
        "right",
    )
    finish()


def rotation_page():
    start(
        11,
        "P15   /   rotación y tiempo de vuelo",
        "Volver al mismo lugar",
        "En un anillo que gira, dos señales pueden necesitar tiempos distintos para dar una vuelta en sentidos opuestos. La pregunta es si la más rápida puede llegar antes de que se emita.",
    )
    section(182, "Lo que midió un láser de anillo")
    paragraph(
        L,
        205,
        "Schreiber y sus colaboradores publicaron 1 064 observaciones. El gráfico muestra la frecuencia de batido medida entre los dos sentidos de propagación, restando la referencia de 460,868544 Hz.",
        limit=248,
    )
    rows = (SECOND / "p15-rotation" / "Measurement_Model.txt").read_text().splitlines()
    entries = [tuple(map(float, r.split())) for r in rows[1:]]
    x0 = L + 50
    x1 = RIGHT - 14

    def plot_x(value):
        return x0 + (value - entries[0][0]) / (entries[-1][0] - entries[0][0]) * (
            x1 - x0
        )

    def plot_y(value):
        return 325 - 270000 * value

    for val in (-300, -200, -100, 0, 100, 200):
        y = plot_y(val * 1e-6)
        rule(x0, y, x1, y, MUTED if val == 0 else LINE, 0.75)
        text(x0 - 10, y + 3, str(val), 8.3, "Body", MUTED, "right")
    path = c.beginPath()
    for i, (t, v, _) in enumerate(entries):
        fn = path.lineTo if i else path.moveTo
        fn(plot_x(t), H - plot_y(v))
    c.setLineWidth(1.15)
    c.setStrokeColor(HexColor(TEAL))
    c.drawPath(path, stroke=1, fill=0)
    text(L, 255, "Desviación de frecuencia en microhercios", 9.1, "Bold", MUTED)
    for day in (0, 30, 60, 90, 120):
        text(plot_x(entries[0][0] + day), 429, str(day), 8.3, "Body", MUTED, "center")
    text(
        (x0 + x1) / 2,
        449,
        "Días desde el comienzo de la serie",
        9,
        "Body",
        MUTED,
        "center",
    )
    section(492, "Cálculo separado para el ecuador terrestre")
    paragraph(
        L,
        515,
        "Se usaron 134 observaciones diarias de rotación del IERS y una guía ideal de luz en el vacío, a escala del ecuador. Los tiempos de vuelo son predicciones del modelo geométrico. No se construyó esa guía.",
        size=10.3,
        leading=15,
        limit=564,
    )
    geo = RING["analytic_equatorial_estimate"]
    table(
        578,
        ["Vuelta más corta", "Vuelta más larga", "Diferencia"],
        [
            (
                nfmt(1000 * geo["shorter_seconds"][0], 6) + " ms",
                nfmt(1000 * geo["longer_seconds"][0], 6) + " ms",
                nfmt(geo["difference_ns"][0], 2) + " ns",
            )
        ],
        [(L + 9, "left"), (L + D / 2, "center"), (RIGHT - 10, "right")],
        24,
    )
    note(
        650,
        89,
        "Una diferencia de tiempos no invierte su orden",
        "Las dos llegadas son posteriores a la emisión. Una fase periódica o un máximo de intensidad adelantado no indican cuándo llegó información nueva. Haría falta registrar el primer mensaje imprevisible que se pudiera decodificar.",
        SAND,
    )
    link(768, "Artículo y cálculo", "series2/reports/15-rotation.md")
    link(
        768,
        "Datos del láser",
        "https://doi.org/10.6084/m9.figshare.23684520.v1",
        L + 205,
    )
    link(
        768, "Datos de rotación", "series2/data/p15-rotation/earth.csv", RIGHT, "right"
    )
    finish()


def cycle_page():
    start(
        12,
        "P17   /   circuito de tres estaciones",
        "Una ruta que regresa al mismo qubit",
        "Construimos una red con seis qubits en ibm_kingston. Ocho intercambios devolvieron cada señal a su posición física original al final del circuito. La prueba buscaba saber si la salida también condicionaba la entrada.",
    )
    section(190, "El reto de acertar tres bits a la vez")
    paragraph(
        L,
        214,
        "Cada estación combinó un bit de entrada con su elección local. Una regla enlazó la salida de cada estación con las otras dos. En seis configuraciones había una única distribución compatible con el cierre. Se registró si las tres entradas coincidían con ella.",
        size=10.35,
        leading=15.5,
        limit=265,
    )
    text(L, 301, "Las seis configuraciones con solución única", 10, "Bold", MUTED)
    left = L + 135
    end = RIGHT - 65
    for i, (name, v, col) in enumerate(
        [
            ("Cierre ideal", 1, ORANGE),
            ("Evolución ordinaria", 0.125, BLUE),
            ("Medido en el chip", m("p17", "promised"), TEAL),
        ]
    ):
        y = 333 + i * 34
        text(L, y + 3.5, name, 9.2, "Bold", BODY)
        box(left, y - 6, end - left, 12, PALE)
        box(left, y - 6, (end - left) * v, 12, col)
        text(RIGHT, y + 3.5, percent(v), 10, "Bold", col, "right")
    paragraph(
        L,
        437,
        "Hubo 2 406 aciertos en 18 432 intentos. El intervalo del 99 % por bloques fue del 12,21 al 13,90 %. Las otras dos configuraciones admitían además una mezcla sobre un ciclo de tres estados. Se analizaron por separado.",
        size=10.15,
        leading=15,
        limit=482,
    )
    section(522, "Elecciones generadas durante el circuito")
    table(
        542,
        ["Medida", "Observación", "Ordinario", "Cierre medio"],
        [
            ("Acierto triple", percent(m("p17", "fresh")), "12,50 %", "25,00 %"),
            (
                "Entradas con dos o tres unos",
                percent(m("p17", "outside_1")),
                "50,00 %",
                "0,00 %",
            ),
        ],
        [
            (L + 9, "left"),
            (L + 292, "right"),
            (L + 389, "right"),
            (RIGHT - 10, "right"),
        ],
        24,
    )
    note(
        644,
        100,
        "El desvío que motivó la prueba siguiente",
        "La regla de salida siempre produce como máximo un uno. En la entrada observamos dos o tres unos en el 48,54 % de los casos. Era algo menos del 50 % previsto por la preparación inicial. El almacenamiento podía favorecer el cero. Diseñamos una prueba para distinguir ambas causas.",
        SAND,
    )
    link(768, "Regla y conexiones", "series2/protocols/17-cycle.md")
    link(768, "Resultados y controles", "series2/reports/17-cycle.md", RIGHT, "right")
    finish()


def inversion_page():
    start(
        13,
        "P18 y P18r   /   control en dos procesadores",
        "La inversión se detectó al final",
        "Al invertir los tres bits al final, cualquier palabra con mayoría de ceros pasa a tener mayoría de unos. Si la distribución final volviera a la entrada y los registros fueran fieles, la señal de la inversión ya debería verse en la lectura anterior.",
    )
    section(195, "Efecto de la inversión en puntos porcentuales")
    paragraph(
        L,
        217,
        "Se restó la frecuencia de mayoría de unos sin inversión a la frecuencia con inversión. El intervalo del 99 % se calculó con 12 bloques por procesador.",
        size=10.2,
        leading=15,
        limit=253,
    )
    fmt = lambda v: nfmt(100 * v, 2)
    rows = []
    for k in ("p18", "p18r"):
        for name, key in (("Anterior", "early_contrast"), ("Final", "late_contrast")):
            v = STATS[k][key]
            rows.append(
                (
                    N[k]["backend"],
                    name,
                    fmt(v["mean"]),
                    fmt(v["lo"]) + " a " + fmt(v["hi"]),
                )
            )
    table(
        269,
        ["Procesador", "Lectura", "Cambio", "Intervalo del 99 %"],
        rows,
        [(L + 9, "left"), (L + 172, "left"), (L + 340, "right"), (RIGHT - 10, "right")],
        24,
    )
    paragraph(
        L,
        418,
        "La inversión tuvo un efecto grande al final. Ambos intervalos de la lectura anterior incluyen cero. El ensayo también permitió investigar el pequeño sesgo de P17.",
        size=10.2,
        leading=15,
        limit=453,
    )
    section(485, "Cambiar el almacenamiento sí afectó a la lectura")
    paragraph(
        L,
        508,
        "Invertimos temporalmente los bits guardados y deshicimos el cambio antes de leerlos. Al añadir 32,768 microsegundos de espera, aumentó la diferencia entre los dos códigos.",
        size=10.2,
        leading=15,
        limit=544,
    )
    table(
        560,
        ["Procesador", "Sin cambio", "Invertidos", "Sin cambio", "Invertidos"],
        [
            (
                N[k]["backend"],
                *[
                    percent(m(k, f"early_c{code}_d{wait}"))
                    for wait in (0, 1)
                    for code in (0, 1)
                ],
            )
            for k in ("p18", "p18r")
        ],
        [
            (L + 9, "left"),
            (L + 211, "right"),
            (L + 305, "right"),
            (L + 409, "right"),
            (RIGHT - 10, "right"),
        ],
        22,
    )
    text(L + 218, 644, "Sin espera adicional", 8.5, "Bold", MUTED, "center")
    text(L + 418, 644, "Con espera adicional", 8.5, "Bold", MUTED, "center")
    rule(L + 126, 632, L + 308, 632, BLUE, 1.5)
    rule(L + 317, 632, RIGHT, 632, TEAL, 1.5)
    note(
        665,
        77,
        "Un efecto reproducido",
        "El patrón tiene la dirección y el orden de magnitud esperados si se pierden excitaciones durante la espera. Algunas frecuencias individuales difieren del cálculo. Pueden intervenir otras fuentes de error.",
    )
    link(768, "Protocolo y contrastes", "series2/protocols/18-inversion.md")
    link(
        768,
        "Resultados y análisis del sesgo",
        "series2/reports/18-inversion.md",
        RIGHT,
        "right",
    )
    finish()


def mirror_page():
    start(
        14,
        "P19   /   espejo temporal clásico",
        "Los picos regresaron en orden inverso",
        "Moussa y sus colaboradores cambiaron las propiedades de una línea de transmisión mientras la recorría una señal. Volvimos a analizar cuatro registros del mismo puerto del osciloscopio. Cada registro tenía 100 000 muestras.",
    )
    section(193, "Dos picos de entrada y dos picos reflejados")
    entry = MIRROR["single"]
    xstart = L + 6
    xend = RIGHT - 7
    px = lambda t: xstart + (t + 5) / 80 * (xend - xstart)
    box(L, 210, D, 206, PALE)
    for j, (name, key, col) in enumerate(
        [
            ("Entrada", "lag_1_input_ns_mv", BLUE),
            ("Reflexión", "lag_1_negative_ns_mv", ORANGE),
        ]
    ):
        pts = entry[key]
        xmid = (px(pts[0][0]) + px(pts[1][0])) / 2
        text(xmid, 232, name, 10, "Bold", col, "center")
        for t, v in pts:
            xx = px(t)
            yy = 312 - (v / (330 if v > 0 else 34)) * 48
            rule(xx, 312, xx, yy, col, 3.2)
            dot(xx, yy, 4.2, col)
            text(
                xx,
                yy + (-10 if v > 0 else 17),
                nfmt(t, 1) + " ns",
                9.1,
                "Bold",
                col,
                "center",
            )
    rule(px(-3), 312, px(74), 312, MUTED, 1)
    start_t = px(entry["lag_1_input_ns_mv"][1][0])
    stop_t = px(entry["lag_1_negative_ns_mv"][0][0])
    rule(start_t, 329, stop_t, 329, MUTED, 0.8)
    for xx in (start_t, stop_t):
        rule(xx, 325, xx, 333, MUTED, 0.8)
    text(
        (start_t + stop_t) / 2,
        346,
        nfmt(entry["lag_1_gap_ns"], 1) + " ns",
        10,
        "Bold",
        INK,
        "center",
    )
    text(
        L + D / 2,
        399,
        "Tiempo del osciloscopio. Alturas relativas al pico mayor de cada par. Solo se muestran los extremos.",
        8.35,
        "Body",
        MUTED,
        "center",
    )
    paragraph(
        L,
        443,
        "En la entrada se midieron 168 y 330 milivoltios, en ese orden. En la reflexión se midieron -34 y -19 milivoltios. El pico mayor apareció primero en el eco. Los dos picos reflejados llegaron después de ambos picos de entrada.",
        size=10.3,
        leading=15,
        limit=492,
    )
    section(531, "Dos picos que parecían adelantarse")
    paragraph(
        L,
        554,
        "En otros dos registros, una de las caídas más profundas apareció unos 7 u 8 microsegundos antes de la entrada. La caída se repetía cada microsegundo, en fase con los interruptores. La correlación entre ciclos previos superó 0,99 en los cuatro registros.",
        size=10.3,
        leading=15.2,
        limit=603,
    )
    note(
        633,
        106,
        "Qué ocurrió al descontar el fondo periódico",
        "Restamos la muestra de un ciclo anterior y repetimos el cálculo con otros ocho retardos. En todos los casos, los dos mínimos dominantes aparecieron después de los máximos de entrada. La resta puede suprimir cualquier señal periódica. Estos registros promediados tampoco permiten fechar un mensaje imprevisible.",
        SAND,
    )
    link(768, "Análisis y datos de origen", "series2/reports/19-mirror.md")
    link(
        768,
        "Todos los extremos",
        "series2/data/p19-mirror/measurements.json",
        RIGHT,
        "right",
    )
    finish()


def ensemble_page():
    start(
        15,
        "P20 y P20r   /   dos formas de preparar la entrada",
        "Mismo promedio, distinta preparación",
        "¿Puede una interacción conservar estados individuales y romper sus correlaciones con una referencia? Construimos dos colecciones de entradas que tienen exactamente el mismo estado promedio en el modelo ideal.",
    )
    section(187, "Qué se comparó")
    for j, (label_, msg) in enumerate(
        [
            (
                "Producto",
                "Se prepararon dos valores iguales y conocidos. Al cambiar de eje, el segundo qubit recorrió seis estados distintos.",
            ),
            (
                "Entrelazamiento",
                "Se prepararon pares de Bell con dos signos de fase. Cada qubit por separado carecía de un valor definido en el eje elegido.",
            ),
        ]
    ):
        x = L + j * (D + 12) / 2
        box(x, 207, (D - 12) / 2, 116, PALE)
        text(x + 13, 230, label_, 11, "Bold", BLUE if j == 0 else TEAL)
        paragraph(
            x + 13, 252, msg, w=(D - 12) / 2 - 26, size=9.6, leading=14.3, limit=310
        )
    paragraph(
        L,
        353,
        "Medimos la correlación entre la referencia y la salida en cada colección y restamos la segunda de la primera. Una operación lineal común predice cero. Si la regla de Deutsch actúa sobre cada preparación individual, la diferencia esperada depende del intercambio.",
        size=10.35,
        leading=15,
        limit=410,
    )
    table(
        423,
        ["Intercambio", "ibm_kingston", "ibm_fez", "Cierre individual"],
        [
            (label_, score("p20", key, 5), score("p20r", key, 5), pred)
            for label_, key, pred in [
                ("Ninguno", "identity_gap", "0"),
                ("Parcial", "half_gap", "0,5"),
                ("Completo", "full_gap", "1"),
                ("Dos consecutivos", "echo_gap", "0"),
            ]
        ],
        [
            (L + 9, "left"),
            (L + 243, "right"),
            (L + 348, "right"),
            (RIGHT - 10, "right"),
        ],
        23,
    )
    paragraph(
        L,
        569,
        "Con intercambio completo, los intervalos del 99 % fueron de "
        + interval("p20", "full_gap")
        + " en Kingston y de "
        + interval("p20r", "full_gap")
        + " en Fez. Los dos incluyen cero. Cada dispositivo completó 46 080 mediciones.",
        size=10.25,
        leading=15,
        limit=620,
    )
    note(
        649,
        90,
        "La interpretación importa",
        "Si se aplica la condición de Deutsch al estado promedio de cada colección, la diferencia también sería cero. Para interpretar una desviación habría que impedir que el controlador conociera las etiquetas de preparación.",
    )
    link(768, "Cálculo con la referencia", "series2/protocols/20-ensemble.md")
    link(
        768,
        "Resultados y primer envío rechazado",
        "series2/reports/20-ensemble.md",
        RIGHT,
        "right",
    )
    finish()


def detector_page():
    start(
        16,
        "P21   /   diagnóstico de la referencia",
        "¿Cuándo se perdió la referencia?",
        "En P20, la referencia de Kingston falló en 1 533 de 9 216 lecturas del valor uno y en 182 de 9 216 del valor cero. El sesgo apareció en los ocho bloques, incluso sin intercambiar los qubits.",
    )
    section(188, "Separar el valor guardado del valor leído")
    paragraph(
        L,
        212,
        "En el mismo procesador variamos el bit guardado y el esperado en el detector. En dos configuraciones se aplicó una inversión justo antes de medir. La tabla recoge las tasas de error en las rutas que dejaron la referencia en su sitio.",
        size=10.3,
        leading=15,
        limit=261,
    )
    table(
        281,
        ["Guardado", "Esperado", "Inversión", "Sin espera extra", "Con espera extra"],
        [
            (
                str(a),
                str(b),
                "Sí" if a != b else "No",
                percent(m("p21", f"direct_d0_{a}{b}")),
                percent(m("p21", f"direct_d1_{a}{b}")),
            )
            for a, b in ((0, 0), (0, 1), (1, 0), (1, 1))
        ],
        [
            (L + 10, "left"),
            (L + 119, "center"),
            (L + 209, "center"),
            (L + 370, "right"),
            (RIGHT - 10, "right"),
        ],
        23,
    )
    text(
        L,
        414,
        "Cada celda contiene 3 072 lecturas. La espera adicional fue de 32,768 microsegundos.",
        8.6,
        "Body",
        MUTED,
    )
    section(456, "El desvío cambió de signo al invertir el bit")
    paragraph(
        L,
        481,
        "Sin espera adicional, la diferencia de error entre guardar uno y guardar cero fue de +13,44 puntos porcentuales sin inversión. Con la inversión fue de -12,83 puntos. Este segundo contraste era la prueba principal. Su intervalo del 99 % fue de -15,13 a -10,52 puntos.",
        size=10.25,
        leading=15,
        limit=536,
    )
    paragraph(
        L,
        566,
        "Al separar los dos efectos, la tasa de error aumentó 13,13 puntos según el valor final y 0,31 según el valor guardado. La espera adicional hizo crecer este último efecto en 7,24 puntos, una escala compatible con pérdida de excitación durante el almacenamiento.",
        size=10.25,
        leading=15,
        limit=621,
    )
    note(
        649,
        90,
        "Qué indica la prueba",
        "El sesgo grande siguió al valor final. La prueba no permite asignarlo a un componente concreto del equipo. Los resultados anteriores se conservaron completos, sin corregirlos con un modelo ajustado después de observarlos.",
        SAND,
    )
    link(768, "Diseño con tres rutas", "series2/protocols/21-reference.md")
    link(
        768, "Recuento y diagnóstico", "series2/reports/21-reference.md", RIGHT, "right"
    )
    finish()


def harmonic_page():
    start(
        18,
        "P23   /   intercambio de fase",
        "En busca de un tercer armónico",
        "Al variar el ángulo de entrada, la hipótesis de retorno produce una componente que oscila tres veces por vuelta. Un canal lineal común que recibe una sola copia del estado carece de esa componente.",
    )
    section(185, "Señal X en los ocho ángulos de entrada")
    x0 = L + 42
    x1 = RIGHT - 14

    def xx(k):
        return x0 + k * (x1 - x0) / 8

    def yy(v):
        return 316 - 166 * v

    for value in (-0.5, -0.25, 0, 0.25, 0.5):
        y = yy(value)
        text(x0 - 8, y + 3, nfmt(value, 2), 8.3, "Body", MUTED, "right")
        rule(x0, y, x1, y, MUTED if value == 0 else LINE, 0.85)
    path = c.beginPath()
    for i in range(321):
        angle = 2 * math.pi * i / 320
        fn = path.lineTo if i else path.moveTo
        fn(xx(i / 40), H - yy(-math.sin(angle) * math.cos(angle) ** 2))
    c.setLineWidth(1.65)
    c.setStrokeColor(HexColor(ORANGE))
    c.drawPath(path, stroke=1, fill=0)
    for k in range(9):
        text(xx(k), 423, str(k * 45) + "°", 8.4, "Body", MUTED, "center")
        if k == 8:
            continue
        r = STATS["p23"]["X_" + str(k)]
        rule(xx(k), yy(r["lo"]), xx(k), yy(r["hi"]), TEAL, 1)
        for v in ("hi", "lo"):
            rule(xx(k) - 3, yy(r[v]), xx(k) + 3, yy(r[v]), TEAL, 1)
        dot(xx(k), yy(r["mean"]), 3.5, TEAL)
    dot(L + 6, 450, 3.5, TEAL)
    text(
        L + 17,
        453,
        "Medición en ibm_fez e intervalo del 99 % por ángulo",
        8.6,
        "Body",
        MUTED,
    )
    rule(L + 315, 450, L + 334, 450, ORANGE, 1.65)
    text(L + 342, 453, "Predicción con retorno ideal", 8.6, "Body", MUTED)
    section(500, "El tercer armónico estuvo cerca de cero")
    table(
        522,
        ["Medida", "Resultado", "Intervalo del 99 %", "Ordinario", "Retorno"],
        [
            (
                name,
                score("p23", key),
                interval("p23", key),
                "0" if key != "phase_control" else "1",
                pred,
            )
            for name, key, pred in [
                ("Tercer armónico", "X_sin_3", "-0,25"),
                ("Señal en Z", "Z_cos_1", "1"),
                ("Control de fase", "phase_control", "0"),
            ]
        ],
        [
            (L + 9, "left"),
            (L + 207, "right"),
            (L + 344, "right"),
            (L + 429, "right"),
            (RIGHT - 9, "right"),
        ],
        23,
        9.2,
    )
    note(
        642,
        100,
        "El intercambio funcionó",
        "Al invertir el signo del acoplamiento, la señal de la preparación cambió de signo. Al deshacer la operación se recuperó el 93 % de la amplitud inicial prevista. Las 36 864 mediciones se conservaron. Una segunda prueba tampoco logró excluir un filtro ordinario de una sola copia.",
    )
    link(768, "Derivación y criterio del filtro", "series2/protocols/23-harmonic.md")
    link(
        768,
        "Recuento de los ocho ángulos",
        "series2/reports/23-harmonic.md",
        RIGHT,
        "right",
    )
    finish()


def packet_page():
    start(
        17,
        "P22   /   interrupción de un canal clásico",
        "Dos rutas y una elección externa",
        "Se dejaron 2 048 mensajes en cola durante casi doce minutos. Después de publicar las lecturas, dos fuentes externas decidieron qué respuesta enviar y si podía regresar por el mismo canal. Este experimento se ejecutó sin un procesador cuántico.",
    )
    a = result("p22-first")
    section(184, "Cómo se decidió la ruta")
    box(L, 202, D, 124, PALE)
    for j, (moment, org, why) in enumerate(
        [
            ("16:44:40", "GitHub", "Registro previo de los mensajes y sus tiempos."),
            ("16:48:00", "NIST", "Ocho emisiones eligieron la ruta de respuesta."),
            ("16:48:00", "drand", "Dieciséis emisiones fijaron cómo cambiar dos bits."),
            ("16:55:30", "drand", "Hora prevista para la última elección."),
        ]
    ):
        y = 227 + j * 26
        text(L + 12, y, moment, 9.2, "Mono", INK)
        text(L + 98, y, org, 9.4, "Bold", TEAL if j == 0 else BLUE)
        text(L + 178, y, why, 9.3, "Body", BODY)
    paragraph(
        L,
        352,
        "En cada intento se desactivó la dirección de vuelta del canal descartado. Si la vuelta por el canal original impusiera la autoconsistencia del mensaje para esa elección, su valor inicial y la respuesta coincidirían siempre. Con dos bits nuevos e independientes se espera un 25 %.",
        size=10.1,
        leading=15,
        limit=410,
    )
    section(440, "Coincidencias entre el mensaje y la respuesta")
    table(
        461,
        ["Ruta", "Coincidencias", "Tasa"],
        [
            (
                label_,
                thousands(a["hits_" + k]) + " de " + thousands(a[k]),
                percent(a[k + "_rate"]),
            )
            for k, label_ in [
                ("connected", "Canal original"),
                ("interrupted", "Canal alternativo"),
            ]
        ],
        [(L + 9, "left"), (L + 352, "right"), (RIGHT - 10, "right")],
        23,
    )
    paragraph(
        L,
        559,
        "La prueba exacta por minuto dio un valor p unilateral de "
        + nfmt(a["stratified"]["upper_p"], 4)
        + ". Al permutar emisiones enteras sin separar sus bits, el valor fue "
        + nfmt(a["whole_pulse"]["upper_p"], 4)
        + ". Las palabras iniciales tenían frecuencias desiguales. Ambos cálculos las conservaron.",
        size=10.35,
        leading=15.2,
        limit=617,
    )
    note(
        643,
        98,
        "Lo que se conservó durante la espera",
        "Verificamos las firmas, las respuestas, el cierre de la ruta descartada y la identidad de los canales del sistema operativo. La continuidad de esos objetos no prueba la continuidad de una partícula ni proporciona acceso a un evento anterior.",
    )
    link(
        768, "Datos previos", BASE + "/commit/8d4defdf606d32da76c7b3a0741e1b0ff707835c"
    )
    link(768, "Método", "series2/protocols/22-packets.md", L + 217)
    link(768, "Resultados y controles", "series2/reports/22-packets.md", RIGHT, "right")
    finish()


def path_page():
    start(
        19,
        "Conclusión   /   requisitos físicos",
        "La pieza que falta es el trayecto",
        "En todos los montajes estudiados falta una conexión que transporte un sistema hasta un evento anterior de su propia historia. Encontramos formas de volver al mismo sitio, cambiar el orden de una señal y conservar un estado.",
    )
    section(189, "Qué exigir a un mecanismo nuevo")
    for j, (name, explain) in enumerate(
        [
            (
                "Una ruta física identificable",
                "Determinar qué viaja, por dónde y a qué evento regresa. Un solo reloj debe registrar la salida y el retorno. En una curva temporal cerrada el portador acumula tiempo propio positivo al volver al evento de partida.",
            ),
            (
                "Una decisión independiente",
                "Sellar el registro temprano antes de generar un bit nuevo en otro dispositivo. Conservar el portador durante la elección y registrar la intervención. En IBM los resultados estaban disponibles al terminar el trabajo.",
            ),
            (
                "Una prueba de interrupción",
                "Alternar al azar entre la ruta propuesta y una ruta interrumpida con la misma carga. Mantener idénticos los controles de energía y tiempo. Incluir ausencias de señal, fallos de reloj y ensayos que no coincidan.",
            ),
            (
                "Una comprobación de Deutsch",
                "Comparar entrada y salida con distintas preparaciones y sondas, incluyendo su perturbación. Comprobar qué ocurre con las referencias externas. Excluir copias ocultas y cálculos que hayan fijado la respuesta de antemano.",
            ),
        ]
    ):
        y = 225 + j * 96
        text(L, y, nfmt(j + 1, 0).zfill(2), 12.7, "Bold", TEAL)
        text(L + 37, y, name, 11.5, "Bold", INK)
        paragraph(
            L + 37, y + 20, explain, w=D - 40, size=10.25, leading=14.8, limit=y + 69
        )
    note(
        615,
        120,
        "La prueba que falta combinar",
        "P06 publicó bits antes de una elección externa, con una reinicialización entre trabajos. P08 conservó un solo circuito bajo un controlador común. P12 mantuvo una dirección de memoria. P22 interrumpió un canal de mensajes. Una prueba más fuerte tendría que conservar el mismo portador físico con un registro temprano independiente y una ruta de retorno que se pueda interrumpir. Tampoco se ha identificado cómo construir esa ruta.",
    )
    link(768, "Propuesta experimental", "theory/next-experiment.md")
    link(
        768,
        "Luz rápida y rutas geométricas",
        "theory/practical-links.md",
        RIGHT,
        "right",
    )
    finish()


def ledger():
    start(
        20,
        "Datos y trazabilidad",
        f"Los {len(JOBS)} trabajos con resultados en IBM",
        "Cada identificador abre los programas y las lecturas. Se excluye del total un intento inicial de P20 que IBM rechazó sin devolver mediciones. El servicio había reservado dos segundos para ese intento.",
    )
    box(L, 177, D, 25, INK)
    for x, align, title in (
        (L + 8, "left", "Prueba"),
        (L + 73, "left", "Procesador"),
        (L + 178, "left", "Identificador de IBM"),
        (RIGHT - 72, "right", "Ejecuciones"),
        (RIGHT - 9, "right", "QPU (s)"),
    ):
        text(x, 194, title, 8.5, "Bold", PAPER, align)
    for i, row in enumerate(JOBS):
        y = 202 + 338 * i / len(JOBS)
        if i % 2 == 0:
            box(L, y, D, 338 / len(JOBS), PALE)
        run = row["run"]
        code = {"p06-early": "P06a", "p06-late": "P06b"}.get(
            run, label(run.split("-")[0])
        )
        text(L + 8, y + 10.8, code, 9, "Bold")
        text(L + 73, y + 10.8, row["backend"], 9, "Body", BODY)
        text(
            L + 178,
            y + 10.8,
            row["job_id"],
            9,
            "Mono",
            TEAL,
            url=BASE + "/tree/main/" + row["folder"],
        )
        text(RIGHT - 72, y + 10.8, thousands(row["shots"]), 9, "Body", BODY, "right")
        text(RIGHT - 9, y + 10.8, row["qpu_seconds"], 9, "Body", BODY, "right")
    rule(L, 540, RIGHT, 540, TEAL, 1)
    text(L + 8, 557, "Total", 9.5, "Bold")
    text(L + 73, 557, "3 procesadores", 9.5, "Bold")
    text(
        L + 178,
        557,
        thousands(sum(int(r["circuit_instances"]) for r in JOBS))
        + " circuitos con repeticiones",
        9.5,
        "Bold",
    )
    text(
        RIGHT - 72,
        557,
        thousands(sum(int(r["shots"]) for r in JOBS)),
        9.5,
        "Bold",
        INK,
        "right",
    )
    text(
        RIGHT - 9,
        557,
        thousands(sum(int(r["qpu_seconds"]) for r in JOBS)),
        9.5,
        "Bold",
        INK,
        "right",
    )
    section(592, "Cómo comprobar las cifras")
    paragraph(
        L,
        615,
        "Los protocolos se publicaron antes de cada envío. Se conservaron todas las lecturas, incluidas las de los controles. Se volvieron a descargar los programas y los datos de IBM. Los programas coincidieron con los listados archivados y los archivos de bits coincidieron byte a byte.",
        size=10.2,
        leading=15,
        limit=665,
    )
    paragraph(
        L,
        688,
        "El repositorio permite reconstruir las tablas y verificar la firma del reto sin acceso a IBM. La auditoría se hizo con la misma cuenta. Una réplica independiente requeriría otro equipo de investigación y un nuevo conjunto de observaciones.",
        size=10.2,
        leading=15,
        limit=746,
    )
    link(768, "Reproducir el análisis", "REPRODUCING.md")
    link(768, "Índice de trabajos", "results/all-jobs.csv", L + 195)
    link(768, "Fuentes científicas", "theory/sources.md", RIGHT, "right")
    finish()


def main():
    global c
    OUT.parent.mkdir(parents=True, exist_ok=True)
    # The publication timestamp is fixed for byte-reproducible rebuilds.
    epoch = datetime.fromisoformat("2026-12-13T16:58:35+00:00")
    os.environ.setdefault("SOURCE_DATE_EPOCH", str(int(epoch.timestamp())))
    c = Canvas(str(OUT), pagesize=A4, pageCompression=1, invariant=1, lang="es")
    c.setTitle("¿Puede un estado cuántico volver a su propio pasado?")
    c.setAuthor("D-CTC Research")
    c.setSubject(
        "Pruebas de retorno en IBM Quantum, memoria clásica, espines e interferómetros"
    )
    c.setCreator("PolloXDDD/D-CTC")
    for page in (
        summary,
        equation_page,
        parity_page,
        temporal_page,
        controls,
        repeat,
        family_page,
        memory_page,
        probe_page,
        external_page,
        rotation_page,
        cycle_page,
        inversion_page,
        mirror_page,
        ensemble_page,
        detector_page,
        packet_page,
        harmonic_page,
        path_page,
        ledger,
    ):
        page()
    c.save()


if __name__ == "__main__":
    main()
