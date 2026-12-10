"""Figuras do documento de confecção (documentacao/figuras/).

Uso, na raiz do repositório:
    python3 ferramentas/figuras_documentacao.py

Gera:
    placa_base_v4.png    placa base, face de cima e de baixo, desenhada do Gerber enviado à JLC
    barra_v1.png         barra de sensores V1, face de cima e de baixo, desenhada do Gerber
    diagrama_blocos.png  ligações da eletrônica (conferidas na netlist do .epro do v4)

As cores são ilustrativas (máscara verde, pads estanhados, serigrafia branca).
A face de baixo aparece como vista por baixo (espelhada em x).

A placa base é derivada do EVA-RT (c) EXOTIC TEAM MX, licença AGPL-3.0,
pelo seguidor RUSH - SATURN. Este script segue a licença do repositório (AGPL-3.0).

Requer: numpy, shapely e matplotlib (ver ferramentas/pecas_3d/requisitos.txt).
"""
import ast
import math
import re
import zipfile
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import polygonize, unary_union

RAIZ = Path(__file__).resolve().parent.parent
SAIDA = RAIZ / "documentacao" / "figuras"
GERBER_BASE = RAIZ / "hardware" / "placa_base" / "gerber" / "Gerber_Final_Dreamcast_v4_2026-11-15.zip"
GERBER_BARRA = RAIZ / "hardware" / "barra_v1" / "V1_Barra_de_sensores_PCB_2026-03.zip"

COR_FUNDO = "white"
COR_MASCARA = "#2f6b3a"
COR_COBRE_SOB_MASCARA = "#4c8a4f"
COR_FR4 = "#c9b77a"
COR_ESTANHO = "#c8c8c8"
COR_SERIGRAFIA = "white"
RES = 8  # segmentos por quarto de círculo


# ----------------------------------------------------------------------------
# Gerber RS-274X (o que o EasyEDA Pro gera: G01/G02/G03, G36/G37, C, R, O e
# as macros Rect e Oval)
# ----------------------------------------------------------------------------
def _num(s):
    return float(s)


_OPS = {ast.Add: lambda a, b: a + b, ast.Sub: lambda a, b: a - b,
        ast.Mult: lambda a, b: a * b, ast.Div: lambda a, b: a / b}


def _conta(no):
    if isinstance(no, ast.Constant) and isinstance(no.value, (int, float)):
        return float(no.value)
    if isinstance(no, ast.UnaryOp) and isinstance(no.op, (ast.USub, ast.UAdd)):
        v = _conta(no.operand)
        return -v if isinstance(no.op, ast.USub) else v
    if isinstance(no, ast.BinOp) and type(no.op) in _OPS:
        return _OPS[type(no.op)](_conta(no.left), _conta(no.right))
    raise ValueError("expressão de macro não tratada")


def _macro(prims, params):
    """Geometria de uma macro de abertura com os parâmetros dados."""
    def val(tok):
        # números, $n e as quatro operações (x = multiplicação), sem eval
        tok = re.sub(r"\$(\d+)", lambda m: repr(params[int(m.group(1)) - 1]), tok.strip())
        return _conta(ast.parse(tok.replace("x", "*").replace("X", "*"), mode="eval").body)

    escuro, claro = [], []
    for prim in prims:
        campos = prim.split(",")
        codigo = int(campos[0])
        v = [val(c) for c in campos[1:]]
        if codigo == 1:  # círculo: exposição, diâmetro, x, y
            g = Point(v[2], v[3]).buffer(v[1] / 2, RES)
            expo = v[0]
        elif codigo == 20:  # linha: exposição, largura, x1, y1, x2, y2, rotação
            g = LineString([(v[2], v[3]), (v[4], v[5])]).buffer(v[1] / 2, cap_style=2)
            g = affinity.rotate(g, v[6], origin=(0, 0))
            expo = v[0]
        elif codigo == 21:  # retângulo centrado: exposição, l, a, cx, cy, rotação
            g = box(v[3] - v[1] / 2, v[4] - v[2] / 2, v[3] + v[1] / 2, v[4] + v[2] / 2)
            g = affinity.rotate(g, v[5], origin=(0, 0))
            expo = v[0]
        elif codigo == 4:  # contorno: exposição, n, x0, y0, ..., rotação
            n = int(v[1])
            pts = [(v[2 + 2 * k], v[3 + 2 * k]) for k in range(n + 1)]
            g = affinity.rotate(Polygon(pts).buffer(0), v[2 + 2 * (n + 1)], origin=(0, 0))
            expo = v[0]
        else:
            raise ValueError(f"primitiva de macro {codigo} não tratada")
        (escuro if expo else claro).append(g)
    return unary_union(escuro).difference(unary_union(claro)) if claro else unary_union(escuro)


def _abertura(tipo, params, macros):
    if tipo == "C":
        return Point(0, 0).buffer(params[0] / 2, RES)
    if tipo == "R":
        return box(-params[0] / 2, -params[1] / 2, params[0] / 2, params[1] / 2)
    if tipo == "O":
        w, h = params[0], params[1]
        if w >= h:
            return LineString([(-(w - h) / 2, 0), ((w - h) / 2, 0)]).buffer(h / 2, RES)
        return LineString([(0, -(h - w) / 2), (0, (h - w) / 2)]).buffer(w / 2, RES)
    if tipo == "P":
        d, n = params[0], int(params[1])
        rot = math.radians(params[2]) if len(params) > 2 else 0.0
        return Polygon([(d / 2 * math.cos(rot + 2 * math.pi * k / n), d / 2 * math.sin(rot + 2 * math.pi * k / n))
                        for k in range(n)])
    return _macro(macros[tipo], params)


def _arco(x0, y0, x1, y1, i, j, modo):
    cx, cy = x0 + i, y0 + j
    r = math.hypot(i, j)
    a0, a1 = math.atan2(y0 - cy, x0 - cx), math.atan2(y1 - cy, x1 - cx)
    if modo == 2 and a1 >= a0 - 1e-12:
        a1 -= 2 * math.pi
    if modo == 3 and a1 <= a0 + 1e-12:
        a1 += 2 * math.pi
    n = max(4, int(abs(a1 - a0) / math.radians(5)))
    pts = [(cx + r * math.cos(t), cy + r * math.sin(t)) for t in np.linspace(a0, a1, n + 1)[1:]]
    pts[-1] = (x1, y1)
    return pts


def ler_gerber(texto, linhas_centrais=None):
    """Área coberta por uma camada Gerber (shapely), em mm. Se `linhas_centrais`
    for uma lista, recebe também os traços como LineString (para o contorno)."""
    dec = int(re.search(r"%FSLAX\d(\d)Y\d\d\*%", texto).group(1))
    esc = (25.4 if "%MOIN" in texto else 1.0) / 10 ** dec
    macros, aberturas = {}, {}
    camadas = [[True, []]]  # [escuro?, geometrias], na ordem do arquivo
    ab, modo, x, y = None, 1, 0.0, 0.0
    regiao, contorno, contornos = False, None, []

    for tok in re.findall(r"%[^%]*%|[^%*]+\*", texto):
        if tok.startswith("%"):
            corpo = tok.strip("%")
            if corpo.startswith("AM"):
                partes = [p.strip() for p in corpo[2:].split("*") if p.strip()]
                macros[partes[0]] = partes[1:]
            elif m := re.match(r"ADD(\d+)([A-Za-z_][\w.]*?),?([\d.X\-]*)\*", corpo):
                params = [_num(p) for p in m.group(3).split("X") if p]
                aberturas[int(m.group(1))] = _abertura(m.group(2), params, macros)
            elif corpo.startswith("LP"):
                camadas.append([corpo[2] == "D", []])
            continue
        cmd = tok.rstrip("*").strip()
        if not cmd or cmd.startswith("G04"):
            continue
        if cmd == "G36":
            regiao, contornos, contorno = True, [], None
            continue
        if cmd == "G37":
            if contorno and len(contorno) > 2:
                contornos.append(contorno)
            for c in contornos:
                camadas[-1][1].append(Polygon(c).buffer(0))
            regiao = False
            continue
        if m := re.match(r"^(?:G54)?D(\d+)$", cmd):
            if int(m.group(1)) >= 10:
                ab = aberturas[int(m.group(1))]
            continue
        m = re.match(r"^(G0?[123])?(?:X(-?\d+))?(?:Y(-?\d+))?(?:I(-?\d+))?(?:J(-?\d+))?(D0?[123])?$", cmd)
        if not m:
            continue
        if m.group(1):
            modo = int(m.group(1)[1:])
        nx = int(m.group(2)) * esc if m.group(2) else x
        ny = int(m.group(3)) * esc if m.group(3) else y
        d = int(m.group(6)[1:]) if m.group(6) else None
        if d == 2:
            if regiao:
                if contorno and len(contorno) > 2:
                    contornos.append(contorno)
                contorno = [(nx, ny)]
        elif d == 1:
            if modo == 1:
                pts = [(nx, ny)]
            else:
                pts = _arco(x, y, nx, ny, int(m.group(4) or 0) * esc, int(m.group(5) or 0) * esc, modo)
            if regiao:
                if contorno is None:
                    contorno = [(x, y)]
                contorno += pts
            elif ab is not None:
                linha = LineString([(x, y)] + pts)
                if linhas_centrais is not None:
                    linhas_centrais.append(linha)
                raio = math.sqrt(ab.area / math.pi)  # aberturas de traço são círculos
                camadas[-1][1].append(linha.buffer(raio, RES))
        elif d == 3 and ab is not None:
            camadas[-1][1].append(affinity.translate(ab, nx, ny))
        x, y = nx, ny

    area = Polygon()
    for escuro, geoms in camadas:
        if geoms:
            u = unary_union(geoms)
            area = area.union(u) if escuro else area.difference(u)
    return area


def ler_furos(texto):
    """Furos de um Excellon do EasyEDA: área (shapely), com os rasgos (G85)."""
    ferr, t, geoms = {}, None, []
    for l in texto.splitlines():
        if m := re.match(r"T(\d+)C([\d.]+)", l):
            ferr[int(m.group(1))] = float(m.group(2))
        elif m := re.match(r"T(\d+)$", l):
            t = int(m.group(1))
        elif m := re.match(r"X(-?[\d.]+)Y(-?[\d.]+)G85X(-?[\d.]+)Y(-?[\d.]+)$", l):
            p = [float(v) for v in m.groups()]
            geoms.append(LineString([(p[0], p[1]), (p[2], p[3])]).buffer(ferr[t] / 2, RES))
        elif m := re.match(r"X(-?[\d.]+)Y(-?[\d.]+)$", l):
            geoms.append(Point(float(m.group(1)), float(m.group(2))).buffer(ferr[t] / 2, RES))
    return unary_union(geoms)


def ler_placa(zip_gerber):
    with zipfile.ZipFile(zip_gerber) as z:
        ler = lambda n: z.read(n).decode()
        nomes = z.namelist()
        # contorno: as linhas centrais do GKO viram faces; a maior é a placa,
        # com os recortes internos (o furo da ventoinha) como buracos
        linhas = []
        ler_gerber(ler("Gerber_BoardOutlineLayer.GKO"), linhas)
        substrato = max(polygonize(unary_union(linhas)), key=lambda p: p.area)
        furos = unary_union([ler_furos(ler(n)) for n in nomes if n.endswith(".DRL")])
        faces_placa = {}
        for lado, sufixo in (("cima", "T"), ("baixo", "B")):
            faces_placa[lado] = {
                "cobre": ler_gerber(ler(f"Gerber_{'Top' if lado == 'cima' else 'Bottom'}Layer.G{sufixo}L")),
                "mascara": ler_gerber(ler(f"Gerber_{'Top' if lado == 'cima' else 'Bottom'}SolderMaskLayer.G{sufixo}S")),
                "serigrafia": ler_gerber(ler(f"Gerber_{'Top' if lado == 'cima' else 'Bottom'}SilkscreenLayer.G{sufixo}O")),
            }
    return substrato, furos, faces_placa


# ----------------------------------------------------------------------------
# Desenho
# ----------------------------------------------------------------------------
def _pintar(ax, geom, cor, z):
    if geom.is_empty:
        return
    for p in getattr(geom, "geoms", [geom]):
        if not isinstance(p, Polygon) or p.is_empty:
            continue
        caminho = [np.asarray(p.exterior.coords)] + [np.asarray(i.coords) for i in p.interiors]
        verts, codes = [], []
        from matplotlib.path import Path as MPath
        for anel in caminho:
            verts += list(anel)
            codes += [MPath.MOVETO] + [MPath.LINETO] * (len(anel) - 2) + [MPath.CLOSEPOLY]
        from matplotlib.patches import PathPatch
        ax.add_patch(PathPatch(MPath(verts, codes), facecolor=cor, edgecolor="none", zorder=z))


def desenhar_face(ax, substrato, furos, camadas, espelhar, titulo):
    def esp(g):
        return affinity.scale(g, xfact=-1, yfact=1, origin=(0, 0)) if espelhar else g

    placa = substrato.difference(furos)
    cobre = camadas["cobre"].intersection(placa)
    aberto = camadas["mascara"].intersection(placa)
    _pintar(ax, esp(placa), COR_MASCARA, 1)
    _pintar(ax, esp(cobre), COR_COBRE_SOB_MASCARA, 2)
    _pintar(ax, esp(aberto.difference(cobre)), COR_FR4, 3)
    _pintar(ax, esp(aberto.intersection(cobre)), COR_ESTANHO, 4)
    serig = camadas["serigrafia"].intersection(placa).difference(aberto)
    _pintar(ax, esp(serig), COR_SERIGRAFIA, 5)
    x0, y0, x1, y1 = esp(substrato).bounds
    ax.set_xlim(x0 - 2, x1 + 2)
    ax.set_ylim(y0 - 6, y1 + 2)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(titulo, fontsize=11)
    # escala de 10 mm
    ax.plot([x0, x0 + 10], [y0 - 3.5, y0 - 3.5], color="k", lw=2, solid_capstyle="butt")
    ax.text(x0 + 5, y0 - 4.5, "10 mm", ha="center", va="top", fontsize=8)


def fig_placa(zip_gerber, arq, titulos, lado_a_lado=True, tamanho=(13, 5.2)):
    substrato, furos, faces = ler_placa(zip_gerber)
    if lado_a_lado:
        fig, axs = plt.subplots(1, 2, figsize=tamanho)
    else:
        fig, axs = plt.subplots(2, 1, figsize=tamanho)
    desenhar_face(axs[0], substrato, furos, faces["cima"], False, titulos[0])
    desenhar_face(axs[1], substrato, furos, faces["baixo"], True, titulos[1])
    fig.tight_layout()
    fig.savefig(arq, dpi=200, facecolor=COR_FUNDO)
    plt.close(fig)
    larg = substrato.bounds[2] - substrato.bounds[0]
    alt = substrato.bounds[3] - substrato.bounds[1]
    print(f"{arq.relative_to(RAIZ)}: placa de {larg:.1f} x {alt:.1f} mm")


# ----------------------------------------------------------------------------
# Diagrama de blocos (ligações conferidas na netlist do .epro do v4)
# ----------------------------------------------------------------------------
def fig_blocos(arq):
    fig, ax = plt.subplots(figsize=(12, 7.6))
    ax.set_xlim(0, 120)
    ax.set_ylim(0, 78)
    ax.axis("off")

    def bloco(x, y, w, h, texto, cor="#e8eef7", borda="#33507a", fs=9.5, peso="normal"):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4,rounding_size=1.2",
                                    facecolor=cor, edgecolor=borda, lw=1.2, zorder=2))
        ax.text(x + w / 2, y + h / 2, texto, ha="center", va="center", fontsize=fs, weight=peso, zorder=3)
        return (x, y, w, h)

    def seta(p0, p1, texto="", cor="#333333", lado=(0, 1.2), duas=False, ha="center"):
        ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="<|-|>" if duas else "-|>", mutation_scale=11,
                                     color=cor, lw=1.2, zorder=1, shrinkA=0, shrinkB=0))
        if texto:
            ax.text((p0[0] + p1[0]) / 2 + lado[0], (p0[1] + p1[1]) / 2 + lado[1], texto,
                    ha=ha, va="center", fontsize=8, color=cor, zorder=3,
                    bbox=dict(facecolor="white", edgecolor="none", pad=0.6))

    POT = "#b03a2e"  # potência
    SIN = "#1f4e79"  # sinais

    def barramento(pontos, texto, i_texto=1, cor=POT):
        """Linha com seta no fim, passando pelos pontos (para não cruzar blocos)."""
        xs, ys = zip(*pontos)
        ax.plot(xs[:-1], ys[:-1], color=cor, lw=1.2, zorder=1, solid_joinstyle="miter")
        seta(pontos[-2], pontos[-1], cor=cor)
        (xa, ya), (xb, yb) = pontos[i_texto - 1], pontos[i_texto]
        ax.text((xa + xb) / 2, (ya + yb) / 2 + 1.2, texto, ha="center", va="center", fontsize=8, color=cor,
                zorder=3, bbox=dict(facecolor="white", edgecolor="none", pad=0.6))

    # alimentação
    bloco(1, 63, 18, 9, "Bateria LiPo 2S\n(J1, XT30)", cor="#fbe9e7", borda=POT, peso="bold")
    bloco(30, 63, 16, 9, "Regulador\n78M05", cor="#fbe9e7", borda=POT)
    seta((19.8, 67.5), (29.2, 67.5), "VBAT", cor=POT)
    barramento([(10, 72.8), (10, 75.5), (101, 75.5), (101, 69.8)], "VBAT", i_texto=2)
    # microcontrolador
    bloco(44, 18, 30, 34, "ATmega328P-AU\n16 MHz", cor="#dfe9f5", peso="bold", fs=11)
    seta((38, 62.2), (52, 52.8), "+5 V", cor=POT, lado=(-3.5, 0))
    # entradas
    bloco(1, 50, 26, 8, "Divisor 20k / 10k\n(R2, R3)")
    seta((10, 62.2), (10, 58.8), "", cor=POT)
    seta((27.8, 54), (43.2, 49), "A7", cor=SIN, lado=(0, 1.8))
    bloco(1, 33, 26, 11, "Barra V1 (J2)\n12 QRE1113 +\nmux 74HC4067")
    seta((43.2, 40.5), (27.8, 40.5), "S0-S3: A0-A3", cor=SIN)
    seta((27.8, 36), (43.2, 36), "saída do mux: A4", cor=SIN)
    bloco(1, 18, 26, 9, "Receptor IR KY-022\n(J6)")
    seta((27.8, 22.5), (43.2, 22.5), "A5 (interrupção)", cor=SIN)
    # serial
    bloco(30, 1, 22, 9, "Gravação (J3)\nRX, TX, DTR")
    bloco(56, 1, 22, 9, "Bluetooth HC-05 (J4)\nresistores R20 a R22")
    seta((50, 17.2), (42, 10.8), "UART", cor=SIN, duas=True, lado=(-2.2, 0), ha="right")
    seta((66, 17.2), (67, 10.8), "UART", cor=SIN, duas=True, lado=(2.2, 0), ha="left")
    # saídas
    bloco(84, 56, 34, 13, "2 drivers DRV8874\n(PH/EN, ITRIP de cerca de 4,9 A)", cor="#fbe9e7", borda=POT)
    bloco(84, 40, 34, 9, "Motores 1020 das rodas\n(M1 esquerdo, M2 direito)")
    seta((74.8, 47), (83.2, 59), "", cor=SIN)
    ax.text(78.2, 55.5, "D3/D5 (esq.)\nD4/D6 (dir.)", ha="right", va="center", fontsize=8, color=SIN,
            bbox=dict(facecolor="white", edgecolor="none", pad=0.6), zorder=3)
    seta((101, 55.2), (101, 49.8), "", cor=POT)
    bloco(84, 22, 34, 11, "Ventoinha (M3)\nmotor 1020 em VBAT,\nligado pelo AO3400A")
    seta((74.8, 30), (83.2, 27.5), "D10 (PWM)", cor=SIN, lado=(0, 1.8))
    bloco(84, 5, 34, 11, "Interface\nLEDs A/B/C: D2, D7, D13\nbotões 1/2: D11, D12")
    seta((74.8, 20), (83.2, 11), "", cor=SIN, duas=True)

    ax.text(119, 77.5, "vermelho: potência   azul: sinais", ha="right", va="top", fontsize=8, color="#555555")
    fig.tight_layout()
    fig.savefig(arq, dpi=200, facecolor=COR_FUNDO)
    plt.close(fig)
    print(f"{arq.relative_to(RAIZ)}")


def main():
    SAIDA.mkdir(parents=True, exist_ok=True)
    fig_placa(GERBER_BASE, SAIDA / "placa_base_v4.png",
              ("Face de cima", "Face de baixo (vista por baixo)"))
    fig_placa(GERBER_BARRA, SAIDA / "barra_v1.png",
              ("Face de cima", "Face de baixo (vista por baixo)"), lado_a_lado=False, tamanho=(11, 5.0))
    fig_blocos(SAIDA / "diagrama_blocos.png")


if __name__ == "__main__":
    main()
