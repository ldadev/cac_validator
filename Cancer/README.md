# Validador CAC 2026

Herramienta de validación previa para archivos `.txt` de la cohorte de Cáncer
según el instructivo CAC 2026 (Resolución 0247/2014).

## Estructura

```
cac_validator/
├── config/
│   └── variables_cac_2026.xlsx   ← definición de variables y reglas (editable por equipo asistencial)
├── src/
│   ├── config_loader.py          ← lectura del Excel
│   ├── validaciones.py           ← validación campo a campo
│   └── reglas_cruzadas.py        ← reglas entre variables
├── output/                       ← reportes generados
├── tests/
│   └── generar_prueba.py         ← genera TXT de ejemplo para pruebas
├── main.py                       ← punto de entrada
└── README.md
```

## Requisitos

```bash
pip install pandas openpyxl
```

## Uso

```bash
# Validar un archivo
python main.py ruta/al/archivo.txt

# Si el archivo no es ANSI/latin-1
python main.py archivo.txt --encoding utf-8

# Generar archivo de prueba
python tests/generar_prueba.py
python main.py tests/muestra_TEST001.txt
```

## Salida

El validador genera un Excel en `output/` con tres hojas:

| Hoja | Contenido |
|------|-----------|
| **Resumen** | Totales: registros, errores, tasa de calidad |
| **Detalle errores** | Una fila por registro con todos sus errores |
| **Errores por variable** | Ranking de variables con más errores |

## Qué valida

### Validaciones de campo
- Campos vacíos obligatorios
- Formato de fechas (`AAAA-MM-DD`)
- Valores fuera del catálogo permitido
- Caracteres especiales prohibidos (`&`, tildes, `ñ`, `#`, etc.)
- Tipo de dato (numérico vs texto)

### Reglas cruzadas (20 reglas)
- `CR01-CR03`: Si diagnóstico clínico (var21=7) → motivo y fechas de histopatología coherentes
- `CR04`: Si CIE-10 inicia en D (in situ) → estadio debe ser 0
- `CR05`: Si no recibió terapia sistémica (var45=98) → vars 46-73 deben ser 98
- `CR06`: Si no hubo cirugía (var74=2) → vars 75-85 deben ser 98 o 1845-01-01
- `CR07`: Si no hubo radioterapia (var86=98) → vars 87-105 deben ser 98 o 1845-01-01
- `CR08`: Si no hubo trasplante (var106=98) → vars 107-110 deben ser 98 o 1845-01-01
- `CR09`: HER2 realizado → fecha HER2 obligatoria
- `CR10`: No es cáncer de mama → vars HER2 en No Aplica
- `CR11`: Un solo esquema de QT → vars de último esquema en No Aplica
- `CR12`: Fallecido → fecha de muerte obligatoria
- `CR13`: Novedad fallecido → estado vital debe ser 2
- `CR14-15`: Esquema incompleto → motivo de finalización obligatorio
- `CR16`: Fechas no pueden ser posteriores a 2026-01-01
- `CR17`: Fecha de nacimiento anterior a fecha de afiliación
- `CR18`: Sin cirugía reconstructiva → vars 112/113 en No Aplica
- `CR19`: Var134 (fecha de corte) debe ser exactamente 2026-01-01
- `CR20`: Sin otro cáncer primario → var43 y var44 en No Aplica

## Formato del nombre de archivo esperado por CAC
```
20260505_CODEAPB_CANCER.txt
```

## Notas
- El archivo debe estar en formato **ANSI** (latin-1) con separador de **tabulación**
- Cada fila = un paciente (o una lesión primaria si tiene más de un cáncer)
- El archivo debe tener exactamente **168 campos** por fila
- Los catálogos de CIE-10, ATC y CUPS no se validan automáticamente (requieren archivos operativos de la plataforma SISCAC)
