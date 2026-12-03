"""Prueba de carga: barrido del factor de demanda para ubicar los límites del sistema.

Criterios (declarados antes de mirar los resultados):
  SLA literal   : P90 del tiempo en el nodo Toma (espera + toma) <= SLA_TOMA_MIN
  SLA estricto  : P90 del tiempo desde la llegada al laboratorio hasta terminar la toma <= SLA_TOMA_MIN
  Saturación    : utilización en horas de apertura >= 0,95 en algún nodo (umbral de análisis, no de fuente)
"""
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, ScalarFormatter


def coma(v, _=None):
    return f"{v:g}".replace('.', ',')
import params as P
from experiments import correr


def main():
    filas = [correr(f) for f in P.FACTORES_CARGA]
    d = pd.DataFrame(filas)
    d["pacientes_dia_nominal"] = d.factor_carga * P.PACIENTES_DIA
    d["SLA_literal_ok"] = d.Toma_W_p90 <= P.SLA_TOMA_MIN
    d["SLA_estricto_ok"] = d.PreToma_total_p90 <= P.SLA_TOMA_MIN
    d["saturado"] = d[[f"{n}_rho_open" for n in P.NODOS]].max(axis=1) >= 0.95
    d.to_csv("results/sweep.csv", index=False)
    cols = ["factor_carga", "pacientes_dia", "Admision_rho_peak", "Toma_rho_peak", "Analisis_rho_peak",
            "Admision_rho_open", "Toma_rho_open", "Analisis_rho_open",
            "Toma_W_p90", "PreToma_total_p90", "T_sistema_media", "horas_extra_min_dia",
            "SLA_literal_ok", "SLA_estricto_ok", "saturado"]
    pd.set_option("display.width", 250, "display.float_format", lambda x: f"{x:.2f}")
    print(d[cols].to_string(index=False))

    x = d.factor_carga
    fig, ax = plt.subplots(figsize=(7, 4.2))
    for col, lab in [("PreToma_total_p90", "P90 llegada → fin de toma (estricto)"), ("Toma_W_p90", "P90 en nodo Toma (literal)")]:
        ax.plot(x, d[col], marker="o", label=lab)
        ax.fill_between(x, d[col] - d[col + "_ic"], d[col] + d[col + "_ic"], alpha=0.2)
    ax.axhline(P.SLA_TOMA_MIN, color="red", ls="--", label=f"Umbral {P.SLA_TOMA_MIN:.0f} min")
    ax.set_xlabel("Factor de carga (1,0 = 160 pacientes/día)"); ax.set_ylabel("Minutos")
    ax.set_title("Tiempo hasta la toma de muestra vs carga (IC95, 30 réplicas)"); ax.set_yscale("log")
    ax.set_yticks([5, 10, 20, 40, 80]); ax.yaxis.set_major_formatter(FuncFormatter(coma)); ax.yaxis.set_minor_formatter(FuncFormatter(lambda v, _: ""))
    ax.xaxis.set_major_formatter(FuncFormatter(coma)); ax.legend(); ax.grid(alpha=0.3)
    fig.tight_layout(); fig.savefig("results/sweep_sla.png", dpi=150); plt.close(fig)

    fig, ax = plt.subplots(figsize=(7, 4.2))
    for n in P.NODOS:
        ax.plot(x, d[f"{n}_rho_peak"], marker="o", label=n)
    ax.axhline(1.0, color="red", ls="--", label="ρ = 1")
    ax.set_xlabel("Factor de carga (1,0 = 160 pacientes/día)"); ax.set_ylabel("ρ en la hora punta (07-08)")
    ax.set_title("Utilización por nodo en la hora punta")
    ax.xaxis.set_major_formatter(FuncFormatter(coma)); ax.yaxis.set_major_formatter(FuncFormatter(coma)); ax.legend(); ax.grid(alpha=0.3)
    fig.tight_layout(); fig.savefig("results/sweep_utilizacion.png", dpi=150); plt.close(fig)


if __name__ == "__main__":
    main()
