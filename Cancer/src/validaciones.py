"""Validaciones individuales para cada campo del TXT."""
import re
from datetime import date, datetime

DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
FECHA_CORTE = date(2026, 1, 1)
COMODINES_FECHA = {"1800-01-01", "1845-01-01", "1840-01-01"}

# Caracteres especiales prohibidos según instructivo
CHARS_PROHIBIDOS = re.compile(r"[&ñÑáéíóúÁÉÍÓÚüÜ#°´\']")


def _es_fecha_valida(valor: str) -> bool:
    """Verifica que el string sea una fecha AAAA-MM-DD parseable."""
    if not DATE_RE.match(valor):
        return False
    try:
        datetime.strptime(valor, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def validar_campo(var_id: str, valor: str, var_def: dict) -> list[str]:
    """
    Valida un solo campo contra su definición.
    Retorna lista de mensajes de error (vacía = OK).
    """
    errores = []
    tipo = var_def.get("tipo", "")
    valores_perm = [v.strip() for v in var_def.get("valores_permitidos", "").split(",") if v.strip()]
    comodin_desc = var_def.get("comodin_desconocido", "").strip()
    comodin_na = var_def.get("comodin_na", "").strip()
    comodin_otro = var_def.get("comodin_otro", "").strip()
    obligatorio = var_def.get("obligatorio", "").upper() == "SI"

    # Campo vacío
    if valor == "":
        if obligatorio:
            errores.append(f"VAR{var_id}: campo vacío (obligatorio)")
        return errores

    # VAR129 (Novedad clínica) se trata siempre como catálogo numérico,
    # independientemente de lo que diga el config (puede aparecer como 'fecha').
    if var_id == "129":
        valores_validos_129 = {"1", "3", "8", "9", "10", "11", "12"}
        if valor not in valores_validos_129:
            errores.append(
                f"VAR{var_id}: valor '{valor}' no permitido. "
                f"Válidos: {', '.join(sorted(valores_validos_129))}"
            )
        return errores

    # VAR57 y VAR70 (¿Recibió quimioterapia intratecal?): '97' es válido (No Aplica)
    if var_id in ("57", "70") and valor == "97":
        return errores

    # Caracteres especiales en texto libre
    if tipo in ("texto_libre", "texto"):
        if CHARS_PROHIBIDOS.search(valor):
            errores.append(f"VAR{var_id}: contiene caracteres especiales prohibidos")

    # Validación por tipo
    if tipo == "fecha":
        comodines = {c for c in [comodin_desc, comodin_na, comodin_otro] if c}
        if valor not in comodines:
            if not _es_fecha_valida(valor):
                errores.append(f"VAR{var_id}: fecha inválida '{valor}' (esperado AAAA-MM-DD)")
            else:
                # Fecha posterior a la fecha de corte
                try:
                    d = datetime.strptime(valor, "%Y-%m-%d").date()
                    if d > FECHA_CORTE and var_id not in ("131", "130"):
                        pass  # No aplicamos restricción genérica aquí
                except ValueError:
                    pass

    elif tipo == "numerico":
        # VAR9 (Ocupación CIUO-08): cualquier código numérico de hasta 4 dígitos es válido
        if var_id == "9":
            if not re.match(r"^\d{1,4}$", valor):
                errores.append(f"VAR{var_id}: código de ocupación inválido '{valor}' (esperado código CIUO-08 numérico)")
        # Acepta 98/99 como No Aplica/Desconocido en varios numéricos
        elif valor not in ("98", "99"):
            try:
                float(valor)
            except ValueError:
                errores.append(f"VAR{var_id}: se esperaba valor numérico, encontrado '{valor}'")

    elif tipo in ("catalogo", "texto"):
        # VAR129 (Novedad clínica): catálogo numérico, no fecha
        if var_id == "129":
            valores_validos_129 = {"1", "3", "8", "9", "10", "11", "12"}
            if valor not in valores_validos_129:
                errores.append(
                    f"VAR{var_id}: valor '{valor}' no permitido. "
                    f"Válidos: {', '.join(sorted(valores_validos_129))}"
                )
            return errores
        if not valores_perm:
            return errores  # Sin catálogo definido, no validamos
        comodines = {c for c in [comodin_desc, comodin_na, comodin_otro] if c}
        if valor not in comodines and valor not in valores_perm:
            errores.append(
                f"VAR{var_id}: valor '{valor}' no permitido. "
                f"Válidos: {', '.join(valores_perm[:10])}{'...' if len(valores_perm)>10 else ''}"
            )

    return errores
