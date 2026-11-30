"""Control de acceso por roles (RBAC) del simulador."""

# Cada rol tiene un conjunto de operaciones autorizadas.
PERMISOS = {
    "administrador": {"consultar", "cifrar", "descifrar", "eliminar", "gestionar_usuarios"},
    "usuario": {"consultar", "cifrar"},
}


def verificar_permiso(rol, operacion):
    """Devuelve True si el rol tiene permiso; deniega roles desconocidos."""
    return operacion in PERMISOS.get(rol, set())


def solicitar_acceso(rol, operacion):
    """Muestra el resultado de la autorización y devuelve un booleano."""
    permitido = verificar_permiso(rol, operacion)
    print("Acceso permitido." if permitido else "Acceso denegado.")
    return permitido


if __name__ == "__main__":
    # Demostración aislada; en la integración el rol viene de autenticacion.py.
    for rol in ("administrador", "usuario", "desconocido"):
        print(f"{rol} solicita descifrar:")
        solicitar_acceso(rol, "descifrar")
