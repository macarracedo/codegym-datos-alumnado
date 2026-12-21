"""Empaqueta la encuesta para abrir index.html sin servidor ni conexión."""
import base64
import csv
import gzip
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
with (root / "data/diccionario.csv").open(encoding="utf-8-sig", newline="") as file:
    dictionary = [
        [d["variable"], d["bloque"], d["descripcion"], d["valores"]]
        for d in csv.DictReader(file, delimiter=";")
    ]
source = (root / "data/microdatos.csv").read_bytes()
assert source.decode("utf-8-sig").splitlines()[0].split(";") == [d[0] for d in dictionary]
compressed = base64.b64encode(gzip.compress(source, mtime=0)).decode("ascii")
target = root / "panel/encuesta.js"
target.write_text(
    "// Generado por panel/preparar.py para uso local en CodeGym\n"
    + "const dictionary=" + json.dumps(dictionary, ensure_ascii=False)
    + "\nconst compressed='" + compressed + "'\n", encoding="utf-8"
)
