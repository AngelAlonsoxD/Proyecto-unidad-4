"""
Actividad: Mi Colección Digital 2.0
Temática: Minipokedex (Colección de Pokémon)

Programa en Python que administra una colección digital combinando:
1. Archivo de texto (.txt) para información descriptiva.
2. Archivo binario (.bin) para estadísticas numéricas asociadas por ID y nombre.
3. Manejo de excepciones reales con try, except, finally y raise.
"""

from __future__ import annotations

import os
import struct
from typing import Any

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ARCHIVO_TEXTO = os.path.join(BASE_DIR, "coleccion.txt")
ARCHIVO_BINARIO = os.path.join(BASE_DIR, "estadisticas.bin")

# Estructura binaria de tamaño fijo (52 bytes por registro):
#   i   -> id_elemento (int, 4 bytes)
#   32s -> nombre (bytes UTF-8 de longitud fija 32)
#   i   -> nivel_poder (int, 4 bytes)
#   i   -> rareza (int 1-100, 4 bytes)
#   i   -> popularidad (int 1-100, 4 bytes)
#   i   -> vistas (int, 4 bytes)
FORMATO_BINARIO = "<i32siiii"
TAMANO_REGISTRO_BIN = struct.calcsize(FORMATO_BINARIO)
SEPARADOR_TEXTO = "|"


class EntradaVaciaError(ValueError):
    """Excepción lanzada cuando el usuario ingresa una cadena vacía."""


class DatoInvalidoError(ValueError):
    """Excepción lanzada cuando un dato está fuera del rango o formato válido."""


# ---------------------------------------------------------------------------
# Validaciones con raise
# ---------------------------------------------------------------------------

def validar_texto_no_vacio(valor: str, nombre_campo: str) -> str:
    """Valida que una cadena no esté vacía ni contenga el separador '|'."""
    limpio = valor.strip()
    if not limpio:
        raise EntradaVaciaError(f"El campo '{nombre_campo}' no puede estar vacío.")
    if SEPARADOR_TEXTO in limpio:
        raise DatoInvalidoError(
            f"El campo '{nombre_campo}' no puede contener el carácter '{SEPARADOR_TEXTO}'."
        )
    return limpio


def convertir_entero_rango(
    valor: str, nombre_campo: str, minimo: int, maximo: int
) -> int:
    """Convierte texto a entero y valida que se encuentre en [minimo, maximo]."""
    limpio = validar_texto_no_vacio(valor, nombre_campo)
    try:
        numero = int(limpio)
    except ValueError as exc:
        raise ValueError(
            f"Error al convertir '{nombre_campo}': '{limpio}' no es un número entero válido."
        ) from exc

    if numero < minimo or numero > maximo:
        raise DatoInvalidoError(
            f"El campo '{nombre_campo}' debe estar entre {minimo} y {maximo}."
        )
    return numero


def convertir_flotante_rango(
    valor: str, nombre_campo: str, minimo: float, maximo: float
) -> float:
    """Convierte texto a flotante y valida que se encuentre en [minimo, maximo]."""
    limpio = validar_texto_no_vacio(valor, nombre_campo)
    try:
        numero = float(limpio)
    except ValueError as exc:
        raise ValueError(
            f"Error al convertir '{nombre_campo}': '{limpio}' no es un número decimal válido."
        ) from exc

    if numero < minimo or numero > maximo:
        raise DatoInvalidoError(
            f"El campo '{nombre_campo}' debe estar entre {minimo} y {maximo}."
        )
    return round(numero, 2)


# ---------------------------------------------------------------------------
# Manejo de Archivo de Texto (.txt)
# ---------------------------------------------------------------------------

def crear_archivo_texto(ruta_txt: str = ARCHIVO_TEXTO) -> None:
    """Crea el archivo de texto si no existe."""
    archivo = None
    try:
        if not os.path.exists(ruta_txt):
            archivo = open(ruta_txt, "w", encoding="utf-8")
    except OSError as exc:
        print(f"[Error] No se pudo crear el archivo de texto '{ruta_txt}': {exc}")
        raise
    finally:
        if archivo is not None:
            archivo.close()


def guardar_elemento_texto(
    elemento: dict[str, Any], ruta_txt: str = ARCHIVO_TEXTO
) -> None:
    """Guarda un nuevo elemento al final del archivo de texto (modo append)."""
    crear_archivo_texto(ruta_txt)
    archivo = None
    try:
        linea = (
            f"{elemento['id']}{SEPARADOR_TEXTO}"
            f"{elemento['nombre']}{SEPARADOR_TEXTO}"
            f"{elemento['categoria']}{SEPARADOR_TEXTO}"
            f"{elemento['anio']}{SEPARADOR_TEXTO}"
            f"{elemento['creador']}{SEPARADOR_TEXTO}"
            f"{elemento['calificacion']}\n"
        )
        archivo = open(ruta_txt, "a", encoding="utf-8")
        archivo.write(linea)
    except OSError as exc:
        print(f"[Error] No se pudo escribir en el archivo de texto: {exc}")
        raise
    finally:
        if archivo is not None:
            archivo.close()


def leer_coleccion_texto(ruta_txt: str = ARCHIVO_TEXTO) -> list[dict[str, Any]]:
    """Lee todos los registros del archivo de texto. Lanza FileNotFoundError si no existe."""
    archivo = None
    registros: list[dict[str, Any]] = []
    try:
        archivo = open(ruta_txt, "r", encoding="utf-8")
        for num_linea, linea in enumerate(archivo, start=1):
            linea_limpia = linea.strip()
            if not linea_limpia:
                continue
            partes = linea_limpia.split(SEPARADOR_TEXTO)
            if len(partes) != 6:
                raise DatoInvalidoError(
                    f"Línea {num_linea} con formato inválido en '{ruta_txt}'."
                )
            registros.append(
                {
                    "id": int(partes[0]),
                    "nombre": partes[1],
                    "categoria": partes[2],
                    "anio": int(partes[3]),
                    "creador": partes[4],
                    "calificacion": float(partes[5]),
                }
            )
    except FileNotFoundError:
        print(f"[Aviso] El archivo de texto '{ruta_txt}' no existe todavía.")
        raise
    except (ValueError, OSError) as exc:
        print(f"[Error] Fallo al leer el archivo de texto: {exc}")
        raise
    finally:
        if archivo is not None:
            archivo.close()
    return registros


def mostrar_coleccion_completa(ruta_txt: str = ARCHIVO_TEXTO) -> None:
    """Lee y muestra en pantalla la colección almacenada en el archivo de texto."""
    print("\n--- COLECCIÓN DIGITAL (ARCHIVO DE TEXTO) ---")
    try:
        registros = leer_coleccion_texto(ruta_txt)
    except FileNotFoundError:
        print("No hay archivo de colección aún. Agrega elementos primero (opción 1).")
        return
    except (ValueError, OSError) as exc:
        print(f"No se pudo mostrar la colección: {exc}")
        return

    if not registros:
        print("La colección está vacía. Captura al menos 5 Pokémon para comenzar.")
        return

    print(
        f"{'ID':<4} {'Nombre':<18} {'Tipo/Cat.':<15} "
        f"{'Año':<6} {'Creador':<18} {'Calif.':<6}"
    )
    print("-" * 73)
    for reg in registros:
        print(
            f"{reg['id']:<4} {reg['nombre']:<18} {reg['categoria']:<15} "
            f"{reg['anio']:<6} {reg['creador']:<18} {reg['calificacion']:<6.2f}"
        )
    print(f"\nTotal de registros: {len(registros)}")


def buscar_elemento_por_nombre(
    nombre_buscado: str,
    ruta_txt: str = ARCHIVO_TEXTO,
    ruta_bin: str = ARCHIVO_BINARIO,
) -> list[dict[str, Any]]:
    """Busca elementos por nombre en el .txt y asocia sus estadísticas del .bin."""
    termino = validar_texto_no_vacio(nombre_buscado, "nombre a buscar").lower()
    registros_txt = leer_coleccion_texto(ruta_txt)

    # Intentamos leer estadísticas binarias para mostrar la ficha combinada
    mapa_bin_por_id: dict[int, dict[str, Any]] = {}
    try:
        registros_bin = leer_datos_binarios(ruta_bin)
        mapa_bin_por_id = {item["id"]: item for item in registros_bin}
    except (FileNotFoundError, OSError, struct.error):
        mapa_bin_por_id = {}

    coincidencias: list[dict[str, Any]] = []
    for reg in registros_txt:
        if termino in reg["nombre"].lower():
            combinado = dict(reg)
            stats = mapa_bin_por_id.get(reg["id"])
            if stats is not None:
                combinado["estadisticas"] = stats
            coincidencias.append(combinado)

    return coincidencias


# ---------------------------------------------------------------------------
# Manejo de Archivo Binario (.bin)
# ---------------------------------------------------------------------------

def crear_archivo_binario(ruta_bin: str = ARCHIVO_BINARIO) -> None:
    """Crea el archivo binario si no existe."""
    archivo = None
    try:
        if not os.path.exists(ruta_bin):
            archivo = open(ruta_bin, "wb")
    except OSError as exc:
        print(f"[Error] No se pudo crear el archivo binario '{ruta_bin}': {exc}")
        raise
    finally:
        if archivo is not None:
            archivo.close()


def escribir_datos_binarios(
    id_elemento: int,
    nombre: str,
    nivel_poder: int,
    rareza: int,
    popularidad: int,
    vistas: int,
    ruta_bin: str = ARCHIVO_BINARIO,
) -> None:
    """Empaqueta y guarda estadísticas numéricas en el archivo binario."""
    crear_archivo_binario(ruta_bin)
    archivo = None
    try:
        nombre_bytes = nombre.encode("utf-8")[:32].ljust(32, b"\x00")
        registro_empaquetado = struct.pack(
            FORMATO_BINARIO,
            id_elemento,
            nombre_bytes,
            nivel_poder,
            rareza,
            popularidad,
            vistas,
        )
        archivo = open(ruta_bin, "ab")
        archivo.write(registro_empaquetado)
    except (OSError, struct.error, UnicodeEncodeError) as exc:
        print(f"[Error] No se pudieron escribir los datos binarios: {exc}")
        raise
    finally:
        if archivo is not None:
            archivo.close()


def leer_datos_binarios(ruta_bin: str = ARCHIVO_BINARIO) -> list[dict[str, Any]]:
    """Lee y desempaqueta todos los registros del archivo binario."""
    archivo = None
    registros: list[dict[str, Any]] = []
    try:
        archivo = open(ruta_bin, "rb")
        while True:
            bloque = archivo.read(TAMANO_REGISTRO_BIN)
            if not bloque:
                break
            if len(bloque) < TAMANO_REGISTRO_BIN:
                raise struct.error(
                    f"Registro binario incompleto: se esperaban {TAMANO_REGISTRO_BIN} bytes "
                    f"y se leyeron {len(bloque)}."
                )
            id_elem, nombre_bytes, poder, rareza, popularidad, vistas = struct.unpack(
                FORMATO_BINARIO, bloque
            )
            nombre = nombre_bytes.rstrip(b"\x00").decode("utf-8", errors="replace")
            registros.append(
                {
                    "id": id_elem,
                    "nombre": nombre,
                    "nivel_poder": poder,
                    "rareza": rareza,
                    "popularidad": popularidad,
                    "vistas": vistas,
                }
            )
    except FileNotFoundError:
        print(f"[Aviso] El archivo binario '{ruta_bin}' no existe todavía.")
        raise
    except (OSError, struct.error) as exc:
        print(f"[Error] Fallo al abrir o leer el archivo binario: {exc}")
        raise
    finally:
        if archivo is not None:
            archivo.close()
    return registros


def mostrar_datos_binarios(
    ruta_txt: str = ARCHIVO_TEXTO, ruta_bin: str = ARCHIVO_BINARIO
) -> None:
    """Muestra los datos binarios asociados con la información del archivo de texto."""
    print("\n--- ESTADÍSTICAS NUMÉRICAS (ARCHIVO BINARIO) ---")
    try:
        registros_bin = leer_datos_binarios(ruta_bin)
    except FileNotFoundError:
        print("No existe el archivo binario aún. Agrega elementos primero (opción 1).")
        return
    except (OSError, struct.error) as exc:
        print(f"No se pudieron leer los datos binarios: {exc}")
        return

    if not registros_bin:
        print("No hay estadísticas binarias registradas todavía.")
        return

    # Asociar por ID (y respaldo por nombre) con el archivo de texto
    mapa_txt_por_id: dict[int, dict[str, Any]] = {}
    mapa_txt_por_nombre: dict[str, dict[str, Any]] = {}
    try:
        registros_txt = leer_coleccion_texto(ruta_txt)
        mapa_txt_por_id = {item["id"]: item for item in registros_txt}
        mapa_txt_por_nombre = {item["nombre"].lower(): item for item in registros_txt}
    except (FileNotFoundError, ValueError, OSError):
        pass

    print(
        f"{'ID':<4} {'Nombre':<18} {'Tipo (.txt)':<14} "
        f"{'Poder':<7} {'Rareza':<8} {'Pop.':<7} {'Vistas':<8}"
    )
    print("-" * 72)
    for stat in registros_bin:
        info_txt = mapa_txt_por_id.get(stat["id"]) or mapa_txt_por_nombre.get(
            stat["nombre"].lower()
        )
        categoria = info_txt["categoria"] if info_txt else "Sin asociar"
        print(
            f"{stat['id']:<4} {stat['nombre']:<18} {categoria:<14} "
            f"{stat['nivel_poder']:<7} {stat['rareza']:<8} "
            f"{stat['popularidad']:<7} {stat['vistas']:<8}"
        )
    print(f"\nTotal de registros binarios: {len(registros_bin)}")


# ---------------------------------------------------------------------------
# Lógica de negocio e interacción con el usuario
# ---------------------------------------------------------------------------

def obtener_siguiente_id(ruta_txt: str = ARCHIVO_TEXTO) -> int:
    """Calcula el siguiente ID disponible leyendo el archivo de texto."""
    try:
        registros = leer_coleccion_texto(ruta_txt)
    except FileNotFoundError:
        return 1
    if not registros:
        return 1
    return max(reg["id"] for reg in registros) + 1


def agregar_elemento_datos(
    nombre: str,
    categoria: str,
    anio: int,
    creador: str,
    calificacion: float,
    nivel_poder: int,
    rareza: int,
    popularidad: int,
    vistas: int,
    ruta_txt: str = ARCHIVO_TEXTO,
    ruta_bin: str = ARCHIVO_BINARIO,
) -> dict[str, Any]:
    """Valida, asigna ID y guarda un elemento tanto en .txt como en .bin."""
    nombre_val = validar_texto_no_vacio(nombre, "Nombre")
    categoria_val = validar_texto_no_vacio(categoria, "Categoría/Tipo")
    creador_val = validar_texto_no_vacio(creador, "Creador")

    # Verificar que no exista duplicado por nombre
    if os.path.exists(ruta_txt):
        existentes = leer_coleccion_texto(ruta_txt)
    else:
        existentes = []

    for item in existentes:
        if item["nombre"].lower() == nombre_val.lower():
            raise DatoInvalidoError(
                f"Ya existe un elemento llamado '{nombre_val}' en la colección."
            )

    nuevo_id = max((item["id"] for item in existentes), default=0) + 1
    elemento = {
        "id": nuevo_id,
        "nombre": nombre_val,
        "categoria": categoria_val,
        "anio": anio,
        "creador": creador_val,
        "calificacion": calificacion,
    }
    guardar_elemento_texto(elemento, ruta_txt)
    escribir_datos_binarios(
        id_elemento=nuevo_id,
        nombre=nombre_val,
        nivel_poder=nivel_poder,
        rareza=rareza,
        popularidad=popularidad,
        vistas=vistas,
        ruta_bin=ruta_bin,
    )
    return elemento


def capturar_elemento_interactivo(
    ruta_txt: str = ARCHIVO_TEXTO, ruta_bin: str = ARCHIVO_BINARIO
) -> None:
    """Solicita los datos al usuario por consola y guarda el nuevo registro."""
    print("\n--- AGREGAR NUEVO ELEMENTO A LA COLECCIÓN ---")
    try:
        nombre = validar_texto_no_vacio(
            input("Nombre del Pokémon (ej. Pikachu): "), "Nombre"
        )
        categoria = validar_texto_no_vacio(
            input("Tipo / Categoría (ej. Eléctrico): "), "Categoría"
        )
        anio = convertir_entero_rango(
            input("Año de aparición (1996-2030): "), "Año", 1996, 2030
        )
        creador = validar_texto_no_vacio(
            input("Creador / Diseñador (ej. Atsuko Nishida): "), "Creador"
        )
        calificacion = convertir_flotante_rango(
            input("Calificación personal (0.0 - 10.0): "), "Calificación", 0.0, 10.0
        )

        print("-> Datos numéricos para archivo binario:")
        nivel_poder = convertir_entero_rango(
            input("Nivel de poder (1 - 9999): "), "Nivel de poder", 1, 9999
        )
        rareza = convertir_entero_rango(
            input("Rareza (1 - 100): "), "Rareza", 1, 100
        )
        popularidad = convertir_entero_rango(
            input("Popularidad (1 - 100): "), "Popularidad", 1, 100
        )
        vistas = convertir_entero_rango(
            input("Número de vistas/encuentros (0 - 1000000): "),
            "Número de vistas",
            0,
            1000000,
        )

        elemento = agregar_elemento_datos(
            nombre=nombre,
            categoria=categoria,
            anio=anio,
            creador=creador,
            calificacion=calificacion,
            nivel_poder=nivel_poder,
            rareza=rareza,
            popularidad=popularidad,
            vistas=vistas,
            ruta_txt=ruta_txt,
            ruta_bin=ruta_bin,
        )
        print(
            f"[OK] '{elemento['nombre']}' guardado con ID {elemento['id']} "
            "en colección (.txt) y estadísticas (.bin)."
        )
    except (EntradaVaciaError, DatoInvalidoError, ValueError) as exc:
        print(f"[Error de validación] {exc}")
    except (OSError, struct.error) as exc:
        print(f"[Error de archivo] No se pudo guardar el registro: {exc}")
    finally:
        print("Regresando al menú principal...")


def ejecutar_busqueda_interactiva(
    ruta_txt: str = ARCHIVO_TEXTO, ruta_bin: str = ARCHIVO_BINARIO
) -> None:
    """Solicita un nombre y muestra los elementos coincidentes."""
    print("\n--- BUSCAR ELEMENTO POR NOMBRE ---")
    try:
        nombre = input("Ingresa el nombre (o parte del nombre) a buscar: ")
        resultados = buscar_elemento_por_nombre(nombre, ruta_txt, ruta_bin)
        if not resultados:
            print(f"No se encontraron elementos que coincidan con '{nombre.strip()}'.")
            return

        print(f"\nSe encontraron {len(resultados)} coincidencia(s):")
        for item in resultados:
            print("=" * 45)
            print(f"ID:           {item['id']}")
            print(f"Nombre:       {item['nombre']}")
            print(f"Categoría:    {item['categoria']}")
            print(f"Año:          {item['anio']}")
            print(f"Creador:      {item['creador']}")
            print(f"Calificación: {item['calificacion']:.2f}")
            stats = item.get("estadisticas")
            if stats:
                print(
                    f"Estadísticas: Poder={stats['nivel_poder']} | "
                    f"Rareza={stats['rareza']}/100 | "
                    f"Popularidad={stats['popularidad']}/100 | "
                    f"Vistas={stats['vistas']}"
                )
            else:
                print("Estadísticas: No encontradas en el archivo binario.")
    except (EntradaVaciaError, ValueError) as exc:
        print(f"[Error de entrada] {exc}")
    except FileNotFoundError:
        print("Aún no existe el archivo de colección. Agrega al menos un elemento.")
    except OSError as exc:
        print(f"[Error de archivo] {exc}")
    finally:
        print("Búsqueda finalizada.")


def mostrar_menu() -> None:
    """Imprime el menú interactivo principal."""
    print("\n===== MI COLECCIÓN DIGITAL =====")
    print("Temática: Minipokedex (Pokémon)")
    print("1. Agregar elemento")
    print("2. Mostrar colección completa")
    print("3. Buscar elemento por nombre")
    print("4. Mostrar datos binarios")
    print("5. Salir")


def main() -> None:
    """Punto de entrada del programa interactivo."""
    crear_archivo_texto(ARCHIVO_TEXTO)
    crear_archivo_binario(ARCHIVO_BINARIO)

    while True:
        mostrar_menu()
        try:
            opcion = validar_texto_no_vacio(input("Elige una opción (1-5): "), "Opción")
        except EntradaVaciaError as exc:
            print(f"[Error] {exc}")
            continue
        except (EOFError, KeyboardInterrupt):
            print("\nSaliendo del programa...")
            break

        if opcion == "1":
            capturar_elemento_interactivo(ARCHIVO_TEXTO, ARCHIVO_BINARIO)
        elif opcion == "2":
            mostrar_coleccion_completa(ARCHIVO_TEXTO)
        elif opcion == "3":
            ejecutar_busqueda_interactiva(ARCHIVO_TEXTO, ARCHIVO_BINARIO)
        elif opcion == "4":
            mostrar_datos_binarios(ARCHIVO_TEXTO, ARCHIVO_BINARIO)
        elif opcion == "5":
            print("¡Hasta luego! Tu colección quedó guardada en .txt y .bin.")
            break
        else:
            print("[Error] Opción inválida. Por favor ingresa un número del 1 al 5.")


if __name__ == "__main__":
    main()
