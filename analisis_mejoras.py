"""Agrega results/mejoras_replicas.csv: IC95, diferencias pareadas vs Base, límites de servicio y gráficos."""
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import params as P
from utils import ci95


def main():
    coma = lambda v, _=None: f"{v:g}".replace(".", ",")
    d = pd.read_csv("results/mejoras_replicas.csv")
    claves = ["PreToma_total_p90", "Toma_W_p90", "T_sistema_media", "horas_extra_min_dia"] + \
             [f"{n}_rho_peak" for n in P.NODOS] + [f"{n}_Wq" for n in P.NODOS]

    filas = []
    base = d[d.escenario == "Base"].set_index(["factor_carga", "replica"])
    for (esc, f), g in d.groupby(["escenario", "factor_carga"]):
        fila = {"escenario": esc, "factor_carga": f}
        g = g.set_index("replica").sort_index()
        for k in claves:
            m, h = ci95(g[k]); fila[k], fila[k + "_ic"] = m, h
        # diferencia pareada vs Base (misma réplica = misma semilla)
        for k in ["PreToma_total_p90", "T_sistema_media"]:
            b = base.loc[f][k].sort_index()
            delta = g[k].values - b.values
            m, h = ci95(delta); fila["d_" + k], fila["d_" + k + "_ic"] = m, h
        filas.append(fila)
    res = pd.DataFrame(filas)

    # Diferencias pareadas entre escenarios (misma réplica = misma semilla)
    def pareada(e1, e2):
        X = d[d.escenario == e1].set_index(["factor_carga", "replica"])
        Y = d[d.escenario == e2].set_index(["factor_carga", "replica"])
        out = []
        for f in sorted(d.factor_carga.unique()):
            dl = X.loc[f]["PreToma_total_p90"].sort_index().values - Y.loc[f]["PreToma_total_p90"].sort_index().values
            m, h = ci95(dl)
            out.append({"comparacion": f"{e1} - {e2}", "factor_carga": f, "dif_p90": m, "ic95": h, "distinguibles": abs(m) > h})
        return pd.DataFrame(out)

    pares = pd.concat([pareada("A_refuerzo_punta_07_09", "B_tercer_servidor_permanente"),
                       pareada("C_refuerzo_admision_y_toma_07_09", "A_refuerzo_punta_07_09")], ignore_index=True)
    pares.to_csv("results/mejoras_pareadas.csv", index=False)
    res.to_csv("results/mejoras_resumen.csv", index=False)

    # Límite de servicio (P90 llegada->fin de toma = SLA) por interpolación lineal entre niveles de la grilla
    lim = []
    for esc, g in res.groupby("escenario"):
        g = g.sort_values("factor_carga")
        x, y = g.factor_carga.values, g.PreToma_total_p90.values
        f_lim = np.nan
        for i in range(1, len(x)):
            if y[i - 1] <= P.SLA_TOMA_MIN < y[i]:
                f_lim = x[i - 1] + (P.SLA_TOMA_MIN - y[i - 1]) / (y[i] - y[i - 1]) * (x[i] - x[i - 1]); break
        if np.isnan(f_lim) and y[0] > P.SLA_TOMA_MIN: f_lim = 0.0
        if np.isnan(f_lim) and (y <= P.SLA_TOMA_MIN).all(): f_lim = float("inf")
        # nodo más cargado en el primer nivel que incumple
        sig = g[g.PreToma_total_p90 > P.SLA_TOMA_MIN].head(1)
        nodo = nodo_glob = None
        if len(sig):
            r = sig.iloc[0]
            # el umbral mide llegada -> fin de toma: solo Admisión y Toma pertenecen a ese camino
            nodo = max(["Admision", "Toma"], key=lambda n: r[f"{n}_Wq"])
            nodo_glob = max(P.NODOS, key=lambda n: r[f"{n}_Wq"])
        lim.append({"escenario": esc, "factor_limite": f_lim, "pacientes_dia_limite": f_lim * P.PACIENTES_DIA,
                    "nodo_con_mayor_espera_en_el_camino_del_umbral": nodo, "nodo_con_mayor_espera_global": nodo_glob})
    lim = pd.DataFrame(lim)
    lim.to_csv("results/mejoras_limites.csv", index=False)

    pd.set_option("display.width", 220, "display.float_format", lambda v: f"{v:.2f}")
    print(lim.to_string(index=False))
    print(); print(pares.to_string(index=False))
    print()
    print(res[res.factor_carga.isin([1.0, 1.2, 1.5, 1.75])][["escenario", "factor_carga", "PreToma_total_p90", "PreToma_total_p90_ic",
          "d_PreToma_total_p90", "d_PreToma_total_p90_ic", "Admision_rho_peak", "Toma_rho_peak", "Analisis_rho_peak",
          "T_sistema_media"]].sort_values(["factor_carga", "escenario"]).to_string(index=False))

    # Gráficos
    etq = {"Base": "Base (s=2)", "A_refuerzo_punta_07_09": "A: 3.º servidor 07-09", "B_tercer_servidor_permanente": "B: 3.º servidor permanente",
           "C_refuerzo_admision_y_toma_07_09": "C: refuerzo Admisión + Toma 07-09"}
    fig, ax = plt.subplots(figsize=(7.2, 4.3))
    for esc, g in res.groupby("escenario"):
        g = g.sort_values("factor_carga")
        ax.plot(g.factor_carga, g.PreToma_total_p90, marker="o", label=etq[esc])
        ax.fill_between(g.factor_carga, g.PreToma_total_p90 - g.PreToma_total_p90_ic, g.PreToma_total_p90 + g.PreToma_total_p90_ic, alpha=0.15)
    ax.axhline(P.SLA_TOMA_MIN, color="red", ls="--", label=f"Umbral {P.SLA_TOMA_MIN:.0f} min")
    ax.set_yscale("log"); ax.set_yticks([5, 10, 20, 40, 80]); ax.yaxis.set_major_formatter(FuncFormatter(coma)); ax.yaxis.set_minor_formatter(FuncFormatter(lambda v, _: ""))
    ax.xaxis.set_major_formatter(FuncFormatter(coma))
    ax.set_xlabel("Factor de carga (1,0 = 160 pacientes/día)"); ax.set_ylabel("P90 llegada → fin de toma (min)")
    ax.set_title("Efecto de las mejoras en el tiempo hasta la toma (IC95, 30 réplicas)"); ax.legend(); ax.grid(alpha=0.3)
    fig.tight_layout(); fig.savefig("results/mejoras_sla.png", dpi=150); plt.close(fig)

    fig, axs = plt.subplots(1, 2, figsize=(10, 4.2), sharey=True)
    for ax, nodo in zip(axs, ["Admision", "Toma"]):
        for esc, g in res.groupby("escenario"):
            g = g.sort_values("factor_carga"); ax.plot(g.factor_carga, g[f"{nodo}_rho_peak"], marker="o", label=etq[esc])
        ax.axhline(1.0, color="red", ls="--"); ax.set_title(f"ρ en hora punta: {nodo}")
        ax.xaxis.set_major_formatter(FuncFormatter(coma)); ax.yaxis.set_major_formatter(FuncFormatter(coma))
        ax.set_xlabel("Factor de carga"); ax.grid(alpha=0.3)
    axs[0].legend(); fig.tight_layout(); fig.savefig("results/mejoras_rho_punta.png", dpi=150); plt.close(fig)


if __name__ == "__main__":
    main()
