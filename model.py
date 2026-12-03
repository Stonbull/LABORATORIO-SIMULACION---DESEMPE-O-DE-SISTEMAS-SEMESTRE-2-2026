"""Red de colas del laboratorio clínico en CIW."""
import math
import ciw
import numpy as np
import pandas as pd
import params as P


def lognorm(media, cv):
    mu, sigma = P.lognorm_params(media, cv)
    return ciw.dists.Lognormal(mu, sigma)          # CIW pide mu y sigma de la normal subyacente


def llegadas(factor, prop):
    """Llegadas Poisson por tramos horarios, repetidas durante todo el horizonte."""
    rates, ends = [], []
    for d in range(P.HORIZONTE_DIAS):
        base = d * P.DIA_MIN
        rates.append(0.0); ends.append(base + P.APERTURA_H * 60)
        for w in P.PERFIL_HORARIO:
            rates.append(P.PACIENTES_DIA * factor * prop * w / 60.0)
            ends.append(ends[-1] + 60)
        rates.append(0.0); ends.append(base + P.DIA_MIN)
    return ciw.dists.PoissonIntervals(rates=rates, endpoints=ends,
                                      max_sample_date=P.HORIZONTE_DIAS * P.DIA_MIN)


def _srv(spec):
    """Entero -> igual; Turnos -> ciw.Schedule cíclico de 24 h."""
    if not isinstance(spec, P.Turnos):
        return spec
    pts = sorted(set([0, P.DIA_MIN] + [t for a, b, n in spec.tramos for t in (a, b)]))
    nums, ends = [], []
    for a, b in zip(pts[:-1], pts[1:]):
        n = spec.base
        for ta, tb, tn in spec.tramos:
            if ta <= a and b <= tb:
                n = tn
        nums.append(n); ends.append(b)
    return ciw.Schedule(numbers_of_servers=nums, shift_end_dates=ends)


def build_network(factor=1.0, servidores=None, servicio=None, p_rep=None, prop_urg=None):
    servidores = servidores or P.SERVIDORES
    servicio = servicio or P.SERVICIO
    p_rep = P.P_REPETICION if p_rep is None else p_rep
    prop_urg = P.PROP_URGENTE if prop_urg is None else prop_urg
    props = {"Urgente": prop_urg, "Ambulatorio": 1.0 - prop_urg}
    k = len(P.NODOS)

    def routers():
        return ciw.routing.NetworkRouting([
            ciw.routing.Direct(to=2),
            ciw.routing.Direct(to=3),
            ciw.routing.Direct(to=4),
            ciw.routing.Probabilistic(destinations=[2], probs=[p_rep]),  # repetición de toma; sale con prob 1-p
        ])

    arrivals = {c: [llegadas(factor, props[c])] + [None] * (k - 1) for c in P.CLASES}
    services = {c: [lognorm(*servicio[n]) for n in P.NODOS] for c in P.CLASES}
    return ciw.create_network(
        arrival_distributions=arrivals,
        service_distributions=services,
        number_of_servers=[_srv(s) for s in servidores],
        routing={c: routers() for c in P.CLASES},
        priority_classes=dict(P.PRIORIDAD),
    )


def run_replica(seed, **kw):
    ciw.seed(seed)
    N = build_network(**kw)
    Q = ciw.Simulation(N)
    Q.simulate_until_max_time(P.HORIZONTE_DIAS * P.DIA_MIN)
    df = pd.DataFrame(Q.get_all_records())
    return df


def metricas(df, servidores=None):
    """Métricas de una réplica. Ventana: llegadas de los días analizados."""
    servidores = servidores or P.SERVIDORES
    lo = P.DIAS_ANALIZADOS[0] * P.DIA_MIN
    hi = (P.DIAS_ANALIZADOS[-1] + 1) * P.DIA_MIN
    d = df[(df.arrival_date >= lo) & (df.arrival_date < hi)].copy()
    d["W"] = d.waiting_time + d.service_time
    d["min_dia"] = d.arrival_date % P.DIA_MIN
    ndias = len(P.DIAS_ANALIZADOS)
    ap, ci = P.APERTURA_H * 60, P.CIERRE_H * 60
    out = {}
    for i, nodo in enumerate(P.NODOS, start=1):
        x = d[d.node == i]
        spec = servidores[i - 1]
        # utilización = tiempo ocupado dentro de la ventana (servicios recortados a la ventana) / (s x ventana)
        todos = df[df.node == i]
        ini, fin = todos.service_start_date.values, todos.service_end_date.values
        busy_open = busy_peak = 0.0
        for dia in P.DIAS_ANALIZADOS:
            b = dia * P.DIA_MIN
            busy_open += np.clip(np.minimum(fin, b + ci) - np.maximum(ini, b + ap), 0, None).sum()
            busy_peak += np.clip(np.minimum(fin, b + ap + 60) - np.maximum(ini, b + ap), 0, None).sum()
        out[f"{nodo}_rho_open"] = busy_open / (ndias * P.cap_nodo(spec, ap, ci))
        out[f"{nodo}_rho_peak"] = busy_peak / (ndias * P.cap_nodo(spec, ap, ap + 60))
        out[f"{nodo}_Wq"] = x.waiting_time.mean()
        out[f"{nodo}_W"] = x.W.mean()
        out[f"{nodo}_Wq_p90"] = x.waiting_time.quantile(0.90)
        out[f"{nodo}_W_p90"] = x.W.quantile(0.90)
        # Little: L = lambda * W (promedio durante la apertura; aproximación) y pico 07-08
        lam_open = len(x) / (ndias * (ci - ap))
        out[f"{nodo}_L"] = lam_open * x.W.mean()
        out[f"{nodo}_Lq"] = lam_open * x.waiting_time.mean()
        pk = x[(x.min_dia >= ap) & (x.min_dia < ap + 60)]
        lam_pk = len(pk) / (ndias * 60)
        out[f"{nodo}_L_peak"] = lam_pk * pk.W.mean() if len(pk) else np.nan
        out[f"{nodo}_n_dia"] = len(x) / ndias
    # SLA en toma por clase (W en el nodo Toma)
    for c in P.CLASES:
        xc = d[(d.node == 2) & (d.customer_class == c)]
        out[f"Toma_W_p90_{c}"] = xc.W.quantile(P.SLA_PERCENTIL / 100.0)
        out[f"Toma_Wq_{c}"] = xc.waiting_time.mean()
    # tiempo desde la llegada al laboratorio hasta terminar la toma (criterio más exigente que el de la fuente)
    a1 = df[df.node == 1].set_index("id_number").arrival_date
    e2 = df[df.node == 2].groupby("id_number").service_end_date.min()
    pre = (e2 - a1.reindex(e2.index))
    ok = (a1.reindex(e2.index) >= lo) & (a1.reindex(e2.index) < hi)
    pre = pre[ok]
    out["PreToma_total_mean"] = pre.mean()
    out["PreToma_total_p90"] = pre.quantile(P.SLA_PERCENTIL / 100.0)
    # tiempo total en sistema y hora del último egreso del día (horas extra implícitas)
    sis = df.groupby("id_number").agg(t0=("arrival_date", "min"), t1=("exit_date", "max"))
    sis = sis[(sis.t0 >= lo) & (sis.t0 < hi)]
    out["T_sistema_media"] = (sis.t1 - sis.t0).mean()
    out["T_sistema_p90"] = (sis.t1 - sis.t0).quantile(0.90)
    dia = (sis.t0 // P.DIA_MIN).astype(int)
    ult = sis.t1.groupby(dia).max() - (dia.groupby(dia).first() * P.DIA_MIN + ci)
    # minutos de servicio que terminan después del cierre (no equivale a horas extra de personal)
    out["horas_extra_min_dia"] = ult.clip(lower=0).mean()
    out["pacientes_dia"] = len(sis) / ndias
    return out
