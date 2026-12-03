"""Parámetros del modelo del laboratorio clínico (unidades: minutos).

Cada parámetro lleva su estado:
  FUENTE   -> respaldado por una fuente citada (ver README / PARAMETROS)
  DERIVADO -> calculado a partir de una fuente bajo un supuesto declarado
  SUPUESTO -> sin fuente; se declara y se somete a sensibilidad
"""
import math

# --- Simulación -----------------------------------------------------------
DIA_MIN = 1440
HORIZONTE_DIAS = 12      # días simulados por réplica
WARMUP_DIAS = 1          # día 0 se descarta
DIAS_ANALIZADOS = list(range(1, HORIZONTE_DIAS - 1))  # días 1..10; el último solo drena
N_REPLICAS = 30
SEED_BASE = 20261202

# --- Horario y demanda ----------------------------------------------------
APERTURA_H, CIERRE_H = 7, 15                       # SUPUESTO
PERFIL_HORARIO = [0.30, 0.26, 0.17, 0.10, 0.07, 0.05, 0.03, 0.02]  # SUPUESTO (punta matinal por ayuno)
PACIENTES_DIA = 160                                # SUPUESTO (punta 07-08 = 48 pac/h)
PROP_URGENTE = 0.15                                # SUPUESTO
P_REPETICION = 0.003                               # FUENTE: 1,93 a 3,20 errores preanalíticos por 1000 muestras
CLASES = ["Urgente", "Ambulatorio"]
PRIORIDAD = {"Urgente": 0, "Ambulatorio": 1}       # menor número = mayor prioridad

# --- Red ------------------------------------------------------------------
NODOS = ["Admision", "Toma", "Analisis", "Validacion"]
SERVIDORES = [2, 3, 1, 1]                           # s=3 en toma de muestras

FACTOR_UTIL_ANALIZADOR = 0.70                       # SUPUESTO sobre capacidad nominal
CAP_NOMINAL_ANALIZADOR_H = 100                      # FUENTE: Sysmex XN-1000, hasta 100 muestras/h por módulo

# (media en minutos, coeficiente de variación)
SERVICIO = {
    "Admision":   (2.0, 0.50),                                     # SUPUESTO
    "Toma":       (2.7, 0.55),                                     # media: FUENTE (2,3-3,0 min); CV: SUPUESTO conservador (ver README)
    "Analisis":   (60.0 / (CAP_NOMINAL_ANALIZADOR_H * FACTOR_UTIL_ANALIZADOR), 0.30),  # media: FUENTE+SUPUESTO; CV: SUPUESTO
    "Validacion": (0.6, 0.50),                                     # SUPUESTO
}

# --- Umbral de servicio ---------------------------------------------------
SLA_TOMA_MIN = 10.0     # FUENTE (referencia externa): meta de tomar muestra <=10 min desde la llegada para el 90 % de los pacientes
SLA_PERCENTIL = 90

# --- Barrido de carga -----------------------------------------------------
FACTORES_CARGA = [0.6, 0.8, 1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.75, 2.0]


def lognorm_params(media, cv):
    """(mu, sigma) de la normal subyacente para una lognormal con media y CV dados."""
    s2 = math.log(1.0 + cv ** 2)
    return math.log(media) - s2 / 2.0, math.sqrt(s2)


class Turnos:
    """Número de servidores de un nodo con refuerzos en tramos del día (minutos desde las 00:00)."""
    def __init__(self, base, tramos=()):
        self.base, self.tramos = base, tuple(tramos)   # tramos: (inicio_min, fin_min, n_servidores)

    def cap(self, lo, hi):
        """Servidor-minutos disponibles entre lo y hi (minutos del día)."""
        c = self.base * (hi - lo)
        for a, b, n in self.tramos:
            c += (n - self.base) * max(0, min(hi, b) - max(lo, a))
        return c


def cap_nodo(spec, lo, hi):
    return spec.cap(lo, hi) if isinstance(spec, Turnos) else spec * (hi - lo)


# --- Escenarios de mejora (Admisión es el cuello de botella en el escenario base) ---
ESCENARIOS = {
    "Base": [2, 3, 1, 1],
    "A_refuerzo_punta_07_09": [Turnos(2, [(7 * 60, 9 * 60, 3)]), 3, 1, 1],   # 3er servidor solo 07:00-09:00
    "B_tercer_servidor_permanente": [3, 3, 1, 1],
    "C_refuerzo_admision_y_toma_07_09": [Turnos(2, [(7 * 60, 9 * 60, 3)]), Turnos(3, [(7 * 60, 9 * 60, 4)]), 1, 1],
}
FACTORES_MEJORA = [1.0, 1.05, 1.1, 1.15, 1.2, 1.25, 1.3, 1.4, 1.5, 1.55, 1.6, 1.65, 1.7, 1.75, 2.0]
