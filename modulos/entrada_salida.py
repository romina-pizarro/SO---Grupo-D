"""Modelo de tiempos de E/S (microsegundos)."""
def comparar(n):
    if not 1<=n<=10_000_000: raise ValueError('Cantidad de bytes fuera de rango.')
    total=n*10
    return [dict(metodo=m,cpu=c,transferencia=total,porcentaje=round(100*c/total,4),libre=round(max(0,total-c),2),nota=nota) for m,c,nota in [('Sondeo',total,'CPU consulta al dispositivo'),('Interrupciones',n*5.5,'Una interrupción por byte'),('DMA',25,'20 µs de preparación + 5 µs de interrupción final')]]

def buffering(n,capacidad):
    if not 1<=n<=1000 or not 1<=capacidad<=100: raise ValueError('Use 1–1000 unidades y capacidad 1–100.')
    # Reloj discreto: dispositivo produce cada tick, CPU consume cada tercer tick.
    cola=0; recibidos=0; procesados=0; t=0; eventos=[]
    while procesados<n:
        t+=1; accion=[]
        if t%3==0 and cola: cola-=1; procesados+=1; accion.append('CPU retira')
        if recibidos<n:
            if cola<capacidad: cola+=1; recibidos+=1; accion.append('Dispositivo deposita')
            else: accion.append('Búfer lleno: dispositivo espera')
        eventos.append(dict(tick=t,ocupacion=cola,recibidos=recibidos,procesados=procesados,evento=' / '.join(accion) or 'Espera'))
    return dict(eventos=eventos,ticks=t,procesados=procesados,capacidad=capacidad)
