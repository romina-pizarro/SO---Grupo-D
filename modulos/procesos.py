"""Planificación de una CPU, sin coste de cambio de contexto."""
from collections import deque
import os, sys, subprocess, threading

ALGORITMOS = ['FCFS','SJF','Round Robin','Prioridad']

def planificar(procesos, algoritmo, quantum=4):
    if algoritmo not in ALGORITMOS or not 1 <= quantum <= 1000:
        raise ValueError('Algoritmo o quantum inválido.')
    if not 1 <= len(procesos) <= 50: raise ValueError('Ingrese entre 1 y 50 procesos.')
    datos = []
    for i,p in enumerate(procesos):
        pid = str(p['id']).strip(); a=int(p['llegada']); b=int(p['rafaga']); pr=int(p['prioridad'])
        if not pid or len(pid)>20 or not 0<=a<=10000 or not 1<=b<=1000 or not 1<=pr<=1000:
            raise ValueError('PID, llegada, ráfaga o prioridad fuera de rango.')
        datos.append(dict(id=pid,llegada=a,rafaga=b,prioridad=pr,orden=i))
    if len({p['id'] for p in datos})!=len(datos) or any(p['id']=='OCIOSO' for p in datos): raise ValueError('PID repetido o reservado.')
    pendientes=deque(sorted(datos,key=lambda p:(p['llegada'],p['orden'])))
    listos=deque(); restante={p['id']:p['rafaga'] for p in datos}; inicio={}; fin={}; gantt=[]; t=0
    def admitir():
        while pendientes and pendientes[0]['llegada']<=t: listos.append(pendientes.popleft())
    while pendientes or listos:
        admitir()
        if not listos:
            siguiente=pendientes[0]['llegada']; gantt.append(dict(id='OCIOSO',inicio=t,fin=siguiente)); t=siguiente; admitir()
        if algoritmo in ('SJF','Prioridad'):
            campo='rafaga' if algoritmo=='SJF' else 'prioridad'
            p=min(listos,key=lambda p:(p[campo],p['llegada'],p['orden'])); listos.remove(p)
        else: p=listos.popleft()
        pid=p['id']; inicio.setdefault(pid,t)
        lapso=min(quantum,restante[pid]) if algoritmo=='Round Robin' else restante[pid]
        gantt.append(dict(id=pid,inicio=t,fin=t+lapso)); t+=lapso; restante[pid]-=lapso
        admitir() # Las nuevas llegadas preceden al proceso que agota su quantum.
        if restante[pid]: listos.append(p)
        else: fin[pid]=t
    filas=[]
    for p in datos:
        pid=p['id']; retorno=fin[pid]-p['llegada']
        filas.append(dict(id=pid,llegada=p['llegada'],rafaga=p['rafaga'],prioridad=p['prioridad'],inicio=inicio[pid],fin=fin[pid],espera=retorno-p['rafaga'],respuesta=inicio[pid]-p['llegada'],retorno=retorno))
    promedio={k:round(sum(p[k] for p in filas)/len(filas),3) for k in ('espera','respuesta','retorno')}
    promedio.update(utilizacion=round(100*sum(p['rafaga'] for p in datos)/t,2),rendimiento=round(len(datos)/t,4),total=t)
    return dict(algoritmo=algoritmo,gantt=gantt,procesos=filas,promedio=promedio)

def comparar(procesos,quantum): return [planificar(procesos,a,quantum) for a in ALGORITMOS]

def demo_procesos():
    # Popen crea un proceso real y ejecuta un programa Python independiente.
    hijo=subprocess.run([sys.executable,'-c','import os; print(f"Hijo PID={os.getpid()} PPID={os.getppid()}")'],capture_output=True,text=True,timeout=5,check=True)
    log=[f'Padre PID={os.getpid()}',hijo.stdout.strip(),'Hijo terminado (exit=0)']; lock=threading.Lock(); barrera=threading.Barrier(3)
    def tarea(i):
        barrera.wait()
        with lock: log.append(f'Hilo {i}: TID={threading.get_ident()} PID={os.getpid()}')
    hilos=[threading.Thread(target=tarea,args=(i,)) for i in range(1,4)]
    for h in hilos: h.start()
    for h in hilos: h.join()
    return dict(log=log,nota='Popen es portable; fork/exec explícitos se demuestran con fork_exec.py en Linux/macOS.')
