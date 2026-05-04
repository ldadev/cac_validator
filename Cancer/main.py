"""
Validador CAC 2026 - Motor principal.

Uso:
    python main.py <archivo.txt> [--encoding ansi|utf8]
"""
import sys
import argparse
from pathlib import Path
from datetime import datetime

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

# Ajustar path para imports locales
sys.path.insert(0, str(Path(__file__).parent))
from src.config_loader import cargar_variables, cargar_reglas, get_var_map
from src.validaciones import validar_campo
from src.reglas_cruzadas import aplicar_reglas

# ──────────────────────────────────────────────
# CONSTANTES
# ──────────────────────────────────────────────
CAMPOS_ESPERADOS = 166  # variables definidas en el Excel de configuración

# Orden de los var_id tal como aparecen en el TXT (168 campos)
# Las subvariables 46.1-46.8, 53.1-53.9, 66.1-66.9, 114.1-114.6 ocupan campos propios
VAR_ORDER = [
    "1","2","3","4","5","6","7","8","9","10",
    "11","12","13","14","15","16","17","18","19","20",
    "21","22","23","24","25","26","27","28","29","30",
    "31","32","33","34","35","36","37","38","39","40",
    "41","42","43","44","45","46",
    "46.1","46.2","46.3","46.4","46.5","46.6","46.7","46.8",
    "47","48","49","50","51","52","53",
    "53.1","53.2","53.3","53.4","53.5","53.6","53.7","53.8","53.9",
    "54","55","56","57","58","59","60","61","62","63","64","65","66",
    "66.1","66.2","66.3","66.4","66.5","66.6","66.7","66.8","66.9",
    "67","68","69","70","71","72","73",
    "74","75","76","77","78","79","80","81","82","83","84","85",
    "86","87","88","89","90","91","92","93","94","95","96",
    "97","98","99","100","101","102","103","104","105",
    "106","107","108","109","110",
    "111","112","113","114",
    "114.1","114.2","114.3","114.4","114.5","114.6",
    "115","116","117","118","119","120","121","122","123","124",
    "125","126","127","128","129","130","131","132","133","134",
]

# ──────────────────────────────────────────────
# LECTURA DEL TXT
# ──────────────────────────────────────────────

def leer_txt(ruta: Path, encoding: str = "latin-1") -> list[list[str]]:
    """Lee el TXT y retorna lista de filas (cada fila = lista de campos)."""
    filas = []
    with open(ruta, encoding=encoding, errors="replace") as f:
        for linea in f:
            linea = linea.rstrip("\n\r")
            campos = linea.split("\t")
            filas.append(campos)
    return filas


def fila_a_dict(campos: list[str]) -> dict:
    """Convierte lista de campos a dict {var_id: valor}."""
    resultado = {}
    for i, var_id in enumerate(VAR_ORDER):
        resultado[var_id] = campos[i] if i < len(campos) else ""
    return resultado


# ──────────────────────────────────────────────
# VALIDACIÓN
# ──────────────────────────────────────────────

def validar_fila(num_fila: int, campos: list[str], var_map: dict, reglas: list[dict]) -> dict:
    """Valida una fila completa. Retorna dict con resultado."""
    errores = []

    # 1. Número de campos
    n = len(campos)
    if n != CAMPOS_ESPERADOS:
        errores.append(f"Número de campos: {n} (esperado {CAMPOS_ESPERADOS})")

    # Convertir a dict
    fila_dict = fila_a_dict(campos)

    # 2. Validaciones campo a campo
    for var_id, valor in fila_dict.items():
        if var_id in var_map:
            errs = validar_campo(var_id, valor, var_map[var_id])
            errores.extend(errs)

    # 3. Reglas cruzadas
    errs_cruzados = aplicar_reglas(fila_dict, reglas)
    errores.extend(errs_cruzados)

    # Identificador del paciente para el reporte
    id_tipo = fila_dict.get("5", "")
    id_num = fila_dict.get("6", "")
    nombre = f"{fila_dict.get('1','')} {fila_dict.get('3','')}".strip()

    return {
        "fila": num_fila,
        "paciente": f"{nombre} ({id_tipo}{id_num})" if id_num else f"Fila {num_fila}",
        "id_tipo": id_tipo,
        "id_num": id_num,
        "num_campos": n,
        "errores": errores,
        "estado": "ERROR" if errores else "OK",
    }


# ──────────────────────────────────────────────
# GENERACIÓN DEL REPORTE EXCEL
# ──────────────────────────────────────────────

def _estilo_header(ws, fila, cols, color="1F497D"):
    fill = PatternFill("solid", start_color=color)
    font = Font(bold=True, color="FFFFFF", name="Arial", size=10)
    alin = Alignment(horizontal="center", vertical="center", wrap_text=True)
    for col in range(1, cols + 1):
        cell = ws.cell(row=fila, column=col)
        cell.fill = fill
        cell.font = font
        cell.alignment = alin


def _borde_fino():
    lado = Side(style="thin", color="AAAAAA")
    return Border(left=lado, right=lado, top=lado, bottom=lado)


def generar_reporte(resultados: list[dict], ruta_txt: Path, ruta_salida: Path):
    wb = Workbook()

    # ── Hoja 1: Resumen ──
    ws_res = wb.active
    ws_res.title = "Resumen"

    total = len(resultados)
    con_error = sum(1 for r in resultados if r["estado"] == "ERROR")
    sin_error = total - con_error
    total_errores = sum(len(r["errores"]) for r in resultados)

    ws_res.column_dimensions["A"].width = 35
    ws_res.column_dimensions["B"].width = 20

    ws_res.append(["REPORTE DE VALIDACIÓN CAC 2026"])
    ws_res["A1"].font = Font(bold=True, size=14, color="1F497D", name="Arial")
    ws_res.append(["Archivo validado:", ruta_txt.name])
    ws_res.append(["Fecha validación:", datetime.now().strftime("%Y-%m-%d %H:%M:%S")])
    ws_res.append([])
    ws_res.append(["RESUMEN"])
    ws_res["A5"].font = Font(bold=True, size=11, name="Arial")
    ws_res.append(["Total registros:", total])
    ws_res.append(["Registros sin errores:", sin_error])
    ws_res.append(["Registros con errores:", con_error])
    ws_res.append(["Total errores encontrados:", total_errores])
    ws_res.append(["Tasa de calidad:", f"=B7/B6" if total > 0 else "0%"])
    ws_res["B10"].number_format = "0.0%"

    # ── Hoja 2: Detalle errores ──
    ws_det = wb.create_sheet("Detalle errores")
    headers_det = ["Fila TXT", "Paciente", "Tipo ID", "Número ID", "# Campos", "# Errores", "Estado", "Errores (detalle)"]
    ws_det.append(headers_det)
    _estilo_header(ws_det, 1, len(headers_det))

    for r in resultados:
        errores_txt = " | ".join(r["errores"]) if r["errores"] else ""
        ws_det.append([
            r["fila"],
            r["paciente"],
            r["id_tipo"],
            r["id_num"],
            r["num_campos"],
            len(r["errores"]),
            r["estado"],
            errores_txt,
        ])
        # Colorear fila según estado
        fila_excel = ws_det.max_row
        color_fila = "FFF2CC" if r["estado"] == "ERROR" else "E2EFDA"
        fill = PatternFill("solid", start_color=color_fila)
        for col in range(1, len(headers_det) + 1):
            ws_det.cell(row=fila_excel, column=col).fill = fill
            ws_det.cell(row=fila_excel, column=col).border = _borde_fino()
            ws_det.cell(row=fila_excel, column=col).font = Font(name="Arial", size=9)

    # Anchos columnas detalle
    anchos = [8, 35, 8, 18, 10, 10, 10, 120]
    for i, a in enumerate(anchos, 1):
        ws_det.column_dimensions[get_column_letter(i)].width = a
    ws_det.freeze_panes = "A2"
    ws_det.auto_filter.ref = ws_det.dimensions

    # ── Hoja 3: Errores por variable ──
    ws_var = wb.create_sheet("Errores por variable")
    conteo_var: dict[str, int] = {}
    for r in resultados:
        for err in r["errores"]:
            # Extraer var_id del mensaje "VAR{id}:" o "[CR{n}] VAR{id}:"
            import re
            m = re.search(r"VAR([\d.]+):", err)
            if m:
                clave = f"VAR{m.group(1)}"
                conteo_var[clave] = conteo_var.get(clave, 0) + 1

    ws_var.append(["Variable", "Cantidad de errores"])
    _estilo_header(ws_var, 1, 2)
    for var_id, cnt in sorted(conteo_var.items(), key=lambda x: -x[1]):
        ws_var.append([var_id, cnt])
    ws_var.column_dimensions["A"].width = 20
    ws_var.column_dimensions["B"].width = 22

    wb.save(ruta_salida)
    return ruta_salida


# ──────────────────────────────────────────────
# MAIN
# ──────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Validador CAC 2026")
    parser.add_argument("archivo", help="Ruta al archivo .txt a validar")
    parser.add_argument("--encoding", default="latin-1",
                        help="Codificación del archivo (default: latin-1 / ANSI)")
    args = parser.parse_args()

    ruta_txt = Path(args.archivo)
    if not ruta_txt.exists():
        print(f"ERROR: Archivo no encontrado: {ruta_txt}")
        sys.exit(1)

    print(f"\n{'='*60}")
    print(f"  VALIDADOR CAC 2026")
    print(f"{'='*60}")
    print(f"  Archivo : {ruta_txt.name}")
    print(f"  Encoding: {args.encoding}")

    # Cargar config
    print("\n[1/4] Cargando definición de variables...")
    df_vars = cargar_variables()
    var_map = get_var_map(df_vars)
    print(f"      {len(var_map)} variables cargadas.")

    print("[2/4] Cargando reglas cruzadas...")
    df_reglas = cargar_reglas()
    reglas = df_reglas.to_dict(orient="records")
    print(f"      {len(reglas)} reglas cargadas.")

    # Leer TXT
    print("[3/4] Leyendo y validando registros...")
    filas = leer_txt(ruta_txt, args.encoding)
    resultados = []
    for i, campos in enumerate(filas, start=1):
        res = validar_fila(i, campos, var_map, reglas)
        resultados.append(res)
        estado_icon = "✓" if res["estado"] == "OK" else f"✗ ({len(res['errores'])} err)"
        print(f"      Fila {i:4d}: {estado_icon}  {res['paciente'][:50]}")

    # Generar reporte
    print("[4/4] Generando reporte Excel...")
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    nombre_base = ruta_txt.stem
    ruta_salida = Path(__file__).parent / "output" / f"{ts}_{nombre_base}_reporte.xlsx"
    ruta_salida.parent.mkdir(exist_ok=True)
    generar_reporte(resultados, ruta_txt, ruta_salida)

    # Resumen final
    total = len(resultados)
    con_error = sum(1 for r in resultados if r["estado"] == "ERROR")
    total_errs = sum(len(r["errores"]) for r in resultados)

    print(f"\n{'='*60}")
    print(f"  RESULTADO")
    print(f"{'='*60}")
    print(f"  Registros  : {total}")
    print(f"  Con errores: {con_error}")
    print(f"  Sin errores: {total - con_error}")
    print(f"  Total errs : {total_errs}")
    print(f"  Reporte    : {ruta_salida}")
    print(f"{'='*60}\n")

    return 0 if con_error == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
