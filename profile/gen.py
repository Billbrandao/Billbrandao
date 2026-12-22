#!/usr/bin/env python3
"""Gera as imagens fixas do perfil, o README.md e a previa.html.
Uso: python3 profile/gen.py  (edite CONTEUDO abaixo e rode de novo).
Os módulos de atividade (stats-*.svg) vêm de profile/gen_stats.py."""
import math
import os
import re
import textwrap

from tema import AQUI, MONO, SANS, e, painel, salvar, svg, tx

RAIZ = os.path.dirname(AQUI)
VERSAO = int(__import__('time').time())

# ---------------------------------------------------------------- CONTEUDO
NOME = "BILL BRANDÃO"
PAPEL = "service designer · entusiasta de IA · educador"
LINHA = "terráqueo · mamífero · latino-americano · mineiro · virginiano · chocólatra³"
RODAPE = "POUSO ALEGRE, MG · UTC-3 · NA FEMTO DESDE 2022 · COM TECNOLOGIA DESDE 1994"
LINKS = [("linkedin", "LinkedIn", "https://www.linkedin.com/in/billbrandao"),
         ("artigos", "Artigos", "https://www.linkedin.com/in/billbrandao/recent-activity/articles/"),
         ("femto", "femto design", "https://www.linkedin.com/company/femto-design/")]
SOBRE = ("Sou o Bill (Fábio Brandão), **service designer na femto**, em Pouso Alegre, Minas Gerais. Pesquiso usos de "
         "inteligência artificial e construo ferramentas com ela, da jornada do usuário ao deploy. Antes disso foram "
         "17 anos de TI, depois comunicação, coordenação de um programa educacional e aulas de cinema e fotografia.")
CARTOES = [("agora", "AGORA", "Service Designer na femto, desde 2022: pesquisa, inovação e IA."),
           ("antes", "ANTES", "TI por 17 anos, comunicação, educação, cinema e fotografia."),
           ("base", "BASE", "Pouso Alegre, Minas Gerais, Brasil. Trabalho remoto."),
           ("escrevo", "ESCREVO", "Artigos sobre IA, ética e filosofia: Aristóteles, Arendt, Jonas.")]
TELEMETRIA = [("tecnologia", "32", "anos", "com tecnologia, desde 1994"),
              ("femto", "4+", "anos", "de service design na femto"),
              ("oficinas", "300", "pessoas", "em oficinas e mostras de cinema e fotografia")]
PROJETOS = [
    ("pouso-digital", "Pouso Digital", "Portal de transparência simplificado do município de Pouso Alegre (MG).", "TypeScript · coleta agendada"),
    ("sonar", "Sonar femto", "Plataforma de inteligência de marca e mercado em tempo real.", "Python · coleta agendada"),
    ("presenca", "Controle de presença", "Sistema de controle de presença em reuniões.", "Next.js · Neon · Drizzle"),
    ("mural", "Mural de fechamento 2026", "Mural ao vivo de fim de ano: polaroids e post-its colados mês a mês, do celular para o telão.", "Vite · Supabase · Vercel"),
    ("studio", "Studio Anna Rigotti", "Criação de posts para Instagram com IA, texto e arte.", "TypeScript · IA"),
    ("microlaudo", "Microlaudo", "Sistema para gerar laudos de microscopia.", "TypeScript"),
]
STACK = ["TypeScript", "Next.js", "Python", "PostgreSQL", "Supabase", "Neon", "Vercel", "GitHub Actions", "Figma", "Claude Code"]
# (chave, numero, titulo acessivel, comando em pedacos: (texto, tipo)); tipos: cmd, flag, arg
SECOES = [
    ("sobre", "01", "Sobre", [("whoami", "cmd")]),
    ("telemetria", "02", "Telemetria", [("cat", "cmd"), (" telemetria.log", "arg")]),
    ("projetos", "03", "Projetos", [("ls", "cmd"), (" -la", "flag"), (" projetos/", "arg")]),
    ("automacoes", "04", "Automações", [("crontab", "cmd"), (" -l", "flag")]),
    ("atividade", "05", "Atividade", [("git", "cmd"), (" log", "arg"), (" --stat", "flag")]),
    ("stack", "06", "Stack", [("cat", "cmd"), (" stack.txt", "arg")]),
    ("contato", "07", "Contato", [("ping", "cmd"), (" bill", "arg")]),
]
NOTA_AUTOMACOES = ("Estes módulos mostram coletas e backups que rodam sozinhos nos meus projetos. Um script em Python, "
                   "executado pelo GitHub Actions toda madrugada, lê o estado de cada um e redesenha os painéis.")
CONTATO = "Quer conversar sobre design de serviço, IA ou algum projeto daqui? Me chame no [LinkedIn](https://www.linkedin.com/in/billbrandao)."
AUTOMACOES = ["pouso-diaria", "pouso-semanal", "sonar", "backup"]  # mesmas chaves de gen_stats.py


# ----------------------------------------------------------------- BANNER
CSS_BANNER = (
    "@media (prefers-reduced-motion:no-preference){"
    ".in{animation:sobe 900ms cubic-bezier(.23,1,.32,1) both}.a{--y:10px}.b{--y:14px;animation-delay:90ms}"
    ".c{--y:8px;animation-delay:180ms}.d{--y:6px;animation-delay:260ms}"
    ".s1{animation:orb 16s linear infinite}.s2{animation:orb 31s linear infinite reverse}"
    ".pisca{animation:pisca 3.6s ease-in-out infinite alternate}.led{animation:led 1.6s steps(1) infinite}"
    ".pulso{animation:pulso 2.4s ease-out infinite;transform-box:fill-box;transform-origin:center}"
    ".varre{animation:varre 7s linear infinite}}"
    ".s1{offset-path:path('M-96 0a96 30 0 1 0 192 0a96 30 0 1 0 -192 0');offset-distance:20%}"
    ".s2{offset-path:path('M-128 0a128 46 0 1 0 256 0a128 46 0 1 0 -256 0');offset-distance:62%}"
    "@keyframes sobe{from{opacity:0;transform:translateY(var(--y))}}"
    "@keyframes orb{from{offset-distance:0%}to{offset-distance:100%}}"
    "@keyframes pisca{from{opacity:.25}}@keyframes led{60%{opacity:.25}}"
    "@keyframes pulso{from{transform:scale(.4);opacity:.9}to{transform:scale(2.4);opacity:0}}"
    "@keyframes varre{from{transform:translateY(-60px)}to{transform:translateY(300px)}}"
)


def banner(t, modo):
    w, h, cx, cy, r = 828, 280, 640, 132, 46
    forma = f"M0 0H{w - 14}L{w} 14V{h}H14L0 {h - 14}Z"
    c = [f'<defs><clipPath id="k"><path d="{forma}"/></clipPath>'
         f'<linearGradient id="v" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t["ciano"]}" stop-opacity="0"/>'
         f'<stop offset="1" stop-color="{t["ciano"]}" stop-opacity=".1"/></linearGradient></defs>',
         f'<g clip-path="url(#k)"><rect width="{w}" height="{h}" fill="{t["fundo"]}"/>']
    grade = "".join(f"M{x} 0V{h}" for x in range(36, w, 36)) + "".join(f"M0 {y}H{w}" for y in range(28, h, 36))
    c.append(f'<path d="{grade}" stroke="{t["grade"]}" fill="none"/>')
    s = 11
    for i in range(54 if modo == "dark" else 22):
        s = (s * 1103515245 + 12345) % 2147483648
        x = s % w
        s = (s * 1103515245 + 12345) % 2147483648
        y = s % h
        c.append(f'<circle class="pisca" style="animation-delay:{(i * 410) % 3600}ms" cx="{x}" cy="{y}" r="{0.6 + (i % 3) * 0.35:.2f}" fill="{t["tinta"] if modo == "dark" else t["mudo"]}"/>')
    # o globo em arame, as orbitas e o ponto de Pouso Alegre
    k = f'stroke="{t["ciano"]}" fill="none"'
    c.append(f'<g transform="translate({cx} {cy})">'
             f'<g transform="rotate(-18)"><ellipse rx="96" ry="30" {k} stroke-opacity=".45" stroke-dasharray="2 6"/><circle class="s1" r="3.5" fill="{t["ambar"]}"/></g>'
             f'<g transform="rotate(12)"><ellipse rx="128" ry="46" {k} stroke-opacity=".28" stroke-dasharray="1 7"/><rect class="s2" x="-3" y="-3" width="6" height="6" fill="{t["tinta"]}"/></g>'
             f'<circle r="{r}" fill="{t["fundo"]}" {k[:-11]} stroke-width="1.4"/>'
             f'<g {k} stroke-opacity=".55"><ellipse rx="{r * .36:.1f}" ry="{r}"/><ellipse rx="{r * .74:.1f}" ry="{r}"/><path d="M0 {-r}V{r}"/>'
             f'<ellipse rx="{r}" ry="9"/><ellipse cy="-19" rx="{math.sqrt(r * r - 361):.1f}" ry="6.5"/><ellipse cy="19" rx="{math.sqrt(r * r - 361):.1f}" ry="6.5"/></g>'
             f'<circle class="pulso" cx="-11" cy="15" r="5" fill="none" stroke="{t["rosa"]}"/><circle cx="-11" cy="15" r="2.6" fill="{t["rosa"]}"/>'
             f'<path d="M-11 15L44 84H150" fill="none" stroke="{t["rosa"]}" stroke-opacity=".8"/>'
             f'{tx(52, 78, "POUSO ALEGRE", t["rosa"], 10, 600, extra="letter-spacing=\"1\"")}'
             f'{tx(52, 98, "22.23°S 45.94°W", t["mudo"], 10)}'
             f'<path d="M{-r - 14} 0H{-r - 6}M{r + 6} 0H{r + 14}M0 {-r - 14}V{-r - 6}M0 {r + 6}V{r + 14}" stroke="{t["ciano"]}"/>'
             f'{tx(r + 22, -r - 8, "TERRA // SOL-3", t["mudo"], 10, extra="letter-spacing=\"1\"")}</g>')
    c.append(f'<rect class="varre" width="{w}" height="60" fill="url(#v)"/></g>')
    c.append(f'<path d="M.75 22V.75H22M{w - .75} {h - 22}V{h - .75}H{w - 22}" fill="none" stroke="{t["ciano"]}" stroke-width="1.5"/>')
    c.append(f'<g class="in a"><circle class="led" cx="46" cy="44" r="4" fill="{t["verde"]}"/>'
             f'{tx(58, 48, "ONLINE  //  ID BILLBRANDAO  //  PERFIL v2", t["mudo"], 11, extra="letter-spacing=\"1\" xml:space=\"preserve\"")}</g>')
    c.append(f'<g class="in b">{tx(40, 124, NOME, t["tinta"], 52, 800, SANS, "letter-spacing=\"1\"")}</g>')
    c.append(f'<g class="in c">{tx(42, 156, PAPEL, t["ciano"], 15, 600)}</g>')
    c.append(f'<g class="in d">{tx(42, 184, LINHA, t["mudo"], 11.5)}'
             f'<path d="M42 232H420" stroke="{t["linha"]}"/>{tx(42, 252, RODAPE, t["ambar"], 10, extra="letter-spacing=\"1\"")}</g>')
    return svg(w, h, f"Bill Brandão. {PAPEL}. {LINHA}.", "".join(c), CSS_BANNER)


# --------------------------------------------------- TITULOS DIGITADOS
def secao(t, num, titulo, pedacos):
    tam, lc, dur = 18, 10.8, 7.0
    prompt = [(f"{num} ", t["mudo"], 400), ("bill", t["verde"], 700), ("@", t["mudo"], 400), ("terra", t["ciano"], 400),
              (":", t["mudo"], 400), ("~", t["roxo"], 400), ("$ ", t["ambar"], 400)]
    x0 = sum(len(s) for s, _, _ in prompt) * lc
    cmd = "".join(s for s, _ in pedacos)
    n, wc = len(cmd), len(cmd) * lc
    ini, fim = 9, 9 + min(n * 1.4, 34)
    cores = {"cmd": (t["tinta"], 700), "flag": (t["ambar"], 400), "arg": (t["ciano"], 400)}
    span = lambda s, cor, peso: f'<tspan fill="{cor}" font-weight="{peso}">{e(s)}</tspan>'
    base = f'font-family="{MONO}" font-size="{tam}" xml:space="preserve"'
    some, tudo = "clip-path:inset(-20% 100% -20% 0)", "clip-path:inset(-20% 0 -20% 0)"
    css = ("@media (prefers-reduced-motion:no-preference){"
           f".dg{{animation:dg {dur}s linear infinite}}.cu{{animation:mv {dur}s linear infinite,pk 1.1s steps(1) infinite}}}}"
           f"@keyframes dg{{0%{{{some}}}{ini}%{{{some};animation-timing-function:steps({n})}}{fim:.1f}%{{{tudo}}}"
           f"96%{{{tudo};animation-timing-function:steps({n})}}100%{{{some}}}}}"
           f"@keyframes mv{{0%{{transform:translateX(0)}}{ini}%{{transform:translateX(0);animation-timing-function:steps({n})}}"
           f"{fim:.1f}%{{transform:translateX({wc:.1f}px)}}96%{{transform:translateX({wc:.1f}px);animation-timing-function:steps({n})}}"
           f"100%{{transform:translateX(0)}}}}@keyframes pk{{65%{{opacity:0}}}}")
    corpo = (f'<text x="0" y="21" textLength="{x0:.1f}" {base}>' + "".join(span(*p) for p in prompt) + "</text>"
             + f'<text class="dg" x="{x0:.1f}" y="21" textLength="{wc:.1f}" {base}>' + "".join(span(s, *cores[k]) for s, k in pedacos) + "</text>"
             + f'<rect class="cu" x="{x0 + 3:.1f}" y="5" width="9" height="20" rx="1" fill="{t["verde"]}" transform="translate({wc:.1f} 0)"/>')
    return svg(456, 30, f"{titulo}: {cmd}", corpo, css)


# ---------------------------------------------------------------- PEÇAS
def link(t, rotulo):
    return svg(273, 50, rotulo, painel(t, 273, 50, 8) + tx(18, 30, "> " + rotulo, t["tinta"], 14, 600)
               + tx(255, 31, "↗", t["ciano"], 15, extra='text-anchor="end"'))


def cartao(t, rotulo, valor):
    c = painel(t, 412, 88) + tx(18, 27, "// " + rotulo, t["ciano"], 11, 600, extra='letter-spacing="1"')
    for i, l in enumerate(textwrap.wrap(valor, 48)[:2]):
        c += tx(18, 51 + i * 20, l, t["tinta"], 14.5, 500, SANS)
    return svg(412, 88, f"{rotulo}: {valor}", c)


def medida(t, i, valor, unidade, rotulo):
    c = painel(t, 273, 112) + tx(18, 26, f"TLM-0{i}", t["mudo"], 10.5, extra='letter-spacing="1"')
    c += (f'<text x="18" y="68" font-family="{SANS}"><tspan fill="{t["tinta"]}" font-size="38" font-weight="800">{e(valor)}</tspan>'
          f'<tspan fill="{t["ciano"]}" font-size="14" font-weight="600" dx="6" font-family="{MONO}">{e(unidade)}</tspan></text>')
    for j, l in enumerate(textwrap.wrap(rotulo, 32)[:2]):
        c += tx(18, 88 + j * 16, l, t["mudo"], 12.5, 400, SANS)
    return svg(273, 112, f"{valor} {unidade} {rotulo}", c)


def projeto(t, i, titulo, desc, tags):
    c = painel(t, 412, 146) + tx(18, 26, f"PRJ-0{i}", t["mudo"], 10.5, extra='letter-spacing="1"')
    c += tx(394, 26, "PRIVADO", t["ambar"], 10, extra='text-anchor="end" letter-spacing="1"')
    c += tx(18, 54, titulo, t["tinta"], 17, 700, SANS)
    for j, l in enumerate(textwrap.wrap(desc, 54)[:3]):
        c += tx(18, 76 + j * 18, l, t["mudo"], 13, 400, SANS)
    c += tx(18, 130, tags, t["ciano"], 11)
    return svg(412, 146, f"{titulo}. {desc} {tags}. Repositório privado.", c)


def selo(t, nome):
    return svg(100, 34, nome, '<path d="M.5 .5H93.5L99.5 6.5V33.5H6.5L.5 27.5Z" '
               f'fill="{t["card"]}" stroke="{t["linha"]}"/>' + tx(50, 21.5, nome, t["tinta"], 11.5, 600, SANS, 'text-anchor="middle"'))


def slug(s):
    return "".join(ch for ch in s.lower().replace(" ", "-") if ch.isalnum() or ch == "-")


def gerar():
    salvar("banner", banner)
    for chave, num, titulo, pedacos in SECOES:
        salvar(f"secao-{chave}", lambda t, m, a=(num, titulo, pedacos): secao(t, *a))
    for chave, rot, _ in LINKS:
        salvar(f"link-{chave}", lambda t, m, r=rot: link(t, r))
    for chave, rot, val in CARTOES:
        salvar(f"sobre-{chave}", lambda t, m, a=(rot, val): cartao(t, *a))
    for i, (chave, *resto) in enumerate(TELEMETRIA, 1):
        salvar(f"tlm-{chave}", lambda t, m, a=(i, *resto): medida(t, *a))
    for i, (chave, *resto) in enumerate(PROJETOS, 1):
        salvar(f"projeto-{chave}", lambda t, m, a=(i, *resto): projeto(t, *a))
    for s in STACK:
        salvar(f"stack-{slug(s)}", lambda t, m, n=s: selo(t, n))


# ------------------------------------------------------- README e PRÉVIA
def img(nome, larg, alt, modo=None):
    if modo:
        return f'<img src="profile/{nome}-{modo}.svg?v={VERSAO}" width="{larg}" alt="{e(alt)}">'  # ?v= fura o cache só na prévia
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="profile/{nome}-dark.svg">'
            f'<img src="profile/{nome}-light.svg" width="{larg}" alt="{e(alt)}"></picture>')


def md(s):
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", e(s, quote=False))
    return re.sub(r"\[(.+?)\]\((.+?)\)", r'<a href="\2">\1</a>', s)


def corpo(modo=None):
    h2 = (lambda x: f"<h2>{x}</h2>") if modo else (lambda x: f"## {x}")
    par = (lambda x: f"<p>{md(x)}</p>") if modo else (lambda x: x)
    grupo = lambda itens: "<p>\n" + "\n".join(itens) + "\n</p>"
    sec = {c: h2(img(f"secao-{c}", 456, f"{r}: " + "".join(s for s, _ in p), modo)) for c, _, r, p in SECOES}
    b = [f"<p>{img('banner', 828, f'Bill Brandão. {PAPEL}.', modo)}</p>",
         grupo(f'<a href="{u}">{img(f"link-{c}", 273, r, modo)}</a>' for c, r, u in LINKS),
         sec["sobre"], par(SOBRE), grupo(img(f"sobre-{c}", 412, f"{r}: {v}", modo) for c, r, v in CARTOES),
         sec["telemetria"], grupo(img(f"tlm-{c}", 273, f"{v} {u} {r}", modo) for c, v, u, r in TELEMETRIA),
         sec["projetos"], grupo(img(f"projeto-{c}", 412, f"{n}. {d} {g}.", modo) for c, n, d, g in PROJETOS),
         sec["automacoes"], par(NOTA_AUTOMACOES),
         grupo(img(f"stats-mod-{c}", 412, f"Estado da automação {c}", modo) for c in AUTOMACOES),
         sec["atividade"],
         grupo([img("stats-mapa", 828, "Mapa de contribuições no GitHub nos últimos 12 meses", modo),
                img("stats-totais", 412, "Totais de contribuições, repositórios e execuções agendadas", modo),
                img("stats-linguagens", 412, "Linguagens mais usadas nos repositórios", modo)]),
         sec["stack"], grupo(img(f"stack-{slug(s)}", 100, s, modo) for s in STACK),
         sec["contato"], par(CONTATO)]
    return "\n\n".join(b) + "\n"


PREVIA = """<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>Prévia do perfil</title><style>
body{margin:0;font:16px/1.5 -apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif}
section{padding:32px 0}.gh{width:830px;margin:0 auto}.gh img{max-width:100%;vertical-align:middle}
.gh h2{border-bottom:1px solid;padding-bottom:.3em;margin:24px 0 16px}.gh p{margin:0 0 16px}
.dark{background:#0d1117;color:#f0f6fc}.dark h2{border-color:#3d444d}.dark a{color:#4493f8}
.light{background:#fff;color:#1f2328}.light h2{border-color:#d1d9e0}.light a{color:#0969da}
.rot{font:12px ui-monospace,monospace;opacity:.6;width:830px;margin:0 auto 12px}
</style></head><body>
<section class="dark" id="escuro"><div class="rot">tema escuro do GitHub</div><div class="gh">__DARK__</div></section>
<section class="light" id="claro"><div class="rot">tema claro do GitHub</div><div class="gh">__LIGHT__</div></section>
</body></html>
"""

if __name__ == "__main__":
    gerar()
    with open(os.path.join(RAIZ, "README.md"), "w", encoding="utf-8") as f:
        f.write(corpo())
    with open(os.path.join(RAIZ, "previa.html"), "w", encoding="utf-8") as f:
        f.write(PREVIA.replace("__DARK__", corpo("dark")).replace("__LIGHT__", corpo("light")))
    print("imagens fixas, README.md e previa.html gerados")
