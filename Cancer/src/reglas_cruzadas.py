"""Validación de reglas cruzadas entre variables."""
from datetime import datetime


def _parse_fecha(s: str):
    try:
        return datetime.strptime(s, "%Y-%m-%d").date()
    except Exception:
        return None


def _expandir_rango(rango_str: str) -> list[str]:
    """
    Expande '46-73' → ['46', '46.1', ..., '73']  aproximado.
    Para rangos simples tipo '62-73' genera la lista de enteros.
    """
    ids = []
    for parte in rango_str.split(","):
        parte = parte.strip()
        if "-" in parte and not parte.startswith("-"):
            try:
                ini, fin = parte.split("-")
                ini_base = int(ini.split(".")[0])
                fin_base = int(fin.split(".")[0])
                for n in range(ini_base, fin_base + 1):
                    ids.append(str(n))
                    # subvariables conocidas
                    for sub in ["1","2","3","4","5","6","7","8","9"]:
                        ids.append(f"{n}.{sub}")
            except ValueError:
                ids.append(parte)
        else:
            ids.append(parte)
    return ids


def aplicar_reglas(fila: dict, reglas: list[dict]) -> list[str]:
    """
    Aplica las reglas cruzadas a una fila (dict var_id→valor).
    Retorna lista de mensajes de error.
    """
    errores = []

    for r in reglas:
        rid = r.get("id", "")
        var_cond = str(r.get("var_condicion", "")).strip()
        val_cond = str(r.get("valor_condicion", "")).strip()
        var_res_raw = str(r.get("var_resultado", "")).strip()
        vals_validos_raw = str(r.get("valores_validos", "")).strip()

        val_actual = fila.get(var_cond, "")

        # Evaluar condición
        condicion_cumplida = False
        if val_cond.startswith("startswith:"):
            prefijo = val_cond.replace("startswith:", "")
            condicion_cumplida = val_actual.startswith(prefijo)
        elif val_cond == "any":
            condicion_cumplida = True
        elif "," in val_cond:
            condicion_cumplida = val_actual in [v.strip() for v in val_cond.split(",")]
        elif val_cond.startswith("!"):
            condicion_cumplida = val_actual != val_cond[1:]
        else:
            condicion_cumplida = val_actual == val_cond

        if not condicion_cumplida:
            continue

        # Obtener variables resultado
        vars_resultado = _expandir_rango(var_res_raw)

        # Evaluar valores válidos esperados
        vals_validos = [v.strip() for v in vals_validos_raw.split(",") if v.strip()]

        for vr in vars_resultado:
            if vr not in fila:
                continue
            val_res = fila[vr]

            # Reglas especiales
            if rid == "CR16":
                d = _parse_fecha(val_res)
                if d and d > datetime(2026, 1, 1).date():
                    errores.append(f"[{rid}] VAR{vr}: fecha {val_res} posterior a 2026-01-01")
                continue

            if rid == "CR17":
                COMODINES_CR17 = {"1800-01-01", "1845-01-01", "1840-01-01"}
                d_nac = _parse_fecha(fila.get("7", ""))
                d_afil_raw = fila.get("16", "")
                # Si VAR16 es comodín de fecha desconocida, la regla no aplica
                if d_afil_raw in COMODINES_CR17:
                    continue
                d_afil = _parse_fecha(d_afil_raw)
                if d_nac and d_afil and d_nac > d_afil:
                    errores.append(f"[{rid}] VAR7 nacimiento ({fila.get('7')}) posterior a VAR16 afiliación ({fila.get('16')})")
                continue

            if rid == "CR19":
                if val_res != "2026-01-01":
                    errores.append(f"[{rid}] VAR134: fecha de corte debe ser 2026-01-01, encontrado '{val_res}'")
                continue

            # Reglas negativas (valor NO debe ser X)
            if vals_validos and vals_validos[0].startswith("!"):
                valor_prohibido = vals_validos[0][1:]
                if val_res == valor_prohibido:
                    errores.append(
                        f"[{rid}] VAR{vr}: valor '{val_res}' no permitido cuando VAR{var_cond}={val_actual}"
                    )
                continue

            # Regla de rango numérico (<=fecha)
            if vals_validos and vals_validos[0].startswith("<="):
                limite = vals_validos[0][2:]
                d_limite = _parse_fecha(limite)
                d_val = _parse_fecha(val_res)
                if d_limite and d_val and d_val > d_limite:
                    errores.append(
                        f"[{rid}] VAR{vr}: {val_res} posterior a límite {limite}"
                    )
                continue

            # Regla de referencia (>=varX)
            if vals_validos and vals_validos[0].startswith(">=var"):
                ref_var = vals_validos[0][3:]
                d_ref = _parse_fecha(fila.get(ref_var, ""))
                d_val = _parse_fecha(val_res)
                if d_ref and d_val and d_val < d_ref:
                    errores.append(
                        f"[{rid}] VAR{vr}: {val_res} anterior a VAR{ref_var} ({fila.get(ref_var)})"
                    )
                continue

            if rid == "CR05":
                # Cuando VAR45=98 (no recibió quimioterapia):
                # - VAR46.1–46.8: '97' (No Aplica hematolinfático) es válido además de '98'
                # - Fechas dependientes (VAR49, 58, 62, 71): comodín '1845-01-01' es válido
                COMODINES_FECHA_CR05 = {"98", "1845-01-01", "1800-01-01", "1840-01-01"}
                VARS_FECHA_CR05 = {"49", "58", "62", "71"}
                VARS_FASES_CR05 = {"46.1","46.2","46.3","46.4","46.5","46.6","46.7","46.8"}
                if vr in VARS_FASES_CR05:
                    if val_res not in {"97", "98"}:
                        errores.append(
                            f"[{rid}] VAR{vr}: '{val_res}' inválido cuando VAR{var_cond}={val_actual}. "
                            f"Esperado: 97, 98"
                        )
                elif vr in VARS_FECHA_CR05:
                    if val_res not in COMODINES_FECHA_CR05:
                        errores.append(
                            f"[{rid}] VAR{vr}: '{val_res}' inválido cuando VAR{var_cond}={val_actual}. "
                            f"Esperado: 98 o comodín de fecha"
                        )
                continue

            # CR11 excepción: cuando VAR61=97 (no aplica último ciclo),
            # '2' (No recibió intratecal) es válido en VAR70
            if rid == "CR11" and vr == "70":
                VALIDOS_CR11 = {"1", "2", "98", "1845-01-01", "1800-01-01"}
                if val_res not in VALIDOS_CR11:
                    errores.append(
                        f"[{rid}] VAR{vr}: '{val_res}' inválido cuando VAR{var_cond}={val_actual}. "
                        f"Esperado: 1, 2, 98"
                    )
                continue

            # Validación estándar: valor debe estar en lista válida
            if vals_validos and val_res not in vals_validos:
                errores.append(
                    f"[{rid}] VAR{vr}: '{val_res}' inválido cuando VAR{var_cond}={val_actual}. "
                    f"Esperado: {', '.join(vals_validos[:8])}"
                )

    return errores
