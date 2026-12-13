"""RPC y paso explícito de mensajes entre procesos independientes."""
import subprocess, sys, os, xmlrpc.client, queue, threading, time, socket
from pathlib import Path

def rpc(mensaje,modo='normal'):
    if not isinstance(mensaje,str) or len(mensaje)>1000 or modo not in ('normal','error','caido'): raise ValueError('Parámetros RPC inválidos.')
    raiz=Path(__file__).resolve().parent
    p=subprocess.Popen([sys.executable,str(raiz/'nodo.py')],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True)
    q=queue.Queue(); threading.Thread(target=lambda:q.put(p.stdout.readline()),daemon=True).start(); eventos=[]
    try:
        puerto=int(q.get(timeout=5).strip()); eventos.append(f'Nodo Miraflores: PID {p.pid}, puerto {puerto}'); eventos.append(f'Nodo Callao (cliente): PID {os.getpid()}')
        if modo=='caido': p.terminate(); p.wait(timeout=3); eventos.append('Servidor detenido antes de enviar la solicitud.')
        class Transporte(xmlrpc.client.Transport):
            def make_connection(self,host):
                conn=super().make_connection(host); conn.timeout=2; return conn
        inicio=time.perf_counter()
        try:
            with xmlrpc.client.ServerProxy(f'http://127.0.0.1:{puerto}',transport=Transporte()) as proxy:
                eventos.append('Callao → Miraflores: registrar()'); respuesta=proxy.registrar('Callao','' if modo=='error' else mensaje)
            eventos.append('Miraflores → Callao: confirmación'); estado='Recibido'
        except (OSError,xmlrpc.client.Error) as e:
            respuesta=None; estado='Error RPC' if isinstance(e,xmlrpc.client.Fault) else 'Nodo no disponible'; eventos.append(f'{estado}: {e}')
        return dict(estado=estado,eventos=eventos,respuesta=respuesta,ms=round((time.perf_counter()-inicio)*1000,2))
    finally:
        if p.poll() is None: p.terminate()
        try: p.wait(timeout=3)
        except subprocess.TimeoutExpired: p.kill(); p.wait()
        p.stdout.close()

def mensajes(mensaje, modo='normal'):
    """Envía JSON por TCP con delimitación por salto de línea y recibe un ACK explícito."""
    import json
    if not isinstance(mensaje,str) or len(mensaje)>1000 or modo not in ('normal','error','caido'):
        raise ValueError('Parámetros de mensajes inválidos.')
    raiz=Path(__file__).resolve().parent
    p=subprocess.Popen([sys.executable,str(raiz/'nodo.py'),'mensajes'],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True)
    q=queue.Queue(); threading.Thread(target=lambda:q.put(p.stdout.readline()),daemon=True).start()
    eventos=[]
    try:
        puerto=int(q.get(timeout=5).strip())
        eventos.extend([f'Nodo Miraflores: PID {p.pid}, puerto {puerto}',f'Nodo Callao: PID {os.getpid()}'])
        paquete={'tipo':'PEDIDO','origen':'Callao','contenido':mensaje if modo!='error' else ''}
        if modo=='caido': p.terminate(); p.wait(timeout=3); eventos.append('Nodo receptor detenido.')
        inicio=time.perf_counter(); respuesta=None
        try:
            with socket.create_connection(('127.0.0.1',puerto),timeout=2) as sock:
                sock.settimeout(2)
                eventos.append('Callao → Miraflores: SEND '+json.dumps(paquete,ensure_ascii=False))
                sock.sendall((json.dumps(paquete)+'\n').encode())
                with sock.makefile('rb') as f: respuesta=json.loads(f.readline(8192))
                eventos.append('Miraflores → Callao: RECEIVE '+json.dumps(respuesta,ensure_ascii=False))
            estado='Recibido' if respuesta['tipo']=='ACK' else 'Mensaje rechazado'
        except (OSError,ValueError) as e:
            estado='Nodo no disponible'; eventos.append(f'{estado}: {e}')
        return dict(estado=estado,eventos=eventos,respuesta=respuesta,ms=round((time.perf_counter()-inicio)*1000,2))
    finally:
        if p.poll() is None: p.terminate()
        try: p.wait(timeout=3)
        except subprocess.TimeoutExpired: p.kill(); p.wait()
        p.stdout.close()
