# SO-Sim — aplicación de escritorio

## Instalación y ejecución

Requiere Python 3.10 o superior con Tkinter y la dependencia cryptography. En Windows, descomprime la carpeta y ejecuta `INICIAR_WINDOWS.bat`, o abre una terminal en ella:

```powershell
py -m pip install -r requirements.txt
py main.py
```

En Linux/macOS usa `python3` en lugar de `py`. En Debian/Ubuntu puede ser necesario instalar `python3-tk`. No necesita navegador, HTML ni servidor web. La ventana se abre directamente con Tkinter. Para iniciar tras instalar dependencias basta ejecutar `main.py`.

## Módulos

1. Procesos: FCFS, SJF no expropiativo, Round Robin y prioridad no expropiativa (menor número = mayor prioridad). Espera = retorno − ráfaga, respuesta = primer inicio − llegada; Gantt y comparaciones. Demostración real de subprocesos e hilos. `python fork_exec.py` demuestra fork/exec en POSIX.
2. Sincronización: productores y consumidores reales, semáforos de vacíos y llenos y mutex. El total se reparte entre consumidores; se verifica que no haya duplicados ni pérdidas y que el búfer termine vacío.
3. Memoria: FIFO, LRU y Óptimo, tablas paso a paso, first-fit, fragmentación, paginación y traducción de direcciones. La asignación contigua y paginada se simulan de manera independiente.
4. E/S: sondeo, interrupciones y DMA; modelo de tiempos didáctico. Búfer discreto. Disco virtual en memoria con 32 bloques, asignación contigua, enlazada e indexada; crear, leer, escribir, cambiar permisos y eliminar. Se requiere sesión para operar el disco.
5. Seguridad: roles y permisos DAC, PBKDF2 con sal, cifrado y descifrado real AES-256-GCM con archivos seleccionados por el usuario, comparación conceptual de virtualización.
6. Distribuidos: dos pestañas, RPC (XML-RPC) y paso explícito de mensajes (JSON por TCP con delimitador de línea y respuesta ACK/ERROR). Ambos ejecutan un nodo receptor independiente, enlazado a 127.0.0.1 con puerto dinámico; se muestran PID, eventos y tiempo medido. Escenarios normal, error y nodo caído. El nodo termina al concluir cada demostración.

## Cuentas de demostración

| Usuario | Contraseña | Rol |
|---|---|---|
| chef | Chef123! | Administrador |
| ayudante | Ayuda123! | Editor |
| visitante | Visita123! | Lector |

## Pruebas

`py -m unittest discover -s tests -v` (en Linux/macOS, `python3`).

## Arquitectura

`main.py` contiene la interfaz de escritorio; `modulos/` contiene los algoritmos y mecanismos. `modulos/nodo.py` es el receptor de las dos modalidades de comunicación. Los procesos, hilos, cifrado y sockets son reales; memoria, E/S, permisos y disco son modelos didácticos. El disco y las sesiones se reinician al cerrar el programa. La virtualización es conceptual. Las credenciales son únicamente de demostración. No es un sistema operativo real.
