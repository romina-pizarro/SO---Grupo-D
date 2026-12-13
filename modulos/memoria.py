"""Asignación contigua first-fit, paginación y reemplazo de páginas."""
import math

def reemplazo(referencias, marcos, algoritmo):
    if not 1<=marcos<=20 or not 1<=len(referencias)<=300 or any(p<0 for p in referencias): raise ValueError('Ingrese 1–300 referencias no negativas y 1–20 marcos.')
    if algoritmo not in ('FIFO','LRU','Óptimo'): raise ValueError('Algoritmo inválido.')
    slots=[None]*marcos; orden=[]; pasos=[]; fallos=0
    for i,p in enumerate(referencias):
        hit=p in slots; victima=None
        if not hit:
            fallos+=1
            if None in slots: idx=slots.index(None)
            else:
                if algoritmo=='Óptimo':
                    futuro=referencias[i+1:]; victima=max(slots,key=lambda x:futuro.index(x) if x in futuro else float('inf'))
                else: victima=orden[0]
                idx=slots.index(victima); orden.remove(victima)
            slots[idx]=p; orden.append(p)
        elif algoritmo=='LRU': orden.remove(p); orden.append(p)
        pasos.append(dict(paso=i+1,pagina=p,marcos=slots.copy(),fallo=not hit,victima=victima))
    return dict(algoritmo=algoritmo,fallos=fallos,aciertos=len(referencias)-fallos,tasa=round(100*(len(referencias)-fallos)/len(referencias),2),pasos=pasos)

def comparar(refs,marcos): return [reemplazo(refs,marcos,a) for a in ('FIFO','LRU','Óptimo')]

def asignar(total,pagina,operaciones):
    if not 1<=total<=4096 or not 1<=pagina<=total or len(operaciones)>100: raise ValueError('Tamaño de memoria o página inválido.')
    cont=[None]*total; pag=[None]*(total//pagina); tamaños={}; tabla={}; historia=[]
    for op in operaciones:
        pid=str(op['id']).strip(); accion=op['accion']; msg=[]
        if not pid or len(pid)>20: raise ValueError('PID inválido.')
        if accion=='liberar':
            cont=[None if x==pid else x for x in cont]; pag=[None if x==pid else x for x in pag]; tamaños.pop(pid,None); tabla.pop(pid,None); msg=['Liberación en ambos modelos']
        elif accion=='asignar':
            n=int(op['tamano'])
            if not 1<=n<=4096 or pid in cont or pid in pag: raise ValueError('Tamaño inválido o PID ya asignado.')
            inicio=next((i for i in range(total-n+1) if all(x is None for x in cont[i:i+n])),None)
            if inicio is not None: cont[inicio:inicio+n]=[pid]*n; msg.append(f'Contigua: base {inicio}')
            else: msg.append('Contigua: no hay hueco suficiente')
            requeridos=math.ceil(n/pagina); libres=[i for i,x in enumerate(pag) if x is None]
            if len(libres)>=requeridos:
                tabla[pid]=libres[:requeridos]; tamaños[pid]=n
                for f in tabla[pid]: pag[f]=pid
                msg.append('Paginación: marcos '+str(tabla[pid]))
            else: msg.append('Paginación: marcos insuficientes')
        else: raise ValueError('Operación inválida.')
        huecos=[]; i=0
        while i<total:
            if cont[i] is not None: i+=1; continue
            j=i
            while j<total and cont[j] is None: j+=1
            huecos.append(j-i); i=j
        historia.append(dict(operacion=f'{accion} {pid}',mensaje=' | '.join(msg),libre=cont.count(None),mayor=max(huecos,default=0),externa=sum(huecos)-max(huecos,default=0),interna=sum(len(tabla[p])*pagina-tamaños[p] for p in tabla),contigua=cont.copy(),marcos=pag.copy()))
    return dict(historia=historia,tabla=tabla,tamanos=tamaños,pagina=pagina,contigua=cont,marcos=pag,residuo=total%pagina)

def traducir(tabla,tamanos,pagina,pid,direccion):
    if pid not in tabla or not 0<=direccion<tamanos[pid]: raise ValueError('Dirección fuera del espacio virtual del proceso.')
    p,offset=divmod(direccion,pagina); marco=tabla[pid][p]
    return dict(pid=pid,virtual=direccion,pagina=p,desplazamiento=offset,marco=marco,fisica=marco*pagina+offset)
