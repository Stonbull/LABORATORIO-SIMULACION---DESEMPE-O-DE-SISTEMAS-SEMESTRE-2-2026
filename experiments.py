"""Corre réplicas de un escenario y agrega media e IC95 por indicador."""
import pandas as pd
import params as P
import model
from utils import ci95


def correr(factor=1.0, n_rep=None, seed_base=None, **kw):
    n_rep = n_rep or P.N_REPLICAS
    seed_base = P.SEED_BASE if seed_base is None else seed_base
    filas = []
    for r in range(n_rep):
        df = model.run_replica(seed_base + r, factor=factor, **kw)   # misma semilla entre escenarios (números aleatorios comunes)
        filas.append(model.metricas(df, servidores=kw.get("servidores")))
    d = pd.DataFrame(filas)
    agg = {"factor_carga": factor, "n_rep": n_rep}
    for c in d.columns:
        m, h = ci95(d[c].dropna())
        agg[c] = m
        agg[c + "_ic"] = h
    return agg
