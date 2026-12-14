# Cómo explicar el proyecto de biblioteca

## Una explicación de 30 segundos

> Mi programa responde dos preguntas de una biblioteca: ¿cuántos ejemplares quedan de cada título y qué libros se han prestado? Al recibir un libro, suma ejemplares al inventario. Al prestarlo, comprueba que quede al menos uno, registra quién lo recibe y descuenta una unidad. Cada operación válida se guarda en el equipo, así que puedo cerrar el menú y continuar después.

## Sigue un libro desde el teclado hasta el archivo

Imagina que la biblioteca empieza vacía. Puedes repetir este recorrido con el menú de [main.py](main.py). Para preparar el entorno y ejecutarlo, sigue el [README](README.md).

| Paso | Qué haces | Qué ocurre y por qué |
| --- | --- | --- |
| 1 | Elige **1**. Ingresa `"  El   principito "`, género `"Novela"` y cantidad `"002"`. | `input()` entrega texto. El historial conserva los espacios y los ceros originales. Para el inventario, el título queda como `El principito` y la cantidad se convierte en el entero `2`. |
| 2 | Elige **2**. Escribe `EL PRINCIPITO`, persona `Ana` y plazo `7`. | La búsqueda reconoce el título aunque cambien las mayúsculas. Como quedan dos ejemplares, se agrega un préstamo y el stock baja a uno. |
| 3 | Elige **3** y después **4**. | El inventario muestra un ejemplar disponible. La lista de préstamos muestra a Ana, el título registrado y siete días de plazo. Consultar solo lee las colecciones en memoria. |
| 4 | Intenta prestar el mismo título a otra persona por `0` días. | La validación exige un entero positivo. El menú explica el error. El intento queda en el historial y el stock sigue en uno. |
| 5 | Elige **5**, vuelve a abrir el programa y consulta el inventario. | Sigue quedando un ejemplar porque el préstamo válido se guardó antes de volver al menú. |

Las comillas de los ejemplos delimitan el texto. En la consola escribe solo lo que contienen.

## Por qué se usan un diccionario y una lista

Después del préstamo válido del ejemplo, el estado en Python equivale a esto:

```python
libros = {"El principito": {"genero": "Novela", "stock": 1}}
prestamos = [{"prestamista": "Ana", "plazo": 7, "libro": "El principito"}]
```

**El diccionario responde «¿cuántos quedan de este título?».** Con el título registrado como clave, `libros["El principito"]["stock"]` da acceso a la cantidad disponible. Si llegan tres ejemplares más, el programa suma tres a esa misma entrada.

**La lista responde «¿qué préstamos se registraron?».** Cada préstamo es un diccionario con tres campos. `prestamos.append(...)` agrega un registro al final, así dos personas pueden llevarse el mismo título en momentos distintos. En este código, la clave `prestamista` contiene el nombre de **quien recibe** el libro.

## Cómo leer el código en orden de ejecución

1. **Empieza al final de [main.py](main.py).** Cuando ejecutas `python main.py`, Python asigna `"__main__"` a `__name__` y la condición final llama a `menu()`. Si importas el módulo, sus funciones quedan disponibles para llamarlas por separado.
2. **Sigue a `menu()`.** Llama a `cargar()` una vez y después entra en `while True`. Cada vuelta presenta las cinco opciones. Si hay un error de validación, `continue` vuelve al menú antes de guardar. La opción 5 usa `break` para terminar el ciclo.
3. **Entra en `RegistrarLibro()` o `RegistrarPrestamo()`.** Ambas recogen la entrada original y buscan el título. La primera crea un libro o suma ejemplares. La segunda comprueba las existencias antes de pedir los datos de la persona.
4. **Distingue normalizar de validar.** `normalizar_texto()` convierte varios espacios en uno. `buscar_titulo()` también usa `casefold()` para comparar mayúsculas y minúsculas conservando la escritura del título registrado. `entero_positivo()` convierte texto a entero y exige un valor mayor que cero. Ante un valor inválido lanza `ValueError`, que el menú captura para explicar el problema y permitir otro intento.
5. **Vuelve a `menu()` después de un registro válido.** Las funciones de registro ya modificaron las colecciones en memoria. Ahora `guardar()` escribe ambas en un archivo temporal y reemplaza el JSON procesado. Solo después aparece la confirmación verde. Colorama da color a los mensajes de la terminal.

## Por qué se guarda una captura aunque falle el registro

Cada registro empieza con un diccionario llamado `original`. Dentro de `try`, el programa busca el título y recoge las demás respuestas. Al salir de ese bloque, `finally` ejecuta `guardar_captura(original)` incluso si hubo un error. Esa función agrega una línea al historial. El menú llama a `guardar()` solo cuando el registro termina correctamente.

Por ejemplo, si alguien intenta prestar un título inexistente, el programa ya conoce el título escrito y lo conserva en el historial. Como detecta el problema antes de preguntar quién recibe el libro, esa captura contiene solo el tipo de operación y el título.

## Qué hay en disco al clonar, guardar y volver a abrir

| Archivo local | Cuándo interviene |
| --- | --- |
| `data/raw/capturas.jsonl` | La primera captura crea el archivo. Cada línea es un objeto JSON independiente con los valores originales, incluidos los de intentos rechazados. |
| `data/processed/biblioteca.json` | Cada registro válido guarda el estado completo del inventario y los préstamos. Al abrir el menú, `cargar()` busca este archivo primero. |
| `data/raw/biblioteca.json` | Archivo inicial opcional. Si falta el procesado y este archivo existe, se usa su contenido. |

Git ignora `data/`. En un clon limpio, al faltar los dos archivos de biblioteca, el programa arranca con `{}` y `[]`. Las carpetas se crean al escribir. En las siguientes sesiones el inventario se carga del archivo procesado. El historial crudo sirve para consultar qué se escribió, incluidos los intentos que nunca llegaron al inventario.

## Preguntas para ensayar la exposición

- **Si hay un ejemplar y dos personas intentan llevárselo desde el mismo menú, ¿qué pasa?** El primer préstamo deja el stock en cero. El segundo se rechaza al comprobar las existencias.
- **¿Por qué puede haber más líneas en el historial que préstamos?** También se registran ingresos de ejemplares e intentos rechazados. Una línea solo demuestra que hubo una captura.
- **¿Por qué importa usar una sola sesión?** Cada sesión carga su propia copia del inventario. Si dos sesiones guardan, la última puede sobrescribir cambios de la primera.
- **¿Qué pasa al cumplirse los siete días?** El plazo queda registrado como número de días. La devolución y el cálculo de vencimientos quedan fuera de las funciones actuales.
