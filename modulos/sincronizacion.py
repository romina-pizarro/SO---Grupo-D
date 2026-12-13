"""Productor-consumidor con tres semáforos y FIFO compartido."""
import threading, time
from collections import deque
from datetime import datetime

def productor_consumidor(productores=2, consumidores=2, cantidad=5, capacidad=5):
    if not (1<=productores<=8 and 1<=consumidores<=8 and 1<=cantidad<=40 and 1<=capacidad<=30): raise ValueError('Parámetros fuera de rango.')
    buffer=deque(); vacios=threading.Semaphore(capacidad); llenos=threading.Semaphore(0); mutex=threading.Semaphore(1)
    producidos=[]; consumidos=[]; eventos=[]; total=productores*cantidad
    def evento(actor,accion,item):
        eventos.append(dict(paso=len(eventos)+1,hora=datetime.now().strftime('%H:%M:%S.%f')[:-3],hilo=threading.get_ident(),actor=actor,accion=accion,item=item,buffer=list(buffer),ocupacion=len(buffer)))
    def producir(i):
        for j in range(1,cantidad+1):
            item=f'P{i}-{j}'; vacios.acquire()
            with mutex:
                buffer.append(item); producidos.append(item); evento(f'P{i}','Produce',item)
            llenos.release(); time.sleep(.002)
    def consumir(i,n):
        for _ in range(n):
            llenos.acquire()
            with mutex:
                item=buffer.popleft(); consumidos.append(item); evento(f'C{i}','Consume',item)
            vacios.release(); time.sleep(.003)
    # Repartir exactamente el total evita que un consumidor espere un elemento inexistente.
    hs=[threading.Thread(target=consumir,args=(i+1,total//consumidores+(i<total%consumidores))) for i in range(consumidores)]
    hs += [threading.Thread(target=producir,args=(i+1,)) for i in range(productores)]
    for h in hs: h.start()
    for h in hs: h.join()
    correcto=(producidos==consumidos and len(set(consumidos))==total and not buffer and all(0<=e['ocupacion']<=capacidad for e in eventos))
    return dict(producidos=len(producidos),consumidos=len(consumidos),capacidad=capacidad,maximo=max(e['ocupacion'] for e in eventos),correcto=correcto,eventos=eventos)
