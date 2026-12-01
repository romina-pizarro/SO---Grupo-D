"""Módulo 5 - Autenticación, gestión de sesiones y almacenamiento seguro de contraseñas."""

import hashlib
import hmac
import json
import os
import secrets
from pathlib import Path

# Compatible con ejecución directa desde Modulo5 e importación desde Main.py.
if __package__:
    from .control_acceso import PERMISOS, verificar_permiso
else:
    from control_acceso import PERMISOS, verificar_permiso

RUTA_USUARIOS = Path(__file__).resolve().parent / "usuarios.json"
ALGORITMO_HASH = "sha256"
ITERACIONES_HASH = 200_000
LONGITUD_SALT = 16
LONGITUD_MIN_CONTRASENA = 4
ROLES_VALIDOS = tuple(PERMISOS.keys())
ROL_POR_DEFECTO = "usuario"


def _normalizar_usuario(usuario):
    """Valida y normaliza el nombre de usuario."""
    if not isinstance(usuario, str):
        raise ValueError("El nombre de usuario debe ser una cadena de texto.")
    limpio = usuario.strip()
    if not limpio:
        raise ValueError("El nombre de usuario no puede estar vacío.")
    if any(caracter.isspace() for caracter in limpio):
        raise ValueError("El nombre de usuario no debe contener espacios.")
    return limpio


def _validar_contrasena(contrasena):
    """Comprueba que la contraseña cumpla los requisitos mínimos."""
    if not isinstance(contrasena, str) or not contrasena.strip():
        raise ValueError("La contraseña no puede estar vacía.")
    if len(contrasena) < LONGITUD_MIN_CONTRASENA:
        raise ValueError(
            f"La contraseña debe tener al menos {LONGITUD_MIN_CONTRASENA} caracteres."
        )


def _generar_hash_contrasena(contrasena, salt=None, iteraciones=ITERACIONES_HASH):
    """Deriva un hash PBKDF2-HMAC-SHA256 con salt aleatorio."""
    salt_bytes = salt if salt is not None else secrets.token_bytes(LONGITUD_SALT)
    derivado = hashlib.pbkdf2_hmac(
        ALGORITMO_HASH,
        contrasena.encode("utf-8"),
        salt_bytes,
        iteraciones,
    )
    return salt_bytes.hex(), derivado.hex()


def _verificar_hash_contrasena(contrasena, salt_hex, hash_hex, iteraciones=ITERACIONES_HASH):
    """Verifica la contraseña usando comparación en tiempo constante."""
    try:
        salt_bytes = bytes.fromhex(salt_hex)
    except ValueError:
        return False
    _, hash_calculado = _generar_hash_contrasena(
        contrasena,
        salt=salt_bytes,
        iteraciones=iteraciones,
    )
    return hmac.compare_digest(hash_calculado, hash_hex)


def _cargar_usuarios(ruta_archivo=RUTA_USUARIOS):
    """Carga el diccionario de usuarios desde el archivo JSON."""
    ruta = Path(ruta_archivo)
    if not ruta.exists():
        return {}
    try:
        contenido = ruta.read_text(encoding="utf-8")
    except OSError as error:
        raise ValueError(f"No se pudo leer el archivo de usuarios: {error}") from error

    if not contenido.strip():
        return {}

    try:
        datos = json.loads(contenido)
    except json.JSONDecodeError as error:
        raise ValueError("El archivo de usuarios tiene un formato JSON inválido.") from error

    if not isinstance(datos, dict):
        raise ValueError("El archivo de usuarios debe contener un objeto JSON.")
    return datos


def _guardar_usuarios(usuarios, ruta_archivo=RUTA_USUARIOS):
    """Guarda los usuarios en JSON de forma segura sin exponer contraseñas planas."""
    ruta = Path(ruta_archivo)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta_temporal = ruta.with_suffix(ruta.suffix + ".tmp")
    contenido = json.dumps(usuarios, indent=2, ensure_ascii=False) + "\n"
    ruta_temporal.write_text(contenido, encoding="utf-8")
    os.replace(ruta_temporal, ruta)


class GestorAutenticacion:
    """Administra registro, validación de credenciales y sesión activa."""

    def __init__(self, ruta_archivo=RUTA_USUARIOS):
        self.ruta_archivo = Path(ruta_archivo)
        self._sesion_actual = None

    def existe_administrador(self):
        """Indica si ya existe al menos un usuario con rol de administrador."""
        usuarios = _cargar_usuarios(self.ruta_archivo)
        return any(
            isinstance(datos, dict) and datos.get("rol") == "administrador"
            for datos in usuarios.values()
        )

    def _guardar_nuevo_usuario(self, usuario, contrasena, rol):
        """Valida y persiste un nuevo usuario con el rol indicado."""
        usuario_limpio = _normalizar_usuario(usuario)
        _validar_contrasena(contrasena)

        if rol not in PERMISOS:
            roles = ", ".join(ROLES_VALIDOS)
            raise ValueError(f"Rol inválido '{rol}'. Roles permitidos: {roles}.")

        usuarios = _cargar_usuarios(self.ruta_archivo)
        if usuario_limpio in usuarios:
            raise ValueError(f"El usuario '{usuario_limpio}' ya está registrado.")

        salt_hex, hash_hex = _generar_hash_contrasena(contrasena)
        usuarios[usuario_limpio] = {
            "rol": rol,
            "algoritmo": f"pbkdf2_hmac_{ALGORITMO_HASH}",
            "iteraciones": ITERACIONES_HASH,
            "salt": salt_hex,
            "hash": hash_hex,
        }
        _guardar_usuarios(usuarios, self.ruta_archivo)
        return {"usuario": usuario_limpio, "rol": rol}

    def registrar_usuario(
        self, usuario, contrasena, rol=ROL_POR_DEFECTO, *, rol_autorizador=None
    ):
        """Registra un usuario; roles con privilegios exigen autorización de administrador."""
        if rol != ROL_POR_DEFECTO and not verificar_permiso(
            rol_autorizador, "gestionar_usuarios"
        ):
            raise PermissionError(
                "Solo un administrador autenticado puede asignar privilegios de administrador."
            )
        return self._guardar_nuevo_usuario(usuario, contrasena, rol)

    def registrar_administrador_inicial(self, usuario, contrasena):
        """Crea el primer administrador solo si aún no existe ninguno en el sistema."""
        if self.existe_administrador():
            raise PermissionError(
                "Ya existe un administrador registrado. Inicie sesión como administrador."
            )
        return self._guardar_nuevo_usuario(usuario, contrasena, "administrador")

    def validar_credenciales(self, usuario, contrasena):
        """Valida usuario y contraseña; devuelve datos de sesión o None si falla."""
        if not isinstance(usuario, str) or not isinstance(contrasena, str):
            return None
        usuario_limpio = usuario.strip()
        if not usuario_limpio or not contrasena:
            return None

        usuarios = _cargar_usuarios(self.ruta_archivo)
        registro = usuarios.get(usuario_limpio)
        if not isinstance(registro, dict):
            return None

        salt_hex = registro.get("salt")
        hash_hex = registro.get("hash")
        rol = registro.get("rol")
        iteraciones = registro.get("iteraciones", ITERACIONES_HASH)

        if (
            not isinstance(salt_hex, str)
            or not isinstance(hash_hex, str)
            or rol not in PERMISOS
            or isinstance(iteraciones, bool)
            or not isinstance(iteraciones, int)
            or iteraciones <= 0
        ):
            return None

        if not _verificar_hash_contrasena(contrasena, salt_hex, hash_hex, iteraciones):
            return None

        return {"usuario": usuario_limpio, "rol": rol}

    def iniciar_sesion(self, usuario, contrasena):
        """Valida credenciales y abre una sesión si no hay otra activa."""
        if self._sesion_actual is not None:
            activo = self._sesion_actual["usuario"]
            raise RuntimeError(
                f"Ya existe una sesión activa ({activo}). Cierre la sesión actual primero."
            )

        resultado = self.validar_credenciales(usuario, contrasena)
        if resultado is None:
            return None

        self._sesion_actual = resultado.copy()
        return self.obtener_sesion_actual()

    def cerrar_sesion(self):
        """Cierra la sesión activa; devuelve True si había una sesión abierta."""
        if self._sesion_actual is None:
            return False
        self._sesion_actual = None
        return True

    def hay_sesion_activa(self):
        """Indica si existe una sesión autenticada actualmente."""
        return self._sesion_actual is not None

    def obtener_sesion_actual(self):
        """Devuelve una copia del usuario y rol autenticados, o None."""
        if self._sesion_actual is None:
            return None
        return self._sesion_actual.copy()

    def obtener_rol_actual(self):
        """Devuelve el rol de la sesión activa para integrarse con control_acceso.py."""
        if self._sesion_actual is None:
            return None
        return self._sesion_actual["rol"]

    def listar_usuarios(self):
        """Lista los usuarios registrados y su rol sin exponer credenciales."""
        usuarios = _cargar_usuarios(self.ruta_archivo)
        return [
            {"usuario": nombre, "rol": datos.get("rol", ROL_POR_DEFECTO)}
            for nombre, datos in usuarios.items()
        ]


_gestor_predeterminado = GestorAutenticacion()


def registrar_usuario(
    usuario, contrasena, rol=ROL_POR_DEFECTO, ruta_archivo=None, *, rol_autorizador=None
):
    """Registra un usuario en el gestor predeterminado o en la ruta indicada."""
    gestor = _gestor_predeterminado if ruta_archivo is None else GestorAutenticacion(ruta_archivo)
    return gestor.registrar_usuario(
        usuario, contrasena, rol=rol, rol_autorizador=rol_autorizador
    )


def registrar_administrador_inicial(usuario, contrasena, ruta_archivo=None):
    """Registra el administrador inicial si aún no existe ninguno."""
    gestor = _gestor_predeterminado if ruta_archivo is None else GestorAutenticacion(ruta_archivo)
    return gestor.registrar_administrador_inicial(usuario, contrasena)


def existe_administrador(ruta_archivo=None):
    """Indica si ya existe al menos un administrador registrado."""
    gestor = _gestor_predeterminado if ruta_archivo is None else GestorAutenticacion(ruta_archivo)
    return gestor.existe_administrador()


def validar_credenciales(usuario, contrasena, ruta_archivo=None):
    """Valida credenciales contra el almacén predeterminado o el indicado."""
    gestor = _gestor_predeterminado if ruta_archivo is None else GestorAutenticacion(ruta_archivo)
    return gestor.validar_credenciales(usuario, contrasena)


def iniciar_sesion(usuario, contrasena):
    """Inicia sesión en el gestor predeterminado de la aplicación."""
    return _gestor_predeterminado.iniciar_sesion(usuario, contrasena)


def cerrar_sesion():
    """Cierra la sesión activa en el gestor predeterminado."""
    return _gestor_predeterminado.cerrar_sesion()


def hay_sesion_activa():
    """Indica si existe una sesión activa en el gestor predeterminado."""
    return _gestor_predeterminado.hay_sesion_activa()


def obtener_sesion_actual():
    """Obtiene la sesión activa actual o None."""
    return _gestor_predeterminado.obtener_sesion_actual()


def obtener_rol_actual():
    """Obtiene el rol de la sesión activa actual o None."""
    return _gestor_predeterminado.obtener_rol_actual()


def seleccionar_rol():
    """Permite elegir un rol válido definido en control_acceso.py (uso restringido a admin)."""
    print("\nRoles disponibles:")
    for indice, rol in enumerate(ROLES_VALIDOS, start=1):
        etiqueta = " (por defecto)" if rol == ROL_POR_DEFECTO else ""
        print(f"{indice}. {rol}{etiqueta}")

    opcion = input("Seleccione un rol (Enter para usuario): ").strip()
    if not opcion:
        return ROL_POR_DEFECTO
    if opcion.isdigit():
        indice = int(opcion) - 1
        if 0 <= indice < len(ROLES_VALIDOS):
            return ROLES_VALIDOS[indice]
    raise ValueError("Opción de rol inválida.")


def menu_autenticacion(gestor=None):
    """Interfaz de consola para el módulo de autenticación."""
    gestor_activo = _gestor_predeterminado if gestor is None else gestor

    while True:
        sesion = gestor_activo.obtener_sesion_actual()
        estado = (
            f"{sesion['usuario']} (rol: {sesion['rol']})"
            if sesion is not None
            else "Ninguna"
        )

        print("\n" + "=" * 55)
        print("MÓDULO 5 - SEGURIDAD Y AUTENTICACIÓN")
        print("=" * 55)
        print(f"Sesión activa: {estado}")
        print("-" * 55)
        print("1. Registrar usuario (rol: usuario)")
        print("2. Iniciar sesión")
        print("3. Ver sesión actual")
        print("4. Cerrar sesión")
        print("5. Gestionar usuario con rol (solo administrador)")
        print("0. Volver")

        try:
            opcion = input("\nSeleccione una opción: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nSaliendo del módulo de autenticación.")
            break

        if opcion == "1":
            print("\n" + "-" * 55)
            print("REGISTRO DE USUARIO")
            print("-" * 55)
            try:
                usuario = input("Ingrese nombre de usuario: ")
                contrasena = input(
                    f"Ingrese contraseña (mínimo {LONGITUD_MIN_CONTRASENA} caracteres): "
                )
                creado = gestor_activo.registrar_usuario(usuario, contrasena)
                print(
                    f"Usuario '{creado['usuario']}' registrado con rol '{creado['rol']}'."
                )
            except (ValueError, PermissionError, OSError) as error:
                print(f"Error al registrar: {error}")
            except (KeyboardInterrupt, EOFError):
                print("\nRegistro cancelado.")

        elif opcion == "2":
            print("\n" + "-" * 55)
            print("INICIO DE SESIÓN")
            print("-" * 55)
            if gestor_activo.hay_sesion_activa():
                actual = gestor_activo.obtener_sesion_actual()
                print(
                    f"Ya hay una sesión activa ({actual['usuario']}). Cierre sesión primero."
                )
                continue
            try:
                usuario = input("Usuario: ")
                contrasena = input("Contraseña: ")
                nueva_sesion = gestor_activo.iniciar_sesion(usuario, contrasena)
                if nueva_sesion is None:
                    print("Credenciales inválidas.")
                else:
                    print(
                        f"Sesión iniciada correctamente. Bienvenido, {nueva_sesion['usuario']} "
                        f"(rol: {nueva_sesion['rol']})."
                    )
            except (ValueError, RuntimeError, OSError) as error:
                print(f"No se pudo iniciar sesión: {error}")
            except (KeyboardInterrupt, EOFError):
                print("\nInicio de sesión cancelado.")

        elif opcion == "3":
            sesion = gestor_activo.obtener_sesion_actual()
            if sesion is None:
                print("\nNo hay ninguna sesión activa.")
            else:
                print(
                    f"\nSesión activa -> Usuario: {sesion['usuario']} | Rol: {sesion['rol']}"
                )

        elif opcion == "4":
            sesion = gestor_activo.obtener_sesion_actual()
            if gestor_activo.cerrar_sesion():
                print(f"\nSesión de '{sesion['usuario']}' cerrada correctamente.")
            else:
                print("\nNo hay ninguna sesión activa para cerrar.")

        elif opcion == "5":
            print("\n" + "-" * 55)
            print("GESTIÓN DE USUARIOS CON ROL")
            print("-" * 55)
            try:
                if not gestor_activo.existe_administrador():
                    print("No existe ningún administrador. Configurando administrador inicial.")
                    usuario = input("Nombre del administrador inicial: ")
                    contrasena = input(
                        f"Contraseña (mínimo {LONGITUD_MIN_CONTRASENA} caracteres): "
                    )
                    creado = gestor_activo.registrar_administrador_inicial(usuario, contrasena)
                    print(
                        f"Administrador inicial '{creado['usuario']}' creado correctamente."
                    )
                else:
                    rol_actual = gestor_activo.obtener_rol_actual()
                    if not verificar_permiso(rol_actual, "gestionar_usuarios"):
                        print("Acceso denegado. Solo un administrador autenticado puede asignar roles.")
                        continue
                    usuario = input("Ingrese nombre de usuario: ")
                    contrasena = input(
                        f"Ingrese contraseña (mínimo {LONGITUD_MIN_CONTRASENA} caracteres): "
                    )
                    rol = seleccionar_rol()
                    creado = gestor_activo.registrar_usuario(
                        usuario, contrasena, rol=rol, rol_autorizador=rol_actual
                    )
                    print(
                        f"Usuario '{creado['usuario']}' registrado con rol '{creado['rol']}'."
                    )
            except (ValueError, PermissionError, OSError) as error:
                print(f"Error al registrar: {error}")
            except (KeyboardInterrupt, EOFError):
                print("\nOperación cancelada.")

        elif opcion == "0":
            break

        else:
            print("Opción inválida.")


if __name__ == "__main__":
    menu_autenticacion()
