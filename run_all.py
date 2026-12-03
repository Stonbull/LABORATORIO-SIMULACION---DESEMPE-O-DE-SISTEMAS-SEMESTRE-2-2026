"""Ejecuta el pipeline completo del trabajo, en orden y deteniéndose si algo falla."""
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent

COMANDOS = [
    ("validate.py", "Validación del motor"),
    ("run_base.py", "Escenario base"),
    ("run_sweep.py", "Barrido de carga"),
    ("mejoras.py", "Re-simulación de mejoras"),
    ("analisis_mejoras.py", "Análisis de mejoras"),
    ("sens_analisis.py", "Sensibilidad del analizador"),
    ("sens_supuestos.py", "Sensibilidad de supuestos y robustez de mejoras"),
    ("build_economia.py", "Planilla económica"),
]


def main():
    for script, nombre in COMANDOS:
        print(f"\n=== {nombre} ({script}) ===", flush=True)
        subprocess.run([sys.executable, str(RAIZ / script)], cwd=RAIZ, check=True)
    print("\nPipeline completo: OK", flush=True)


if __name__ == "__main__":
    main()
