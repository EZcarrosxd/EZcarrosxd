"""Genera assets/libro.svg (libro abierto animado) a partir de libro.json."""
import json
import textwrap
from html import escape
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def texto(x, y, contenido, clase):
    return f'<text x="{x}" y="{y}" class="{clase}" text-anchor="middle">{escape(contenido)}</text>'


def generar(datos):
    titulo = textwrap.wrap(datos["leyendo"], 19)[:5]
    y = 136 - len(titulo) * 13
    izquierda = [texto(170, 66, "LEYENDO AHORA", "rotulo")]
    for linea in titulo:
        y += 26
        izquierda.append(texto(170, y, linea, "titulo"))
    izquierda.append(texto(170, y + 34, datos["autor"], "autor"))

    derecha = [texto(430, 66, "AUTORES FAVORITOS", "rotulo")]
    for i, nombre in enumerate(datos["autores_favoritos"][:4]):
        derecha.append(texto(430, 112 + i * 38, nombre, "nombre"))
        derecha.append(f'<path d="M405 {124 + i * 38}h50" class="regla"/>')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="600" height="310" viewBox="0 0 600 310" role="img" aria-label="Leyendo {escape(datos["leyendo"])}, de {escape(datos["autor"])}">
<style>
  text {{ font-family: Georgia, 'Times New Roman', serif; fill: #3b2414; }}
  .rotulo {{ font-size: 12px; letter-spacing: 3px; fill: #8a6a2f; }}
  .titulo {{ font-size: 20px; font-weight: bold; }}
  .autor {{ font-size: 15px; font-style: italic; fill: #6b4a24; }}
  .nombre {{ font-size: 18px; }}
  .regla {{ stroke: #c9a961; stroke-width: 1; }}
  .dorsal {{ font-size: 15px; font-weight: bold; fill: #f4e4b8; }}
  .hoja {{ opacity: 0; transform-origin: 300px 150px; animation: pasar 9s ease-in-out infinite; }}
  .cinta {{ transform-origin: 300px 30px; animation: mecer 5s ease-in-out infinite alternate; }}
  @keyframes pasar {{
    0%, 72% {{ opacity: 0; transform: scaleX(1); }}
    74% {{ opacity: 1; transform: scaleX(.98); }}
    85% {{ opacity: 1; transform: scaleX(0); }}
    96% {{ opacity: 1; transform: scaleX(-.98); }}
    100% {{ opacity: 0; transform: scaleX(-1); }}
  }}
  @keyframes mecer {{ from {{ transform: rotate(-1.2deg); }} to {{ transform: rotate(1.2deg); }} }}
  @media (prefers-reduced-motion: reduce) {{ .hoja, .cinta {{ animation: none; }} }}
</style>
<defs>
  <linearGradient id="madera" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#6b3f20"/><stop offset="1" stop-color="#2a170a"/>
  </linearGradient>
  <linearGradient id="izq" x1="0" x2="1">
    <stop offset="0" stop-color="#f7ecd2"/><stop offset=".85" stop-color="#f1e1bd"/><stop offset="1" stop-color="#cdb584"/>
  </linearGradient>
  <linearGradient id="der" x1="0" x2="1">
    <stop offset="0" stop-color="#cdb584"/><stop offset=".15" stop-color="#f1e1bd"/><stop offset="1" stop-color="#f7ecd2"/>
  </linearGradient>
</defs>
<rect width="600" height="310" rx="16" fill="url(#madera)"/>
<rect x="24" y="24" width="552" height="262" rx="10" fill="#4a1f1a" stroke="#c9a961" stroke-width="2"/>
<path d="M36 38Q170 22 300 42V276Q170 258 36 272Z" fill="url(#izq)"/>
<path d="M564 38Q430 22 300 42V276Q430 258 564 272Z" fill="url(#der)"/>
{chr(10).join(izquierda)}
{chr(10).join(derecha)}
<path class="hoja" d="M300 42Q430 22 558 36V270Q430 258 300 276Z" fill="url(#der)" stroke="#b89c66"/>
<path d="M300 42V276" stroke="#8a6a2f" stroke-width="1.5"/>
<g class="cinta">
  <path d="M288 30h24v274l-12-11-12 11Z" fill="#8e2b23"/>
  <text x="300" y="282" class="dorsal" text-anchor="middle">{escape(datos["dorsal"])}</text>
</g>
</svg>
'''


if __name__ == "__main__":
    datos = json.loads((RAIZ / "libro.json").read_text(encoding="utf-8"))
    (RAIZ / "assets" / "libro.svg").write_text(generar(datos), encoding="utf-8")
