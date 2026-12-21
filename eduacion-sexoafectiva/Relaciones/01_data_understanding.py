"""Data Understanding: primer vistazo al dataset del CodeGym (ejecutar desde la raíz del repositorio)."""
import pandas as pd

df = pd.read_csv("data/microdatos.csv", sep=";")
dic = pd.read_csv("data/diccionario.csv", sep=";")

print(f"Filas: {len(df):,} · columnas: {df.shape[1]}")
print("\nVariables por bloque:\n", dic.bloque.value_counts().to_string())
print("\nMétricas calculadas:", ", ".join(dic.loc[dic.es_calculada == "s", "variable"]))

etq = lambda v: dict(x.split("=", 1) for x in dic.set_index("variable").loc[v, "valores"].split(" | "))
for v in ("SEXO", "CURSO"):
    print(f"\n{v}:\n", df[v].astype("Int64").astype(str).map(etq(v)).value_counts(dropna=False).to_string())
print("\nEDAD:\n", df.EDAD.value_counts().sort_index().to_string())

prim = df.CURSO <= 1
perd = pd.DataFrame({"primaria": df[prim].isna().mean(), "secundaria": df[~prim].isna().mean()}).mul(100).round(1)
print("\n% de perdidos (20 variables con más perdidos en secundaria):\n",
      perd.sort_values("secundaria", ascending=False).head(20).to_string())

for v in ("CALIDAD_VIDA", "MALESTAR_EMOCIONAL", "SOCIAL_MEDIA_DISORDER"):
    if v in df:
        print(f"\n{v} por curso:\n", df.groupby("CURSO")[v].mean().round(2).to_string())
