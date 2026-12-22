"""Tema e peças comuns das imagens do perfil (estilo sci-fi, claro e escuro)."""
import html
import os

AQUI = os.path.dirname(os.path.abspath(__file__))
e = html.escape

MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,monospace"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"

TEMA = {
    "dark": dict(fundo="#070B14", card="#0B1220", linha="#1E2A3D", grade="#111C2E", tinta="#E6EDF7", mudo="#8494AB",
                 ciano="#4FE3D4", ambar="#FFB454", rosa="#FF6B9D", verde="#7EE787", roxo="#A78BFA",
                 niveis=("#101A2B", "#0F4C4A", "#13807A", "#22B8AB", "#4FE3D4")),
    "light": dict(fundo="#EAF0F8", card="#F5F8FC", linha="#C5D0E0", grade="#D9E2EE", tinta="#0B1220", mudo="#55637A",
                  ciano="#0B7C8C", ambar="#A85B00", rosa="#C2255C", verde="#1A7F37", roxo="#6D4AD6",
                  niveis=("#E1E8F2", "#B5E3E0", "#6CC7C2", "#2A9D98", "#0B7C8C")),
}


def svg(w, h, titulo, corpo, css=""):
    estilo = f"<style>{css}</style>" if css else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
            f"<title>{e(titulo)}</title>{estilo}{corpo}</svg>\n")


def painel(t, w, h, c=10):
    """Painel com dois cantos chanfrados e marcas de mira nos outros dois."""
    d = f"M.5 .5H{w - c - .5}L{w - .5} {c + .5}V{h - .5}H{c + .5}L.5 {h - c - .5}Z"
    return (f'<path d="{d}" fill="{t["card"]}" stroke="{t["linha"]}"/>'
            f'<path d="M.75 13V.75H13M{w - .75} {h - 13}V{h - .75}H{w - 13}" fill="none" stroke="{t["ciano"]}" stroke-width="1.5"/>')


def tx(x, y, s, cor, tam, peso=400, fonte=MONO, extra=""):
    return (f'<text x="{x}" y="{y}" fill="{cor}" font-family="{fonte}" font-size="{tam}" font-weight="{peso}" {extra}>'
            f"{e(str(s))}</text>")


def salvar(nome, desenha):
    for modo, t in TEMA.items():
        with open(os.path.join(AQUI, f"{nome}-{modo}.svg"), "w", encoding="utf-8") as f:
            f.write(desenha(t, modo))
