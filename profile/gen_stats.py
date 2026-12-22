#!/usr/bin/env python3
"""Gera os módulos de atividade (stats-*.svg) a partir da API do GitHub.

Uso: GH_TOKEN=... GH_USER=Billbrandao python3 profile/gen_stats.py

O GitHub Actions roda este script toda madrugada (.github/workflows/perfil-stats.yml).
Os repositórios das automações são privados: o token precisa ler Actions e conteúdo deles.
Qualquer erro da API interrompe antes de gravar, e a última versão boa continua valendo.
"""
import json
import os
import sys
import textwrap
import urllib.request
from datetime import datetime, timedelta, timezone

from tema import SANS, painel, salvar, svg, tx

BRT = timezone(timedelta(hours=-3))
# chave, repositório, arquivo do workflow, nome, o que faz, cadência
AUTOMACOES = [
    ("pouso-diaria", "Billbrandao/pouso-digital", "coleta-diaria.yml", "Coleta diária",
     "Busca os dados públicos do município para o portal de transparência.", "3 janelas por dia"),
    ("pouso-semanal", "Billbrandao/pouso-digital", "coleta-semanal.yml", "Coleta semanal",
     "Coleta mais pesada, com leitura de documentos em PDF por OCR.", "aos domingos"),
    ("sonar", "femtoinfra/sonar-femto", "collect.yml", "Coleta contínua",
     "Varre as fontes de marca e mercado que alimentam o Sonar.", "1 vez por dia"),
    ("backup", "Billbrandao/neon-backups", "backup.yml", "Backup do banco",
     "Copia papéis, esquema e dados do Postgres hospedado no Neon.", "1 vez por dia"),
]
NIVEIS = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]
CONSULTA = """query($login: String!, $cursor: String) {
  user(login: $login) {
    contributionsCollection { contributionCalendar { totalContributions
      weeks { contributionDays { date contributionCount contributionLevel } } } }
    repositories(first: 100, after: $cursor, ownerAffiliations: OWNER, isFork: false) {
      totalCount pageInfo { hasNextPage endCursor }
      nodes { languages(first: 20) { edges { size node { name } } } } }
  }
}"""


def pedir(token, caminho, dados=None):
    req = urllib.request.Request("https://api.github.com" + caminho, data=json.dumps(dados).encode() if dados else None,
                                 headers={"Authorization": f"bearer {token}", "Accept": "application/vnd.github+json",
                                          "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "perfil-stats"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def coletar(token, login):
    partes, total_repos, cursor, calendario = {}, 0, None, None
    contados = 0
    while True:
        r = pedir(token, "/graphql", {"query": CONSULTA, "variables": {"login": login, "cursor": cursor}})
        if r.get("errors"):
            raise RuntimeError(r["errors"])
        u = r["data"]["user"]
        calendario = u["contributionsCollection"]["contributionCalendar"]
        total_repos = u["repositories"]["totalCount"]
        for repo in u["repositories"]["nodes"]:
            arestas = repo["languages"]["edges"]
            if not arestas:
                continue
            contados += 1
            tam = sum(a["size"] for a in arestas)
            for a in arestas:  # média por repositório, para um projeto grande não dominar
                partes[a["node"]["name"]] = partes.get(a["node"]["name"], 0) + a["size"] / tam
        if not u["repositories"]["pageInfo"]["hasNextPage"]:
            break
        cursor = u["repositories"]["pageInfo"]["endCursor"]

    desde = (datetime.now(timezone.utc) - timedelta(days=30)).strftime("%Y-%m-%d")
    modulos, agendadas = [], 0
    for chave, repo, arquivo, nome, faz, cadencia in AUTOMACOES:
        base = f"/repos/{repo}/actions/workflows/{arquivo}/runs?event=schedule"
        rodadas = [x for x in pedir(token, base + "&per_page=14")["workflow_runs"] if x["status"] == "completed"]
        agendadas += pedir(token, base + f"&per_page=1&created=%3E%3D{desde}")["total_count"]
        modulos.append(dict(chave=chave, repo=repo.split("/")[1], nome=nome, faz=faz, cadencia=cadencia,
                            rodadas=sorted(((x["conclusion"], x["created_at"]) for x in rodadas), key=lambda r: r[1], reverse=True)))
    dias = [d for s in calendario["weeks"] for d in s["contributionDays"]]
    return dict(semanas=calendario["weeks"], contribuicoes=calendario["totalContributions"],
                dias_ativos=sum(1 for d in dias if d["contributionCount"]), repos=total_repos, agendadas=agendadas,
                modulos=modulos, linguagens=[(n, p / contados) for n, p in sorted(partes.items(), key=lambda i: -i[1])[:5]] if contados else [])


CSS_LED = "@media (prefers-reduced-motion:no-preference){.led{animation:led 1.6s steps(1) infinite}}@keyframes led{60%{opacity:.25}}"


def modulo(i, m):
    ok = [c == "success" for c, _ in m["rodadas"]]
    estado = ("SEM DADOS", "mudo") if not ok else (("ONLINE", "verde") if ok[0] else ("FALHA", "rosa"))
    quando = datetime.fromisoformat(m["rodadas"][0][1].replace("Z", "+00:00")).astimezone(BRT).strftime("%d/%m %H:%M BRT") if ok else "sem execuções"

    def desenha(t, modo):
        w, h = 412, 172
        c = painel(t, w, h) + tx(18, 26, f"MOD-0{i} // {m['repo']}", t["mudo"], 10.5, extra='letter-spacing="1"')
        c += f'<circle class="led" cx="{w - 22}" cy="22" r="4" fill="{t[estado[1]]}"/>'
        c += tx(w - 32, 26, estado[0], t[estado[1]], 10.5, 600, extra='text-anchor="end" letter-spacing="1"')
        c += tx(18, 54, m["nome"], t["tinta"], 17, 700, SANS)
        for j, l in enumerate(textwrap.wrap(m["faz"], 54)[:2]):
            c += tx(18, 75 + j * 17, l, t["mudo"], 13, 400, SANS)
        c += tx(18, 120, "CADÊNCIA", t["mudo"], 10.5, extra='letter-spacing="1"') + tx(96, 120, m["cadencia"], t["tinta"], 11.5)
        c += tx(18, 138, "ÚLTIMA", t["mudo"], 10.5, extra='letter-spacing="1"') + tx(96, 138, quando, t["tinta"], 11.5)
        for j, bom in enumerate(reversed(ok)):  # a mais antiga à esquerda
            c += f'<rect x="{18 + j * 11}" y="148" width="8" height="10" rx="1" fill="{t["ciano"] if bom else t["rosa"]}"/>'
        if ok:
            c += tx(w - 18, 157, f"{sum(ok)}/{len(ok)} ok", t["ciano"], 11, extra='text-anchor="end"')
        return svg(w, h, f"{m['nome']} ({m['repo']}): {estado[0].lower()}, última execução {quando}, {sum(ok)} de {len(ok)} sem erro.", c, CSS_LED)

    salvar(f"stats-mod-{m['chave']}", desenha)


def mapa(d):
    def desenha(t, modo):
        w, h, passo = 828, 150, 14.6
        c = painel(t, w, h) + tx(18, 26, "MAPA DE CONTRIBUIÇÕES // 12 MESES", t["mudo"], 10.5, extra='letter-spacing="1"')
        c += tx(w - 18, 26, f"{d['contribuicoes']} no período", t["ciano"], 11, extra='text-anchor="end"')
        for i, semana in enumerate(d["semanas"][-53:]):
            for dia in semana["contributionDays"]:
                dow = (datetime.fromisoformat(dia["date"]).weekday() + 1) % 7
                cor = t["niveis"][NIVEIS.index(dia["contributionLevel"])]
                c += f'<rect x="{26 + i * passo:.1f}" y="{40 + dow * 14}" width="11" height="11" rx="2" fill="{cor}"/>'
        return svg(w, h, f"Mapa de contribuições: {d['contribuicoes']} nos últimos 12 meses.", c)

    salvar("stats-mapa", desenha)


def totais(d):
    linhas = [("Contribuições, 12 meses", d["contribuicoes"]), ("Dias ativos, 12 meses", d["dias_ativos"]),
              ("Repositórios", d["repos"]), ("Automações monitoradas", len(d["modulos"])),
              ("Execuções agendadas, 30 dias", d["agendadas"])]

    def desenha(t, modo):
        w, h = 412, 206
        c = painel(t, w, h) + tx(18, 26, "TOTAIS", t["mudo"], 10.5, extra='letter-spacing="1"')
        for i, (rot, val) in enumerate(linhas):
            y = 58 + i * 30
            c += tx(18, y, rot, t["mudo"], 13.5, 400, SANS) + tx(w - 18, y, val, t["tinta"], 14, 700, extra='text-anchor="end"')
            c += f'<path d="M18 {y + 10}H{w - 18}" stroke="{t["linha"]}" stroke-dasharray="2 4"/>'
        return svg(w, h, "Totais. " + ". ".join(f"{r}: {v}" for r, v in linhas) + ".", c)

    salvar("stats-totais", desenha)


def linguagens(d):
    def desenha(t, modo):
        w, h = 412, 206
        c = painel(t, w, h) + tx(18, 26, "LINGUAGENS // MÉDIA POR REPOSITÓRIO", t["mudo"], 10.5, extra='letter-spacing="1"')
        topo = d["linguagens"][0][1] if d["linguagens"] else 1
        for i, (nome, parte) in enumerate(d["linguagens"]):
            y = 58 + i * 30
            c += tx(18, y, nome, t["tinta"], 13.5, 500, SANS)
            c += f'<rect x="140" y="{y - 10}" width="200" height="8" rx="1" fill="{t["niveis"][0]}"/>'
            c += f'<rect x="140" y="{y - 10}" width="{200 * parte / topo:.1f}" height="8" rx="1" fill="{t["ciano"]}"/>'
            c += tx(w - 18, y, f"{parte * 100:.0f}%", t["mudo"], 12, extra='text-anchor="end"')
        return svg(w, h, "Linguagens: " + ", ".join(f"{n} {p * 100:.0f}%" for n, p in d["linguagens"]) + ".", c)

    salvar("stats-linguagens", desenha)


if __name__ == "__main__":
    token, login = os.environ.get("GH_TOKEN"), os.environ.get("GH_USER", "Billbrandao")
    if not token:
        sys.exit("Defina GH_TOKEN.")
    dados = coletar(token, login)  # se a API falhar, nada é gravado
    for i, m in enumerate(dados["modulos"], 1):
        modulo(i, m)
    mapa(dados)
    totais(dados)
    linguagens(dados)
    print(f"módulos de atividade gerados: {dados['contribuicoes']} contribuições, {dados['agendadas']} execuções agendadas em 30 dias")
