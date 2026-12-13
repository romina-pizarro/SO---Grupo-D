"""Nodo servidor RPC: proceso separado, escucha solo en loopback."""
from xmlrpc.server import SimpleXMLRPCServer
import os, sys

def main():
    with SimpleXMLRPCServer(('127.0.0.1',0),logRequests=False,allow_none=True) as server:
        pedidos=[]
        def registrar(origen,contenido):
            if not contenido.strip(): raise ValueError('Mensaje vacío')
            pedidos.append(dict(origen=origen,contenido=contenido)); return dict(destino='Miraflores',pid=os.getpid(),recibido=contenido,total=len(pedidos))
        server.register_function(registrar,'registrar'); print(server.server_address[1],flush=True); server.serve_forever()
def mensajes():
    import socketserver, json
    class Receptor(socketserver.StreamRequestHandler):
        def handle(self):
            try:
                d=json.loads(self.rfile.readline(8192))
                if d.get('tipo')!='PEDIDO' or not d.get('contenido','').strip():
                    raise ValueError('Mensaje vacío o inválido')
                r=dict(tipo='ACK',destino='Callao',pid=os.getpid(),recibido=d['contenido'])
            except (ValueError,AttributeError,TypeError):
                r=dict(tipo='ERROR',detalle='Mensaje vacío o inválido')
            self.wfile.write((json.dumps(r)+'\n').encode())
    with socketserver.TCPServer(('127.0.0.1',0),Receptor) as server:
        print(server.server_address[1],flush=True); server.serve_forever()

if __name__=='__main__':
    mensajes() if sys.argv[1:]==['mensajes'] else main()

