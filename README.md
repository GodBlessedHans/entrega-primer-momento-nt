# Registro de biblioteca

Aplicación de consola en Python para registrar la llegada de ejemplares, prestar libros y consultar el stock disponible. El inventario es un diccionario indexado por título y los préstamos se guardan en una lista.

## Estructura del proyecto

| Ruta | Contenido |
| --- | --- |
| `data/raw/biblioteca.json` | Estado inicial con inventario y préstamos vacíos. Se lee al arrancar si falta el archivo procesado. |
| `data/raw/capturas.jsonl` | Historial creado con la primera captura. Cada línea contiene un ingreso o intento de préstamo con los campos tal como se escribieron, incluso cuando falla la validación. |
| `data/processed/biblioteca.json` | Inventario y préstamos guardados. Cada operación válida actualiza esta copia de trabajo. |
| `main.py` | Funciones de captura, carga y guardado. |
| `requirements.txt` | Versión de Colorama usada para mostrar los mensajes de consola en color. |

## Cómo ejecutar el proyecto

Necesitas Python 3.8 o posterior. En PowerShell, desde la raíz del proyecto, crea el entorno virtual la primera vez.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Para iniciar la biblioteca en esa sesión o en sesiones posteriores, ejecuta el menú con el Python del entorno.

```powershell
.\.venv\Scripts\python.exe main.py
```

| Opción | Qué hace |
| --- | --- |
| 1. Registrar libro | Crea un título con su género o suma ejemplares al stock de un título existente. |
| 2. Registrar préstamo | Comprueba que haya un ejemplar disponible, pide el nombre de quien lo recibe y el plazo en días, y descuenta una unidad. |
| 3. Salir | Cierra el menú. Cada operación válida ya se ha guardado en el archivo procesado. |
| 4. Mostrar inventario | Muestra el título, el género y el stock disponible de cada libro. |
| 5. Mostrar préstamos | Muestra el libro, la persona y el plazo de cada préstamo. |

## Cómo se normalizan las capturas

Si ingresas `"  El   principito "` como título y `"003"` como cantidad, el historial conserva esos textos. El inventario guarda `"El principito"` con un stock numérico de `3`. También se eliminan los espacios sobrantes del género y del nombre de quien recibe el préstamo. Los campos de texto obligatorios deben contener al menos un carácter distinto de un espacio.

La búsqueda admite diferencias de mayúsculas y espacios. Cada préstamo usa el título registrado en el inventario. La cantidad recibida y el plazo deben ser enteros positivos. Si un intento falla la validación, el historial conserva los campos ingresados hasta ese momento y el inventario conserva su stock anterior.

## Sesiones y recuperación de datos

Usa una sola instancia del menú a la vez. Cada sesión carga el inventario al abrirse y guarda una copia completa después de cada registro válido. Si hay dos sesiones abiertas, una puede sobrescribir los cambios de la otra.

Para recuperar el inventario y los préstamos, cierra el menú y restaura una copia válida de `data/processed/biblioteca.json`. Si falta ese archivo, la aplicación carga el estado inicial de `data/raw/biblioteca.json`. Si ambos faltan, arranca vacía. El historial `capturas.jsonl` incluye intentos rechazados y la aplicación no lo reproduce al iniciar. Un JSON de biblioteca dañado o sin las claves `libros` y `prestamos` impide abrir el menú.
