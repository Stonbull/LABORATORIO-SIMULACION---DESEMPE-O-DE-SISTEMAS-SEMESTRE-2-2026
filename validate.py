"""Validación del motor de simulación antes de usar el modelo del laboratorio.

1) M/M/3 simulado en CIW vs fórmulas exactas de Erlang C en tres niveles de carga.
2) M/G/3 (servicio lognormal) vs aproximación de Allen-Cunneen (aproximada, no exacta).
3) Chequeo de la red real: pacientes/día, proporción de urgentes y tasa de repetición.
"""
import math
import ciw
import numpy as np
import pandas as pd
import params as P
import model
from utils import ci95


def erlang_c(lam, mu, s):
    a = lam / mu
    rho = a / s
    suma = sum(a ** k / math.factorial(k) for k in range(s))
    tope = a ** s / math.factorial(s) / (1 - rho)
    pw = tope / (suma + tope)
    wq = pw / (s * mu - lam)
    return {"rho": rho, "Pw": pw, "Wq": wq, "Lq": lam * wq, "W": wq + 1 / mu, "L": lam * (wq + 1 / mu)}


def sim_mgs(lam, serv, s, T=10000, warm=1000, n_rep=100, seed0=1):
    res = []
    for r in range(n_rep):
        ciw.seed(seed0 + r)
        N = ciw.create_network(
            arrival_distributions=[ciw.dists.Exponential(lam)],
            service_distributions=[serv],
            number_of_servers=[s])
        Q = ciw.Simulation(N)
        Q.simulate_until_max_time(T)
        df = pd.DataFrame(Q.get_all_records())
        d = df[(df.arrival_date > warm) & (df.arrival_date < T - 500)]
        busy = d.service_time.sum() / (s * (T - 500 - warm))
        wq, w = d.waiting_time.mean(), (d.waiting_time + d.service_time).mean()
        lam_hat = len(d) / (T - 500 - warm)
        res.append({"rho": busy, "Wq": wq, "W": w, "Lq": lam_hat * wq, "L": lam_hat * w})
    return pd.DataFrame(res)


def main():
    filas = []
    mu, s = 1.0, 3
    for lam in [1.2, 2.4, 2.7]:
        teo = erlang_c(lam, mu, s)
        sim = sim_mgs(lam, ciw.dists.Exponential(mu), s)
        rho = lam / (s * mu)
        for k in ["rho", "Wq", "Lq", "W", "L"]:
            m, h = ci95(sim[k])
            filas.append({"prueba": f"M/M/3 vs Erlang C (rho={rho:.1f})", "indicador": k, "teorico": teo[k],
                          "simulado": m, "IC95_semiancho": h, "dentro_IC": abs(m - teo[k]) <= h})
    # M/G/3 lognormal, CV de toma (se mantiene el nivel de carga rho=0,8)
    lam = 2.4
    teo = erlang_c(lam, mu, s)
    cv = P.SERVICIO["Toma"][1]
    sim2 = sim_mgs(lam, model.lognorm(1.0, cv), s, seed0=1000)
    aprox_wq = teo["Wq"] * (1 + cv ** 2) / 2
    m, h = ci95(sim2["Wq"])
    filas.append({"prueba": f"M/G/3 (lognormal CV={cv}) vs Allen-Cunneen", "indicador": "Wq",
                  "teorico": aprox_wq, "simulado": m, "IC95_semiancho": h,
                  "dentro_IC": abs(m - aprox_wq) <= h})
    # Red real: conteos
    pac, urg, rep = [], [], []
    for r in range(P.N_REPLICAS):
        df = model.run_replica(P.SEED_BASE + r)
        lo, hi = P.DIAS_ANALIZADOS[0] * P.DIA_MIN, (P.DIAS_ANALIZADOS[-1] + 1) * P.DIA_MIN
        d = df[(df.arrival_date >= lo) & (df.arrival_date < hi)]
        n1 = d[d.node == 1]
        pac.append(len(n1) / len(P.DIAS_ANALIZADOS))
        urg.append((n1.original_customer_class == "Urgente").mean())
        rep.append(len(d[d.node == 2]) / len(n1) - 1)
    for nombre, v, esp in [("pacientes/día", pac, P.PACIENTES_DIA),
                           ("proporción urgentes", urg, P.PROP_URGENTE),
                           ("tasa de repetición de toma", rep, P.P_REPETICION)]:
        m, h = ci95(v)
        filas.append({"prueba": "Red del laboratorio (conteos)", "indicador": nombre, "teorico": esp,
                      "simulado": m, "IC95_semiancho": h, "dentro_IC": abs(m - esp) <= h})
    out = pd.DataFrame(filas)
    out["error_relativo"] = (out.simulado - out.teorico) / out.teorico
    out.to_csv("results/validacion.csv", index=False)
    pd.set_option("display.width", 160, "display.float_format", lambda x: f"{x:.4f}")
    print(out.to_string(index=False))


if __name__ == "__main__":
    main()
