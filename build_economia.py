"""Genera economia/economia_laboratorio.xlsx (fórmulas vivas) a partir de results/sweep.csv."""
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.comments import Comment

F = "Arial"
azul = Font(name=F, size=10, color="0000FF")
negro = Font(name=F, size=10)
neg_b = Font(name=F, size=10, bold=True)
tit = Font(name=F, size=13, bold=True)
hdr_font = Font(name=F, size=10, bold=True, color="FFFFFF")
hdr_fill = PatternFill("solid", fgColor="003366")          # azul institucional (referencial)
amarillo = PatternFill("solid", fgColor="FFFF00")
gris = PatternFill("solid", fgColor="EEEEEE")
CLP = '"$"#,##0;("$"#,##0);"-"'
PCT = '0.0%'
borde = Border(bottom=Side(style="thin", color="BBBBBB"))

wb = Workbook()
ws = wb.active
ws.title = "Supuestos"


def header(sheet, row, labels):
    for i, t in enumerate(labels, start=1):
        c = sheet.cell(row=row, column=i, value=t)
        c.font, c.fill = hdr_font, hdr_fill
        c.alignment = Alignment(wrap_text=True, vertical="center")


def put(sheet, ref, value, font=negro, fmt=None, fill=None):
    c = sheet[ref]
    c.value = value
    c.font = font
    if fmt: c.number_format = fmt
    if fill: c.fill = fill
    return c


ws["A1"] = "Supuestos económicos – Laboratorio clínico (modelo de colas en CIW)"; ws["A1"].font = tit
ws["A2"] = ("Azul = dato de entrada · negro = fórmula · amarillo = supuesto clave SIN fuente (el grupo debe justificarlo o cambiarlo). "
            "Estado: FUENTE / DERIVADO / SUPUESTO.")
ws["A2"].font = Font(name=F, size=9, italic=True)

header(ws, 4, ["Parámetro", "Valor", "Unidad", "Estado", "Fuente / justificación"])
filas = [
    (5, "Pacientes por día (nominal)", 160, "pac/día", "SUPUESTO", "Igual a PACIENTES_DIA en params.py; punta 07-08 = 30 % del día (48 pac/h). Perfil horario: SUPUESTO.", "0", True),
    (6, "Días hábiles por mes", 22, "días", "SUPUESTO", "Lunes a viernes.", "0", True),
]
for r, a, v, u, e, s, fmt, key in filas:
    put(ws, f"A{r}", a); put(ws, f"B{r}", v, azul, fmt, amarillo if e == "SUPUESTO" else None)
    put(ws, f"C{r}", u); put(ws, f"D{r}", e); put(ws, f"E{r}", s)

header(ws, 8, ["Examen (arancel, CLP, ambulatorio)", "Valor Fonasa", "Valor ref. Isapre", "Valor público", "Fuente"])
src = "Arancel de exámenes de laboratorio, Clínica Las Condes, 16-03-2026 (columnas asignadas según encabezado; verificar en el PDF)."
datos = [(9, "Hemograma", 4980, 20178, 33178), (10, "Glicemia", 2020, 5194, 7237), (11, "Perfil lipídico", 10030, 29638, 66293)]
for r, n, a, b, c in datos:
    put(ws, f"A{r}", n)
    for col, v in zip("BCD", (a, b, c)):
        put(ws, f"{col}{r}", v, azul, CLP)
    put(ws, f"E{r}", src)
put(ws, "A12", "Ticket por paciente (orden típica de 3 exámenes)", neg_b)
for col in "BCD":
    put(ws, f"{col}12", f"=SUM({col}9:{col}11)", negro, CLP)
put(ws, "E12", "La composición de la orden (hemograma + glicemia + perfil lipídico) es SUPUESTO.")
put(ws, "A13", "Ponderación de pagadores")
for col, v in zip("BCD", (1, 0, 0)):
    put(ws, f"{col}13", v, azul, PCT, amarillo)
put(ws, "E13", "SUPUESTO: base conservadora = 100 % Fonasa. La mezcla real no tiene fuente.")
put(ws, "A14", "Verificación (debe sumar 100 %)"); put(ws, "B14", "=SUM(B13:D13)", negro, PCT)
put(ws, "A15", "Ticket promedio por paciente", neg_b); put(ws, "B15", "=SUMPRODUCT(B12:D12,B13:D13)/B14", negro, CLP)
put(ws, "C15", "CLP"); put(ws, "D15", "DERIVADO")

header(ws, 17, ["Cargo", "Personas", "Sueldo mensual (CLP)", "Estado", "Fuente / justificación"])
cargos = [
    (18, "Admisión", 2, 579414, "SUPUESTO", "Proxy: sueldo medio de 'asistente de laboratorio' (chiletrabajos.cl, jul-2026). No hay fuente para administrativo."),
    (19, "Toma de muestras (TENS)", 3, 579414, "SUPUESTO", "Mismo proxy; no se encontró fuente para TENS."),
    (20, "Tecnólogo médico (análisis y validación)", 2, 1100000, "FUENTE", "Aviso de tecnólogo médico en laboratorio (Quilpué, chiletrabajos.cl). Rango en avisos: $630.000 a $1.400.000."),
]
for r, a, n, s, e, f in cargos:
    put(ws, f"A{r}", a); put(ws, f"B{r}", n, azul, "0"); put(ws, f"C{r}", s, azul, CLP, amarillo if e == "SUPUESTO" else None)
    put(ws, f"D{r}", e); put(ws, f"E{r}", f)
put(ws, "A21", "Factor costo empresa sobre sueldo"); put(ws, "B21", 1.25, azul, "0.00", amarillo)
put(ws, "D21", "SUPUESTO"); put(ws, "E21", "Sin fuente (cargas patronales, vacaciones, etc.). Sensibilidad 1,15 a 1,35.")

header(ws, 23, ["Otros costos y umbral", "Valor", "Unidad", "Estado", "Fuente / justificación"])
otros = [
    (24, "Reactivos e insumos", 0.30, "% del ingreso", "SUPUESTO", "Sin fuente. Equipos en comodato incluidos en reactivos (sin CAPEX).", PCT),
    (25, "Arriendo y servicios básicos", 4000000, "CLP/mes", "SUPUESTO", "Sin fuente.", CLP),
    (26, "Otros (dirección técnica, cobranza, acreditación, transporte, seguros)", 0.15, "% del ingreso", "SUPUESTO", "Sin fuente. Sin estos costos el margen sería una cota superior poco creíble.", PCT),
    (27, "Umbral de servicio: P90 llegada → fin de toma", 10, "min", "FUENTE (referencia externa)", "Meta de tomar la muestra en ≤ 10 min para el 90 % de los pacientes (estudio Lean en hospital, PubMed 19926584).", "0"),
    (28, "Jornada completa", 42, "h/semana", "SUPUESTO", "Reducción gradual de la jornada ordinaria (ley de 40 horas); avisos de empleo citan 42 y 44 h. Verificar la vigente.", "0"),
    (29, "Horas diarias de refuerzo (escenario A)", 2, "h/día", "DISEÑO", "Tramo 07:00-09:00 simulado en CIW.", "0"),
]
for r, a, v, u, e, f, fmt in otros:
    put(ws, f"A{r}", a); put(ws, f"B{r}", v, azul, fmt, amarillo if e == "SUPUESTO" else None)
    put(ws, f"C{r}", u); put(ws, f"D{r}", e); put(ws, f"E{r}", f)
for col, w in zip("ABCDE", (56, 16, 20, 26, 95)):
    ws.column_dimensions[col].width = w
ws.freeze_panes = "A5"

# ---------------- Resultados ----------------
rs = wb.create_sheet("Resultados")
rs["A1"] = "Estado de resultados mensual (carga nominal)"; rs["A1"].font = tit
header(rs, 3, ["Concepto", "CLP / mes", "% del ingreso"])
S = "Supuestos!"
filas = [
    (4, "Pacientes por mes", f"={S}B5*{S}B6", "#,##0"),
    (5, "Ticket promedio por paciente", f"={S}B15", CLP),
    (6, "Ingresos", "=B4*B5", CLP),
    (7, "Personal (con costo empresa)", f"=({S}B18*{S}C18+{S}B19*{S}C19+{S}B20*{S}C20)*{S}B21", CLP),
    (8, "Reactivos e insumos", f"=B6*{S}B24", CLP),
    (9, "Arriendo y servicios", f"={S}B25", CLP),
    (10, "Otros costos", f"=B6*{S}B26", CLP),
    (11, "Costos totales", "=SUM(B7:B10)", CLP),
    (12, "Margen mensual", "=B6-B11", CLP),
]
for r, a, f, fmt in filas:
    put(rs, f"A{r}", a, neg_b if r in (6, 11, 12) else negro); put(rs, f"B{r}", f, negro, fmt)
    if r >= 6:
        put(rs, f"C{r}", f"=IF($B$6=0,0,B{r}/$B$6)", negro, PCT)
put(rs, "A13", "Margen %", neg_b); put(rs, "B13", "=IF(B6=0,0,B12/B6)", negro, PCT)
put(rs, "A15", "Costos fijos (personal + arriendo)"); put(rs, "B15", "=B7+B9", negro, CLP)
put(rs, "A16", "Margen de contribución por paciente"); put(rs, "B16", f"=B5*(1-{S}B24-{S}B26)", negro, CLP)
put(rs, "A17", "Punto de equilibrio (pacientes/mes)"); put(rs, "B17", "=IF(B16<=0,0,B15/B16)", negro, "#,##0")
put(rs, "A18", "Punto de equilibrio (pacientes/día)"); put(rs, "B18", f"=B17/{S}B6", negro, "0.0")
rs["A20"] = ("Advertencia: el margen depende de supuestos sin fuente (reactivos, arriendo, otros costos, mezcla de pagadores). "
             "Tratarlo como valor preliminar y defenderlo con la hoja Sensibilidad.")
rs["A20"].font = Font(name=F, size=9, italic=True)
for col, w in zip("ABC", (46, 18, 16)):
    rs.column_dimensions[col].width = w

# ---------------- Sensibilidad ----------------
sn = wb.create_sheet("Sensibilidad")
sn["A1"] = "Sensibilidad del margen mensual (una variable a la vez)"; sn["A1"].font = tit
header(sn, 3, ["Escenario", "Ticket (CLP)", "Reactivos (% ingreso)", "Sueldo tecnólogo médico", "Factor costo empresa", "Pacientes/día", "Margen mensual", "Margen %"])
base = {"B": f"={S}B15", "C": f"={S}B24", "D": f"={S}C20", "E": f"={S}B21", "F": f"={S}B5"}
fmts = {"B": CLP, "C": PCT, "D": CLP, "E": "0.00", "F": "0"}
esc = [
    ("Base", {}),
    ("Reactivos 20 %", {"C": 0.20}), ("Reactivos 45 %", {"C": 0.45}),
    ("Sueldo TM $630.000", {"D": 630000}), ("Sueldo TM $1.400.000", {"D": 1400000}),
    ("Costo empresa 1,15", {"E": 1.15}), ("Costo empresa 1,35", {"E": 1.35}),
    ("Pagador: 100 % Isapre (ref.)", {"B": f"={S}C12"}),
    ("Pagador: 100 % público", {"B": f"={S}D12"}),
    ("Pagador: 50 % Fonasa / 50 % Isapre", {"B": f"=AVERAGE({S}B12,{S}C12)"}),
    ("Adverso: reactivos 45 %, TM $1.400.000, costo empresa 1,35", {"C": 0.45, "D": 1400000, "E": 1.35}),
]
for i, (nombre, ov) in enumerate(esc):
    r = 4 + i
    put(sn, f"A{r}", nombre)
    for col in "BCDEF":
        if col in ov:
            v = ov[col]
            put(sn, f"{col}{r}", v, negro if isinstance(v, str) else azul, fmts[col])
        else:
            put(sn, f"{col}{r}", base[col] if r == 4 else f"=${col}$4", negro, fmts[col])
    put(sn, f"G{r}", (f"=F{r}*{S}$B$6*B{r}*(1-C{r}-{S}$B$26)"
                      f"-(({S}$B$18*{S}$C$18+{S}$B$19*{S}$C$19+{S}$B$20*D{r})*E{r})-{S}$B$25"), negro, CLP)
    put(sn, f"H{r}", f"=IF(F{r}*{S}$B$6*B{r}=0,0,G{r}/(F{r}*{S}$B$6*B{r}))", negro, PCT)
for col, w in zip("ABCDEFGH", (58, 16, 20, 24, 20, 14, 18, 12)):
    sn.column_dimensions[col].width = w

# ---------------- Carga vs margen ----------------
cm = wb.create_sheet("Carga vs margen")
cm["A1"] = "Carga, desempeño simulado y margen (misma dotación en todos los niveles)"; cm["A1"].font = tit
cm["A2"] = "Columnas F-G vienen de results/sweep.csv (30 réplicas por nivel, IC95 en el CSV); el resto son fórmulas."
cm["A2"].font = Font(name=F, size=9, italic=True)
header(cm, 4, ["Factor de carga", "Pacientes/día", "Ingresos mensuales", "Margen mensual", "Margen %",
               "P90 llegada→fin de toma (min, simulación)", "Tiempo medio en sistema (min, simulación)", "¿Cumple umbral?"])
sw = pd.read_csv("results/sweep.csv")
for i, row in sw.iterrows():
    r = 5 + i
    put(cm, f"A{r}", float(row.factor_carga), azul, "0.00")
    put(cm, f"B{r}", f"=A{r}*{S}$B$5", negro, "0")
    put(cm, f"C{r}", f"=B{r}*{S}$B$6*{S}$B$15", negro, CLP)
    put(cm, f"D{r}", f"=C{r}*(1-{S}$B$24-{S}$B$26)-Resultados!$B$7-{S}$B$25", negro, CLP)
    put(cm, f"E{r}", f"=IF(C{r}=0,0,D{r}/C{r})", negro, PCT)
    put(cm, f"F{r}", round(float(row.PreToma_total_p90), 2), azul, "0.0")
    put(cm, f"G{r}", round(float(row.T_sistema_media), 2), azul, "0.0")
    put(cm, f"H{r}", f'=IF(F{r}<={S}$B$27,"Sí","No")', negro)
for col, w in zip("ABCDEFGH", (14, 14, 20, 20, 12, 26, 28, 16)):
    cm.column_dimensions[col].width = w
cm.row_dimensions[4].height = 45

# ---------------- Mejoras ----------------
mj = wb.create_sheet("Mejoras")
mj["A1"] = "Mejoras en Admisión: costo y margen en el límite de servicio"; mj["A1"].font = tit
mj["A2"] = ("Columnas D-E vienen de results/mejoras_resumen.csv y mejoras_limites.csv (30 réplicas, mismas semillas, interpolación lineal "
            "sobre la grilla de cargas); el resto son fórmulas.")
mj["A2"].font = Font(name=F, size=9, italic=True)
header(mj, 4, ["Escenario", "Dotación en la punta (07:00-09:00)", "Costo incremental (CLP/mes)", "P90 en carga nominal (min, simulación)",
               "Factor de carga en el límite (simulación)", "Pacientes/día en el límite", "Ingresos mensuales en el límite",
               "Margen mensual en el límite", "Margen mensual a carga nominal", "Δ margen en el límite vs Base",
               "Pacientes/día adicionales para pagar la mejora"])
lim = pd.read_csv("results/mejoras_limites.csv").set_index("escenario")
rsm = pd.read_csv("results/mejoras_resumen.csv")
esc_f = [("Base", "Base", "2 (fijo)"), ("A_refuerzo_punta_07_09", "A: refuerzo en Admisión 07:00-09:00", "Admisión 2+1, de 07:00 a 09:00"),
         ("B_tercer_servidor_permanente", "B: 3.º servidor permanente", "Admisión 3 (fijo)"),
         ("C_refuerzo_admision_y_toma_07_09", "C: refuerzo en Admisión y Toma", "Admisión 2+1 y Toma 3+1, de 07:00 a 09:00")]
for i, (key, nombre, srv) in enumerate(esc_f):
    r = 5 + i
    put(mj, f"A{r}", nombre, neg_b); put(mj, f"B{r}", srv)
    if key == "Base":
        put(mj, f"C{r}", 0, azul, CLP)
    elif key.startswith("A_"):
        put(mj, f"C{r}", f"={S}C18*{S}B21*({S}B29*{S}B6)/({S}B28*52/12)", negro, CLP)
    elif key.startswith("C_"):
        put(mj, f"C{r}", f"=({S}C18+{S}C19)*{S}B21*({S}B29*{S}B6)/({S}B28*52/12)", negro, CLP)
    else:
        put(mj, f"C{r}", f"={S}C18*{S}B21", negro, CLP)
    p90 = float(rsm[(rsm.escenario == key) & (rsm.factor_carga == 1.0)].PreToma_total_p90.iloc[0])
    put(mj, f"D{r}", round(p90, 2), azul, "0.0")
    put(mj, f"E{r}", round(float(lim.loc[key, "factor_limite"]), 2), azul, "0.00")
    put(mj, f"F{r}", f"=E{r}*{S}$B$5", negro, "0")
    put(mj, f"G{r}", f"=F{r}*{S}$B$6*{S}$B$15", negro, CLP)
    put(mj, f"H{r}", f"=G{r}*(1-{S}$B$24-{S}$B$26)-Resultados!$B$7-C{r}-{S}$B$25", negro, CLP)
    put(mj, f"I{r}", f"=Resultados!$B$12-C{r}", negro, CLP)
    put(mj, f"J{r}", f"=H{r}-$H$5", negro, CLP)
    put(mj, f"K{r}", f"=IF(C{r}=0,0,C{r}/({S}$B$6*{S}$B$15*(1-{S}$B$24-{S}$B$26)))", negro, "0.0")
mj["A10"] = "El costo de A y C es la prorrata de sueldos de jornada completa (con costo empresa) por las horas de refuerzo: SUPUESTO."
mj["A11"] = "El margen en el límite supone que hay demanda para llenar esa capacidad y que Análisis y Validación absorben el mayor volumen sin personal adicional; la simulación no modela la demanda."
mj["A12"] = "Nodo con mayor espera en el camino del umbral (llegada → fin de toma): Admisión en Base y en C, Toma en A y B (results/mejoras_limites.csv)."
for a in ("A10", "A11", "A12"):
    mj[a].font = Font(name=F, size=9, italic=True)
for col, w in zip("ABCDEFGHIJK", (30, 32, 22, 22, 22, 18, 22, 22, 22, 22, 24)):
    mj.column_dimensions[col].width = w
mj.row_dimensions[4].height = 58
mj.column_dimensions["B"].width = 40

wb.save("economia/economia_laboratorio.xlsx")
print("ok")
