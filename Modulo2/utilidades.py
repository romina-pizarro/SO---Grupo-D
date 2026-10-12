from datetime import datetime

def hora_actual():
    return datetime.now().strftime("%H:%M:%S.%f")[:-3]

def pedir_entero(mensaje):
    while True:
        try:
            valor = int(input(mensaje))
            if valor > 0:
                return valor
            print("Ingresa un numero mayor que cero.")
        except ValueError:
            print("Entrada no valida. Ingresa un numero entero.")