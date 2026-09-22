#include "procesos.h"

void ejecutar_lista_procesos(char *comandos[], int cantidad) {
    pid_t pids[cantidad]; 

    printf("--- INICIANDO CREACIÓN DE %d PROCESOS ---\n", cantidad);

    for (int i = 0; i < cantidad; i++) {
        pids[i] = fork(); 

        if (pids[i] < 0) {
            perror("Error en fork");
            exit(EXIT_FAILURE);
        } 
        else if (pids[i] == 0) {
            
            printf("[Hijo PID: %d] Ejecutando comando: %s\n", getpid(), comandos[i]);
            
            if (execlp(comandos[i], comandos[i], NULL) == -1) {
                perror("Error en exec");
                exit(EXIT_FAILURE);
            }
        }
    } 

    
    for (int i = 0; i < cantidad; i++) {
        int status;
        pid_t pid_terminado = wait(&status); 

        if (WIFEXITED(status)) {
            printf("[Padre] El hijo PID %d terminó con éxito.\n", pid_terminado);
        } else {
            printf("[Padre] El hijo PID %d terminó con error.\n", pid_terminado);
        }
    } 
    
    
    printf("--- TODOS LOS PROCESOS HAN TERMINADO ---\n");
} 