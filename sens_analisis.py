"""Sensibilidad del escenario C al factor de utilización del analizador (supuesto sin fuente)."""
import pandas as pd
import params as P
import model
from utils import ci95


def main():
    SRV = P.ESCENARIOS["C_refuerzo_admision_y_toma_07_09"]
    filas = []
    for u in [0.6, 0.7, 0.8]:
        serv = dict(P.SERVICIO)
        serv["Analisis"] = (60.0 / (P.CAP_NOMINAL_ANALIZADOR_H * u), P.SERVICIO["Analisis"][1])
        for f in [1.3, 1.5, 1.75]:
            v = {k: [] for k in ["Analisis_Wq", "Analisis_rho_peak", "PreToma_total_p90", "T_sistema_media"]}
            for r in range(P.N_REPLICAS):
                m = model.metricas(model.run_replica(P.SEED_BASE + r, factor=f, servidores=SRV, servicio=serv), servidores=SRV)
                for k in v: v[k].append(m[k])
            fila = {"factor_utilizacion_analizador": u, "factor_carga": f}
            for k, x in v.items():
                fila[k], fila[k + "_ic"] = ci95(x)
            filas.append(fila)
    pd.DataFrame(filas).to_csv("results/sens_analisis.csv", index=False)
    pd.set_option("display.width", 200, "display.float_format", lambda x: f"{x:.2f}")
    print(pd.DataFrame(filas).to_string(index=False))


if __name__ == "__main__":
    main()
