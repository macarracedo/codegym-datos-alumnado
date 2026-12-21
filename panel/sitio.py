"""Construye una carpeta estática, sin tocar la configuración de GitHub Pages."""
import shutil
from pathlib import Path

root = Path(__file__).resolve().parents[1]
output = root / "dist"
assets = [
    ".nojekyll", "index.html", "panel/*.js", "panel/*.css", "panel/icon.svg",
    "panel/07/index.html", "resultados/06_acoso/*.html", "resultados/06_acoso/*.png",
    "resultados/08_educacion/index.html", "resultados/08_educacion/informe.md",
    "resultados/08_educacion/figuras/*.png", "resultados/08_educacion/complementario/*.png",
    "resultados/infografias/*.svg",
]
for pattern in assets:
    files = list(root.glob(pattern))
    if not files:
        raise FileNotFoundError(pattern)
    for source in files:
        target = output / source.relative_to(root)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
print(f"Sitio estático en {output}. Incluye la encuesta anónima para ejecutar los cruces.")
