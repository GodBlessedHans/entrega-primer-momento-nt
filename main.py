# Tener una aplicación que permita evidenciar la implementación de:
# Requerimientos Funcionales:
# 1. Un menú interactivo (ciclo while), por ejemplo: "Registrar Ingreso", "Registrar Nota", "Ver Promedio", "Salir".
# 2. Uso de Diccionarios o uso de Listas.
# 3. Uso de Funciones para separar la lógica (ej: def registrar_nota(...)).
# 4. Repositorio Git inicializado con ramas main, develop y convención de feature branches.
# 5. Entorno virtual Python configurado con las dependencias (pandas, matplotlib, requests).
import json
import sys
from contextlib import contextmanager
from pathlib import Path
from tempfile import NamedTemporaryFile

from colorama import Fore, Style, just_fix_windows_console

DATA_DIR = Path(__file__).resolve().parent / "data"
RAW_DATA_FILE = DATA_DIR / "raw" / "biblioteca.json"
PROCESSED_DATA_FILE = DATA_DIR / "processed" / "biblioteca.json"

libros = {}      
prestamos = []   

def color(texto, estilo):
    if sys.stdout.isatty():
        return f"{estilo}{texto}{Style.RESET_ALL}"
    return texto


def preguntar(texto):
    return input(color(texto, Fore.CYAN))


def normalizar_texto(texto):
    return " ".join(texto.split())


@contextmanager
def captura_original(tipo):
    captura = {"tipo": tipo}
    try:
        yield captura
    finally:
        if len(captura) > 1:
            ruta = RAW_DATA_FILE.with_name("capturas.jsonl")
            ruta.parent.mkdir(parents=True, exist_ok=True)
            with ruta.open("a", encoding="utf-8") as archivo:
                archivo.write(json.dumps(captura, ensure_ascii=False) + "\n")


def buscar_titulo(nombre):
    if not nombre.strip():
        raise ValueError("Ingresa un título.")
    if nombre in libros:
        return nombre
    clave = normalizar_texto(nombre).casefold()
    coincidencias = [titulo for titulo in libros if normalizar_texto(titulo).casefold() == clave]
    if len(coincidencias) > 1:
        raise ValueError("Hay varios títulos similares. Escribe el título tal como aparece en el inventario.")
    return coincidencias[0] if coincidencias else None


def entero_positivo(texto):
    try:
        valor = int(texto)
    except ValueError:
        raise ValueError("Ingresa un número entero mayor que cero.") from None
    if valor <= 0:
        raise ValueError("Ingresa un número entero mayor que cero.")
    return valor


def RegistrarLibro():
    with captura_original("ingreso") as original:
        original["nombre"] = preguntar("Ingresa el nombre del libro: ")
        titulo = buscar_titulo(original["nombre"])
        if titulo is None:
            original["genero"] = preguntar("Ingresa el género del libro: ")
        original["stock"] = preguntar("¿Cuántos ejemplares llegaron? ")

    cantidad = entero_positivo(original["stock"])
    if titulo is None:
        titulo = normalizar_texto(original["nombre"])
        genero = normalizar_texto(original["genero"])
        if not genero:
            raise ValueError("Ingresa un género.")
        libros[titulo] = {"genero": genero, "stock": cantidad}
    else:
        genero = libros[titulo]["genero"]
        libros[titulo]["stock"] += cantidad
    return titulo, genero, cantidad

def RegistrarPrestamo():
    with captura_original("prestamo") as original:
        original["libro"] = preguntar("¿Qué libro se va a prestar? ")
        libro = buscar_titulo(original["libro"])
        if libro is None:
            raise ValueError("El libro no está registrado.")
        if libros[libro]["stock"] <= 0:
            raise ValueError("No hay ejemplares disponibles de ese libro.")
        original["prestamista"] = preguntar("¿Quién recibe el libro? ")
        original["plazo"] = preguntar("¿Por cuántos días se va a prestar? ")

    prestamista = normalizar_texto(original["prestamista"])
    if not prestamista:
        raise ValueError("Ingresa el nombre de quien recibe el libro.")
    plazo = entero_positivo(original["plazo"])
    prestamos.append({"prestamista": prestamista, "plazo": plazo, "libro": libro})
    libros[libro]["stock"] -= 1
    return prestamista, plazo, libro

def guardar():
    PROCESSED_DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=PROCESSED_DATA_FILE.parent, delete=False) as temporal:
        ruta = Path(temporal.name)
    try:
        with ruta.open("w", encoding="utf-8") as archivo:
            json.dump({"libros": libros, "prestamos": prestamos}, archivo,
                      ensure_ascii=False, indent=4)
        ruta.replace(PROCESSED_DATA_FILE)
    finally:
        ruta.unlink(missing_ok=True)

def cargar():
    try:
        archivo = PROCESSED_DATA_FILE.open("r", encoding="utf-8")
    except FileNotFoundError:
        try:
            archivo = RAW_DATA_FILE.open("r", encoding="utf-8")
        except FileNotFoundError:
            return

    with archivo:
        datos = json.load(archivo)
    libros.clear()
    libros.update(datos["libros"])
    prestamos[:] = datos["prestamos"]


def mostrar_inventario():
    if not libros:
        print(color("No hay libros registrados.", Fore.YELLOW))
    for titulo, datos in libros.items():
        print(f"{color(titulo, Fore.CYAN)} | Género: {datos['genero']} | Stock: {datos['stock']}")


def mostrar_prestamos():
    if not prestamos:
        print(color("No hay préstamos registrados.", Fore.YELLOW))
    for prestamo in prestamos:
        titulo = color(prestamo['libro'], Fore.CYAN)
        print(f"{titulo} | Persona: {prestamo['prestamista']} | Plazo (días): {prestamo['plazo']}")


def menu():
    just_fix_windows_console()
    cargar()
    while True:
        print(color("\nBiblioteca", Style.BRIGHT + Fore.CYAN))
        print("1. Registrar libro\n2. Registrar préstamo\n3. Salir"
              "\n4. Mostrar inventario\n5. Mostrar préstamos")
        opcion = preguntar("Elige una opción: ").strip()
        if opcion == "3":
            return
        if opcion == "4":
            mostrar_inventario()
            continue
        if opcion == "5":
            mostrar_prestamos()
            continue
        try:
            if opcion == "1":
                RegistrarLibro()
            elif opcion == "2":
                RegistrarPrestamo()
            else:
                print(color("Elige una opción del 1 al 5.", Fore.YELLOW))
                continue
        except ValueError as error:
            print(color(f"Registro cancelado. {error}", Fore.RED))
            continue
        guardar()
        print(color("Registro guardado.", Fore.GREEN))


if __name__ == "__main__":
    menu()

