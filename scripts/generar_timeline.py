"""Genera assets/timeline.svg: líneas de código añadidas y borradas por trimestre.

Solo cuenta los commits que GitHub atribuye a USUARIO en repositorios públicos.
"""
import json
import os
import subprocess
import tempfile
import urllib.error
import urllib.request
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

USUARIO = os.environ.get("USUARIO", "EZcarrosxd")
# Repositorios de otras cuentas en los que también has trabajado
REPOS_EXTRA = ["aleon30/Matematica-Computacional"]
SALIDA = Path(__file__).resolve().parent.parent / "assets" / "timeline.svg"

LENGUAJES = {
    ".py": ("Python", "#3572a5"),
    ".cpp": ("C++", "#f34b7d"), ".cc": ("C++", "#f34b7d"),
    ".hpp": ("C++", "#f34b7d"), ".h": ("C++", "#f34b7d"),
    ".js": ("JavaScript", "#f1e05a"), ".mjs": ("JavaScript", "#f1e05a"),
    ".ts": ("TypeScript", "#3178c6"),
    ".html": ("HTML", "#e34c26"),
    ".css": ("CSS", "#8b5cf6"),
    ".rs": ("Rust", "#dea584"),
    ".sql": ("SQL", "#e38c00"),
}
IGNORAR = {"node_modules", "vendor", "dist", "build", "venv", ".venv"}


def api(ruta):
    """Recorre todas las páginas de una consulta a la API de GitHub."""
    pagina = 1
    while True:
        union = "&" if "?" in ruta else "?"
        peticion = urllib.request.Request(
            f"https://api.github.com{ruta}{union}per_page=100&page={pagina}",
            headers={"Accept": "application/vnd.github+json"},
        )
        if token := os.environ.get("GITHUB_TOKEN"):
            peticion.add_header("Authorization", f"Bearer {token}")
        with urllib.request.urlopen(peticion, timeout=30) as respuesta:
            elementos = json.load(respuesta)
        yield from elementos
        if len(elementos) < 100:
            return
        pagina += 1


def contar(carpeta, mios, vistos, totales):
    """Suma en totales las líneas de los commits cuyo hash está en mios."""
    registro = subprocess.run(
        ["git", "-C", carpeta, "-c", "core.quotepath=off", "log", "--no-merges",
         "--numstat", "--format=@%H %cs"],
        check=True, capture_output=True, text=True, errors="replace",
    ).stdout
    trimestre = None
    for linea in registro.splitlines():
        if linea.startswith("@"):
            sha, fecha = linea[1:].split()
            trimestre = None
            if sha in mios and sha not in vistos:
                vistos.add(sha)
                trimestre = (int(fecha[:4]), (int(fecha[5:7]) - 1) // 3 + 1)
        elif linea and trimestre:
            mas, menos, ruta = linea.split("\t", 2)
            lenguaje = LENGUAJES.get(Path(ruta.rstrip("}")).suffix.lower())
            if mas == "-" or not lenguaje or IGNORAR & set(ruta.split("/")) or ".min." in ruta:
                continue
            totales[lenguaje][trimestre][0] += int(mas)
            totales[lenguaje][trimestre][1] += int(menos)


def dibujar(totales):
    usados = [t for por_trimestre in totales.values() for t in por_trimestre]
    if not usados:
        raise SystemExit("No se encontraron commits; se conserva el gráfico anterior.")
    indice = lambda t: t[0] * 4 + t[1] - 1
    ultimo = max(map(indice, usados))
    primero = min(min(map(indice, usados)), ultimo - 3)
    periodos = [(i // 4, i % 4 + 1) for i in range(primero, ultimo + 1)]

    fondo, tinta = "#2a170a", "#f4e4b8"
    plt.rcParams.update({"text.color": tinta, "axes.labelcolor": tinta,
                         "xtick.color": tinta, "ytick.color": tinta,
                         "axes.edgecolor": "#c9a961", "svg.hashsalt": "perfil"})
    figura, ejes = plt.subplots(figsize=(10, 4.6), facecolor=fondo)
    ejes.set_facecolor(fondo)
    arriba = [0] * len(periodos)
    abajo = [0] * len(periodos)
    for (nombre, color), datos in sorted(totales.items(), key=lambda par: par[0]):
        mas = [datos.get(p, [0, 0])[0] for p in periodos]
        menos = [-datos.get(p, [0, 0])[1] for p in periodos]
        ejes.bar(range(len(periodos)), mas, bottom=arriba, color=color, label=nombre, width=0.7)
        ejes.bar(range(len(periodos)), menos, bottom=abajo, color=color, width=0.7)
        arriba = [a + b for a, b in zip(arriba, mas)]
        abajo = [a + b for a, b in zip(abajo, menos)]
    ejes.axhline(0, color="#c9a961", linewidth=0.8)
    ejes.set_xticks(range(len(periodos)), [f"T{t}\n{a}" for a, t in periodos])
    ejes.set_ylabel("Líneas añadidas / borradas")
    ejes.spines[["top", "right"]].set_visible(False)
    ejes.legend(frameon=False, loc="upper left", bbox_to_anchor=(1.01, 1))
    figura.tight_layout()
    figura.savefig(SALIDA, facecolor=fondo, metadata={"Date": None})


def main():
    repos = [r["full_name"] for r in api(f"/users/{USUARIO}/repos?type=owner")]
    totales = defaultdict(lambda: defaultdict(lambda: [0, 0]))
    vistos = set()
    for repo in dict.fromkeys(repos + REPOS_EXTRA):
        try:
            mios = {c["sha"] for c in api(f"/repos/{repo}/commits?author={USUARIO}")}
        except urllib.error.HTTPError as error:
            if error.code in (404, 409):  # repo inaccesible o vacío
                continue
            raise
        if not mios:
            continue
        with tempfile.TemporaryDirectory() as carpeta:
            subprocess.run(["git", "clone", "--quiet", f"https://github.com/{repo}.git", carpeta], check=True)
            contar(carpeta, mios, vistos, totales)
    dibujar(totales)


if __name__ == "__main__":
    main()
