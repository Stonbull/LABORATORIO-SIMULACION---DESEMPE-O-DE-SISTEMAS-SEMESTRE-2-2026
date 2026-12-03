"""Sensibilidad de los supuestos clave del escenario base.

Varía uno a la vez, con las mismas semillas y 30 réplicas:
  - tiempo medio de Admisión: 1,6 / 2,0 / 2,4 min (±20 %)
  - tiempo medio de Validación: 0,48 / 0,60 / 0,72 min (±20 %)
  - proporción de urgentes: 10 / 15 / 20 %
  - CV de Toma: 0,26 (ajuste lognormal a la fuente) / 0,55 (base) / 0,80 (estrés)

Además contrasta la robustez de las mejoras A y C frente a los dos escenarios
de estrés que más mueven el P90: Admisión de 2,4 min (+20 %) y CV de Toma de 0,80.

Salida:
    results/sens_supuestos.csv
    results/sens_supuestos.png
    results/sens_robustez.csv
    results/sens_robustez.png
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

import params as P
from experiments import correr


def casos():
    base = dict(P.SERVICIO)
    out = []

    for media in (1.6, 2.0, 2.4):
        serv = dict(base)
        serv["Admision"] = (media, base["Admision"][1])
        out.append(("Admision_media_min", media, {"servicio": serv}))

    for media in (0.48, 0.60, 0.72):
        serv = dict(base)
        serv["Validacion"] = (media, base["Validacion"][1])
        out.append(("Validacion_media_min", media, {"servicio": serv}))

    for prop in (0.10, 0.15, 0.20):
        out.append(("prop_urgente", prop, {"prop_urg": prop}))

    for cv in (0.26, 0.55, 0.80):
        serv = dict(base)
        serv["Toma"] = (base["Toma"][0], cv)
        out.append(("Toma_cv", cv, {"servicio": serv}))

    return out


def casos_robustez():
    """Mejoras A y C bajo los dos escenarios de estrés que más suben el P90."""
    base = dict(P.SERVICIO)
    out = []
    for media in (2.0, 2.4):
        serv = dict(base)
        serv["Admision"] = (media, base["Admision"][1])
        for esc in ("Base", "A_refuerzo_punta_07_09", "C_refuerzo_admision_y_toma_07_09"):
            out.append(("Admision_media_min", media, esc,
                        {"servidores": P.ESCENARIOS[esc], "servicio": serv}))
    serv = dict(base)
    serv["Toma"] = (base["Toma"][0], 0.80)
    for esc in ("Base", "A_refuerzo_punta_07_09", "C_refuerzo_admision_y_toma_07_09"):
        out.append(("Toma_cv", 0.80, esc,
                    {"servidores": P.ESCENARIOS[esc], "servicio": serv}))
    return out


def fig_robustez(d):
    grupos = [
        ("Admision_media_min", 2.0, "Admisión 2,0 min"),
        ("Admision_media_min", 2.4, "Admisión 2,4 min"),
        ("Toma_cv", 0.80, "CV Toma 0,80"),
    ]
    orden = ["Base", "A_refuerzo_punta_07_09", "C_refuerzo_admision_y_toma_07_09"]
    etiquetas = {"Base": "Base", "A_refuerzo_punta_07_09": "A",
                 "C_refuerzo_admision_y_toma_07_09": "C"}
    colores = {"Base": "#7A8494", "A_refuerzo_punta_07_09": "#004EAA",
               "C_refuerzo_admision_y_toma_07_09": "#78BF26"}
    fig, ax = plt.subplots(figsize=(9.0, 4.8))
    ancho = 0.24
    for j, esc in enumerate(orden):
        vals, errs, xs = [], [], []
        for i, (clave, nivel, _) in enumerate(grupos):
            fila = d[(d.estres == clave) & (d.nivel == nivel) & (d.escenario == esc)].iloc[0]
            xs.append(i + (j - 1) * ancho)
            vals.append(fila.PreToma_total_p90)
            errs.append(fila.PreToma_total_p90_ic)
        ax.bar(xs, vals, width=ancho, color=colores[esc], label=etiquetas[esc],
               yerr=errs, capsize=3, error_kw={"elinewidth": 1.1, "ecolor": "#5B677A"})
        for x, v in zip(xs, vals):
            ax.text(x, v + 0.55, f"{v:.2f}".replace(".", ","), ha="center",
                    fontsize=9.5, color=colores[esc], fontweight="bold",
                    zorder=5, bbox=dict(facecolor="white", edgecolor="none",
                                        pad=0.8))
    ax.axhline(10, color="#C0392B", ls="--", lw=1.4)
    ax.text(2.34, 10.45, "Umbral 10 min", color="#C0392B", fontsize=9.5,
            fontweight="bold", ha="right")
    ax.set_xticks(range(len(grupos)))
    ax.set_xticklabels([g[2] for g in grupos], fontsize=10.5)
    ax.set_ylabel("P90 llegada → fin de toma (min)", fontsize=10.5)
    ax.set_ylim(0, 17.5)
    ax.grid(axis="y", color="#E7EBF1", linewidth=0.8)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.spines["left"].set_color("#B9C2CF")
    ax.spines["bottom"].set_color("#B9C2CF")
    ax.tick_params(colors="#4A5565", labelsize=9.5)
    ax.legend(frameon=False, fontsize=10, ncol=3, loc="upper left")
    fig.suptitle("Robustez de A y C frente a los supuestos críticos (30 réplicas)",
                 fontsize=13, fontweight="bold", color="#0B2341", x=0.01, ha="left")
    fig.text(0.01, 0.01,
             "Barras: P90 medio; línea: IC95. A mantiene el umbral en ambos escenarios de estrés; C conserva más holgura.",
             fontsize=8.5, color="#5B677A")
    fig.tight_layout(rect=(0, 0.03, 1, 0.94))
    out = "results/sens_robustez.png"
    fig.savefig(out, dpi=180)
    plt.close(fig)
    return out


def fig_sens(d):
    paneles = [
        ("Admision_media_min", "Tiempo medio de Admisión", "min",
         ["1,6", "2,0", "2,4"]),
        ("Validacion_media_min", "Tiempo medio de Validación", "min",
         ["0,48", "0,60", "0,72"]),
        ("prop_urgente", "Proporción de urgentes", "%",
         ["10", "15", "20"]),
        ("Toma_cv", "CV de Toma", "CV", ["0,26", "0,55", "0,80"]),
    ]
    fig, axes = plt.subplots(2, 2, figsize=(10.4, 6.4))
    for ax, (clave, titulo, unidad, etiquetas) in zip(axes.flat, paneles):
        s = d[d.parametro == clave].sort_values("valor").reset_index(drop=True)
        y = list(range(len(s)))
        vals = s.PreToma_total_p90.to_numpy()
        ic = s.PreToma_total_p90_ic.to_numpy()
        ax.errorbar(vals, y, xerr=ic, fmt="none", ecolor="#9AA6B8",
                    elinewidth=1.4, capsize=4, zorder=2)
        for yy, v, e in zip(y, vals, ic):
            color = "#C0392B" if v > 10 else "#004EAA"
            ax.plot(v, yy, "o", ms=7.5, color=color, zorder=4)
            ax.annotate(f"{v:.2f}".replace(".", ","), (v + e, yy),
                        textcoords="offset points", xytext=(7, 0),
                        va="center", ha="left", fontsize=8.8, color=color,
                        fontweight="bold", zorder=5,
                        bbox=dict(facecolor="white", edgecolor="none", pad=1.0))
        ax.axvline(10, color="#C0392B", ls="--", lw=1.3, zorder=1)
        ax.axvline(9.55, color="#2E7D32", ls=":", lw=1.4, zorder=1)
        ax.set_yticks(y)
        ax.set_yticklabels(etiquetas, fontsize=10)
        ax.set_ylim(len(s) - 0.5, -0.5)
        xmin = min((vals - ic).min(), 9.3) - 0.12
        xmax = max((vals + ic).max(), 10.15) + 0.55
        ax.set_xlim(xmin, xmax)
        ax.set_title(titulo, fontsize=11.5, fontweight="bold", color="#0B2341",
                     loc="left")
        ax.set_xlabel("P90 llegada → fin de toma (min)", fontsize=9.5)
        ax.set_ylabel(unidad, fontsize=9.5)
        ax.grid(axis="x", color="#E7EBF1", linewidth=0.8)
        ax.set_axisbelow(True)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        for side in ("left", "bottom"):
            ax.spines[side].set_color("#B9C2CF")
        ax.tick_params(colors="#4A5565", labelsize=9)
    fig.suptitle("Sensibilidad de supuestos: P90 e IC95 (30 réplicas)",
                 fontsize=14, fontweight="bold", color="#0B2341", x=0.01,
                 ha="left")
    fig.text(0.01, 0.01,
             "Verde punteado: base 9,55 min. Rojo: umbral 10 min; puntos rojos incumplen. Cada panel varía un supuesto y deja el resto en la base.",
             fontsize=8.5, color="#5B677A")
    fig.tight_layout(rect=(0, 0.03, 1, 0.95))
    out = "results/sens_supuestos.png"
    fig.savefig(out, dpi=180)
    plt.close(fig)
    return out


def main():
    filas = []
    for nombre, valor, kw in casos():
        a = correr(1.0, **kw)
        fila = {
            "parametro": nombre,
            "valor": valor,
            "PreToma_total_p90": a["PreToma_total_p90"],
            "PreToma_total_p90_ic": a["PreToma_total_p90_ic"],
            "T_sistema_media": a["T_sistema_media"],
            "T_sistema_media_ic": a["T_sistema_media_ic"],
            "Admision_Wq": a["Admision_Wq"],
            "Admision_rho_peak": a["Admision_rho_peak"],
            "Toma_Wq": a["Toma_Wq"],
            "Toma_rho_peak": a["Toma_rho_peak"],
            "Validacion_Wq": a["Validacion_Wq"],
            "pacientes_dia": a["pacientes_dia"],
            "cumple_sla": a["PreToma_total_p90"] <= P.SLA_TOMA_MIN,
        }
        filas.append(fila)
        print(f"{nombre:24s} {valor:6.2f}  P90={a['PreToma_total_p90']:.2f} "
              f"± {a['PreToma_total_p90_ic']:.2f}  "
              f"{'cumple' if fila['cumple_sla'] else 'INCUMPLE'}")

    d = pd.DataFrame(filas)
    d.to_csv("results/sens_supuestos.csv", index=False)
    print(f"\nGuardado results/sens_supuestos.csv ({len(d)} casos)")
    print(f"Guardado {fig_sens(d)}")

    print("\nRobustez de las mejoras frente a los supuestos críticos")
    filas_r = []
    for estres, nivel, esc, kw in casos_robustez():
        a = correr(1.0, **kw)
        fila = {
            "estres": estres,
            "nivel": nivel,
            "escenario": esc,
            "PreToma_total_p90": a["PreToma_total_p90"],
            "PreToma_total_p90_ic": a["PreToma_total_p90_ic"],
            "T_sistema_media": a["T_sistema_media"],
            "T_sistema_media_ic": a["T_sistema_media_ic"],
            "Admision_Wq": a["Admision_Wq"],
            "Admision_rho_peak": a["Admision_rho_peak"],
            "Toma_Wq": a["Toma_Wq"],
            "Toma_rho_peak": a["Toma_rho_peak"],
            "pacientes_dia": a["pacientes_dia"],
            "cumple_sla": a["PreToma_total_p90"] <= P.SLA_TOMA_MIN,
        }
        filas_r.append(fila)
        print(f"{estres:22s} {nivel:5.2f} {esc:36s} "
              f"P90={a['PreToma_total_p90']:5.2f} ± {a['PreToma_total_p90_ic']:.2f}  "
              f"{'cumple' if fila['cumple_sla'] else 'INCUMPLE'}")

    dr = pd.DataFrame(filas_r)
    dr.to_csv("results/sens_robustez.csv", index=False)
    print(f"\nGuardado results/sens_robustez.csv ({len(dr)} casos)")
    print(f"Guardado {fig_robustez(dr)}")


if __name__ == "__main__":
    main()
