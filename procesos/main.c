#include "procesos.h"

int main() {
    
    char *lista_comandos[] = {
        "date",  
        "pwd",
        "ls"
    };
    
    int cantidad_procesos = 3;

    
    ejecutar_lista_procesos(lista_comandos, cantidad_procesos);

    return 0;
}