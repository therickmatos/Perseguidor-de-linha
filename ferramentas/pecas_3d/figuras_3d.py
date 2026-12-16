#!/usr/bin/env python3
"""Figuras do preview 3D do perseguidor RUSH - Dreamcast (mecânica/preview_3d/).

Abre o visualizador (index.html) num Chromium sem janela, tira as 4 vistas e
monta a imagem unica 2x2, sem textos:
    vista_3-4.jpg, vista_explodida_por_material.jpg, vista_cima.jpg,
    vista_baixo.jpg e rush_dreamcast_4_vistas.jpg

Rodar depois do modelo_3d.py (usa o rush_dreamcast_v4.glb ja gerado):
    pip install playwright pillow scipy
    playwright install chromium
    python3 ferramentas/pecas_3d/figuras_3d.py

Opcoes:
    --so-montar      so refaz a imagem 2x2 a partir dos vista_*.jpg que ja existem
    --three PASTA    usa uma copia local do three@0.160.0 (pasta "package" do
                     `npm pack three@0.160.0`) em vez do cdn.jsdelivr.net, para
                     rodar sem acesso ao CDN
    --chromium ARQ   executavel do Chromium, se nao for o do `playwright install`

Copiado do figuras_3d.py do seguidor RUSH - SATURN (therickmatos/Seguidor-de-linha).
Licenca: AGPL-3.0, como o resto do repositorio (derivado do EVA-RT, EXOTIC TEAM MX).
"""
import argparse
import functools
import io
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

RAIZ = Path(__file__).resolve().parents[2]
PASTA = RAIZ / "mecânica" / "preview_3d"
GLB = "rush_dreamcast_v4.glb"

# janela de 1600 x 1000 com escala 2: cada vista sai com 3200 x 2000 px
LARGURA, ALTURA, ESCALA = 1600, 1000, 2

# (arquivo, comandos JS rodados na pagina depois que o modelo carrega)
# limpo() esconde titulo, painel e botoes; as outras funcoes sao as do index.html
VISTAS = [
    ("vista_3-4.jpg", ["limpo()", "vista('perspectiva')"]),
    ("vista_explodida_por_material.jpg",
     ["limpo()", "setExplode(1)", "setMaterial(true)", "vista('tras')"]),
    ("vista_cima.jpg", ["limpo()", "vista('cima')"]),
    # de baixo a camera ve o fundo da cena por tras do chao (que so tem a face de
    # cima), mais escuro que o chao iluminado das outras vistas: igualar a cor
    ("vista_baixo.jpg",
     ["limpo()", "vista('baixo')",
      "_dbg.cena.background = new _dbg.THREE.Color('#2b2c2e')"]),
]

# imagem 2x2: quadros de 1600 x 1000, separados por 8 px da cor do fundo
QUADRO_L, QUADRO_A, VAO, FUNDO = 1600, 1000, 8, (14, 15, 16)
SAIDA_2X2 = "rush_dreamcast_4_vistas.jpg"

THREE_CDN = "https://cdn.jsdelivr.net/npm/three@0.160.0/"


def servidor(pasta):
    """Servidor HTTP local da pasta (o navegador nao le o .glb aberto direto do disco)."""
    class Quieto(SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    srv = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quieto, directory=str(pasta)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def capturar(three_local=None, chromium=None):
    from playwright.sync_api import sync_playwright

    srv = servidor(PASTA)
    url = f"http://127.0.0.1:{srv.server_address[1]}/index.html"
    # WebGL por software (SwiftShader): funciona sem placa de video, inclusive em servidor
    args = ["--use-gl=angle", "--use-angle=swiftshader",
            "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"]
    try:
        with sync_playwright() as p:
            nav = p.chromium.launch(args=args, executable_path=chromium)
            for arquivo, comandos in VISTAS:
                pag = nav.new_page(viewport={"width": LARGURA, "height": ALTURA},
                                   device_scale_factor=ESCALA)
                pag.on("pageerror", lambda e: print("  erro na pagina:", e))
                if three_local:
                    def local(rota):
                        rel = rota.request.url.split("three@0.160.0/")[1]
                        rota.fulfill(path=str(Path(three_local) / rel),
                                     content_type="text/javascript")
                    pag.route(THREE_CDN + "**", local)
                pag.goto(url)
                pag.wait_for_function("window.pronto === true", timeout=180_000)
                for c in comandos:
                    pag.evaluate(c)
                pag.wait_for_timeout(1500)          # fim da animacao da camera
                png = pag.screenshot(timeout=300_000)
                Image.open(io.BytesIO(png)).convert("RGB").save(
                    PASTA / arquivo, quality=88, optimize=True)
                pag.close()
                print("  " + arquivo)
            nav.close()
    finally:
        srv.shutdown()


def recorte(im):
    """Enquadra o robo: caixa do que difere do fundo + 10 % de margem, na proporcao do quadro."""
    a = np.asarray(im).astype(int)
    L, A = im.size
    fundo = np.median(a[::40, ::40].reshape(-1, 3), axis=0)
    m = ndimage.binary_opening(np.abs(a - fundo).sum(2) > 60, iterations=3)
    ys, xs = np.nonzero(m)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    w, h = (x1 - x0) * 1.10, (y1 - y0) * 1.10
    if w / h < QUADRO_L / QUADRO_A:
        w = h * QUADRO_L / QUADRO_A
    else:
        h = w * QUADRO_A / QUADRO_L
    # o recorte nao pode sair da imagem (senao aparece borda preta)
    if w > L:
        w, h = L, L * QUADRO_A / QUADRO_L
    if h > A:
        h, w = A, A * QUADRO_L / QUADRO_A
    esq = min(max(cx - w / 2, 0), L - w)
    topo = min(max(cy - h / 2, 0), A - h)
    return im.crop((int(esq), int(topo), int(esq + w), int(topo + h))).resize(
        (QUADRO_L, QUADRO_A), Image.LANCZOS)


def montar():
    out = Image.new("RGB", (2 * QUADRO_L + VAO, 2 * QUADRO_A + VAO), FUNDO)
    for k, (arquivo, _) in enumerate(VISTAS):
        q = recorte(Image.open(PASTA / arquivo).convert("RGB"))
        out.paste(q, ((k % 2) * (QUADRO_L + VAO), (k // 2) * (QUADRO_A + VAO)))
    out.save(PASTA / SAIDA_2X2, quality=90, optimize=True)
    print(f"  {SAIDA_2X2} ({out.size[0]} x {out.size[1]} px)")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--so-montar", action="store_true",
                    help="so refaz a imagem 2x2 com os vista_*.jpg existentes")
    ap.add_argument("--three", metavar="PASTA", help="copia local do three@0.160.0")
    ap.add_argument("--chromium", metavar="ARQ", help="executavel do Chromium")
    o = ap.parse_args()
    if not o.so_montar:
        if not (PASTA / GLB).exists():
            raise SystemExit(f"falta o {GLB}: rode antes o modelo_3d.py")
        print("vistas (cada uma leva de 30 s a alguns minutos com WebGL por software):")
        capturar(o.three, o.chromium)
    print("imagem 2x2:")
    montar()


if __name__ == "__main__":
    main()
