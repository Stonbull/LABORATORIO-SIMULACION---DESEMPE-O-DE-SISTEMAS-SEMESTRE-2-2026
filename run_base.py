"""Escenario base (carga nominal): indicadores por nodo con IC95."""
import pandas as pd
import params as P
from experiments import correr

if __name__ == "__main__":
    a = correr(1.0)
    filas = []
    for n in P.NODOS:
        filas.append({"nodo": n, "servidores": P.SERVIDORES[P.NODOS.index(n)],
                      "rho_apertura": a[f"{n}_rho_open"], "rho_punta_07_08": a[f"{n}_rho_peak"],
                      "Wq_min": a[f"{n}_Wq"], "W_min": a[f"{n}_W"], "Wq_p90_min": a[f"{n}_Wq_p90"],
                      "Lq": a[f"{n}_Lq"], "L": a[f"{n}_L"], "L_punta": a[f"{n}_L_peak"]})
    t = pd.DataFrame(filas)
    t.to_csv("results/base_por_nodo.csv", index=False)
    pd.set_option("display.width", 200, "display.float_format", lambda x: f"{x:.3f}")
    print(t.to_string(index=False))
    glob = {k: a[k] for k in ["pacientes_dia", "T_sistema_media", "T_sistema_p90", "horas_extra_min_dia",
                                "PreToma_total_mean", "PreToma_total_p90", "Toma_W_p90",
                                "Toma_W_p90_Urgente", "Toma_W_p90_Ambulatorio"]}
    glob_ic = {k + "_ic95": a[k + "_ic"] for k in glob}
    pd.Series({**glob, **glob_ic}).to_csv("results/base_global.csv", header=["valor"])
    print({k: round(v, 3) for k, v in {**glob, **glob_ic}.items()})
