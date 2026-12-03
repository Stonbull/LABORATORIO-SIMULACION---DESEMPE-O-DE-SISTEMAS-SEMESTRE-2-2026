"""Re-simulación de los escenarios de mejora con las MISMAS semillas que el escenario base.

Reanudable: si results/mejoras_replicas.csv existe, solo calcula las combinaciones
escenario x factor que faltan. La caché incluye una huella de params.py, model.py,
utils.py y mejoras.py: si alguno cambia, se recalcula completa para no mezclar
resultados de versiones distintas.
Salida: results/mejoras_replicas.csv (una fila por escenario x factor x réplica).
"""
import hashlib
import os
from pathlib import Path
import time
import pandas as pd
import params as P
import model

RUTA = "results/mejoras_replicas.csv"
FUENTES_HUELLA = ("params.py", "model.py", "utils.py", "mejoras.py")


def huella_cache():
    """Hash corto del código que determina los resultados (invalida cachés viejas)."""
    h = hashlib.sha256()
    for nombre in FUENTES_HUELLA:
        h.update((Path(__file__).resolve().parent / nombre).read_bytes())
    return h.hexdigest()[:16]


def main():
    huella = huella_cache()
    prev = pd.read_csv(RUTA) if os.path.exists(RUTA) else pd.DataFrame()
    if len(prev):
        if "huella_cache" not in prev.columns:
            print("Caché sin huella de versión; se recalcula.", flush=True)
            prev = pd.DataFrame()
        elif set(prev["huella_cache"].dropna().unique()) != {huella}:
            print("Caché generada con otro código/parámetros; se recalcula.", flush=True)
            prev = pd.DataFrame()
    hechos = set(zip(prev.escenario, prev.factor_carga.round(4))) if len(prev) else set()
    nuevas = []
    t0 = time.time()
    for nombre, srv in P.ESCENARIOS.items():
        for f in P.FACTORES_MEJORA:
            if (nombre, round(f, 4)) in hechos:
                continue
            for r in range(P.N_REPLICAS):
                df = model.run_replica(P.SEED_BASE + r, factor=f, servidores=srv)
                m = model.metricas(df, servidores=srv)
                m.update({"escenario": nombre, "factor_carga": f, "replica": r,
                          "huella_cache": huella})
                nuevas.append(m)
            pd.concat([prev, pd.DataFrame(nuevas)], ignore_index=True).to_csv(RUTA, index=False)
            print(f"{nombre} x{f}: listo ({time.time() - t0:.0f} s)", flush=True)
    print("fin", flush=True)


if __name__ == "__main__":
    main()
