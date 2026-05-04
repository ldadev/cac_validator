"""Genera un TXT de prueba con 3 registros: 1 OK, 1 con errores de campos, 1 con error de regla cruzada."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from main import VAR_ORDER

CAMPOS = 168

def _fila_base():
    """Fila con valores mínimos válidos."""
    f = {}
    # Identificación
    f["1"] = "MARIA"
    f["2"] = "ELENA"
    f["3"] = "GARCIA"
    f["4"] = "LOPEZ"
    f["5"] = "CC"
    f["6"] = "12345678"
    f["7"] = "1975-06-15"
    f["8"] = "F"
    f["9"] = "9999"
    f["10"] = "C"
    f["11"] = "EPS001"
    f["12"] = "6"
    f["13"] = "5"
    f["14"] = "76001"
    f["15"] = "3157654321"
    f["16"] = "2018-03-01"
    # Diagnóstico
    f["17"] = "C509"
    f["18"] = "2023-08-20"
    f["19"] = "2023-07-10"
    f["20"] = "2023-08-01"
    f["21"] = "10"
    f["22"] = "98"
    f["23"] = "2023-08-15"
    f["24"] = "2023-08-20"
    f["25"] = "080010000001"
    f["26"] = "2023-09-05"
    f["27"] = "1"
    f["28"] = "2"
    f["29"] = "11"
    f["30"] = "2023-09-05"
    f["31"] = "1"
    f["32"] = "2023-09-01"
    f["33"] = "1"
    f["34"] = "98"
    f["35"] = "1845-01-01"
    f["36"] = "98"
    f["37"] = "98"
    f["38"] = "98"
    f["39"] = "1845-01-01"
    f["40"] = "1"
    f["41"] = "2"
    f["42"] = "2"
    f["43"] = "1845-01-01"
    f["44"] = "99"
    # Terapia sistémica
    f["45"] = "1"
    f["46"] = "98"
    for sub in ["46.1","46.2","46.3","46.4","46.5","46.6","46.7","46.8"]:
        f[sub] = "97"
    f["47"] = "6"
    f["48"] = "3"
    f["49"] = "2024-01-15"
    f["50"] = "1"
    f["51"] = "080010000002"
    f["52"] = "98"
    f["53"] = "2"
    for sub in ["53.1","53.2","53.3","53.4","53.5","53.6","53.7","53.8","53.9"]:
        f[sub] = "97"
    f["53.1"] = "L01XC03"
    f["53.2"] = "L02BG03"
    f["54"] = "97"
    f["55"] = "97"
    f["56"] = "97"
    f["57"] = "2"
    f["58"] = "1800-01-01"
    f["59"] = "3"
    f["60"] = "98"
    f["61"] = "97"
    f["62"] = "1845-01-01"
    f["63"] = "98"
    f["64"] = "98"
    f["65"] = "98"
    f["66"] = "98"
    for sub in ["66.1","66.2","66.3","66.4","66.5","66.6","66.7","66.8","66.9"]:
        f[sub] = "98"
    f["67"] = "98"
    f["68"] = "98"
    f["69"] = "98"
    f["70"] = "98"
    f["71"] = "1845-01-01"
    f["72"] = "98"
    f["73"] = "98"
    # Cirugía
    f["74"] = "2"
    f["75"] = "98"
    f["76"] = "1845-01-01"
    f["77"] = "98"
    f["78"] = "98"
    f["79"] = "98"
    f["80"] = "1845-01-01"
    f["81"] = "98"
    f["82"] = "98"
    f["83"] = "98"
    f["84"] = "98"
    f["85"] = "98"
    # Radioterapia
    f["86"] = "98"
    f["87"] = "98"
    f["88"] = "1845-01-01"
    f["89"] = "98"
    f["90"] = "98"
    f["91"] = "98"
    f["92"] = "98"
    f["93"] = "98"
    f["94"] = "1845-01-01"
    f["95"] = "98"
    f["96"] = "98"
    f["97"] = "1845-01-01"
    f["98"] = "98"
    f["99"] = "98"
    f["100"] = "98"
    f["101"] = "98"
    f["102"] = "98"
    f["103"] = "1845-01-01"
    f["104"] = "98"
    f["105"] = "98"
    # Trasplante
    f["106"] = "98"
    f["107"] = "98"
    f["108"] = "98"
    f["109"] = "1845-01-01"
    f["110"] = "98"
    # Complementario
    f["111"] = "98"
    f["112"] = "1845-01-01"
    f["113"] = "98"
    f["114"] = "2"
    for sub in ["114.1","114.2","114.3","114.4","114.5","114.6"]:
        f[sub] = "2"
    f["115"] = "1845-01-01"
    f["116"] = "98"
    f["117"] = "98"
    f["118"] = "1845-01-01"
    f["119"] = "98"
    f["120"] = "98"
    f["121"] = "1845-01-01"
    f["122"] = "98"
    f["123"] = "4"
    f["124"] = "98"
    # Situación actual
    f["125"] = "2"
    f["126"] = "97"
    f["127"] = "1"
    f["128"] = "0"
    f["129"] = "1"
    f["130"] = "1845-01-01"
    f["131"] = "1845-01-01"
    f["132"] = "98"
    f["133"] = "ABC123456"
    f["134"] = "2026-01-01"
    return f


def fila_a_campos(f: dict) -> list[str]:
    return [f.get(v, "") for v in VAR_ORDER]


def main():
    salida = Path(__file__).parent / "muestra_TEST001.txt"

    filas = []

    # Fila 1: válida
    f1 = _fila_base()
    filas.append(fila_a_campos(f1))

    # Fila 2: errores de campo — sexo inválido, fecha nacimiento mal formateada
    f2 = _fila_base()
    f2["1"] = "JUAN"
    f2["3"] = "PEREZ"
    f2["5"] = "CC"
    f2["6"] = "98765432"
    f2["8"] = "X"           # sexo inválido
    f2["7"] = "1980/05/20"  # formato incorrecto
    f2["17"] = "C349"       # cáncer de pulmón
    filas.append(fila_a_campos(f2))

    # Fila 3: error regla cruzada — fallecido (var127=2) pero sin fecha de muerte
    f3 = _fila_base()
    f3["1"] = "ANA"
    f3["3"] = "MARTINEZ"
    f3["6"] = "11223344"
    f3["127"] = "2"         # fallecido
    f3["128"] = "4"         # novedad fallecido
    f3["131"] = "1845-01-01"  # sin fecha de muerte → error CR12
    filas.append(fila_a_campos(f3))

    with open(salida, "w", encoding="latin-1") as fp:
        for fila in filas:
            fp.write("\t".join(fila) + "\n")

    print(f"Archivo de prueba generado: {salida}")
    print(f"Campos por fila: {len(filas[0])}")


if __name__ == "__main__":
    main()
