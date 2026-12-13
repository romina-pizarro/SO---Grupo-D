import unittest, os
from modulos import procesos, sincronizacion, memoria, entrada_salida, archivos, seguridad, distribuidos
P=[dict(id=f'P{i+1}',llegada=a,rafaga=b,prioridad=c) for i,(a,b,c) in enumerate([(0,5,3),(1,3,4),(2,8,1),(3,6,2)])]
REF=[2,3,2,1,5,2,4,5,3,2,5,2,6,1,3,6]
class Modulos(unittest.TestCase):
    def test_plan_clase(self):
        d=procesos.comparar(P,4); self.assertEqual([x['promedio']['espera'] for x in d],[5.75,5.25,9.25,7.75]); self.assertEqual(d[2]['promedio']['respuesta'],4)
    def test_ocioso_rr(self):
        p=[dict(id='A',llegada=3,rafaga=3,prioridad=1),dict(id='B',llegada=5,rafaga=1,prioridad=1)]
        d=procesos.planificar(p,'Round Robin',2); self.assertEqual([x['id'] for x in d['gantt']],['OCIOSO','A','B','A']); self.assertEqual(d['procesos'][1]['respuesta'],0)
    def test_procesos_reales(self): self.assertEqual(len(procesos.demo_procesos()['log']),6)
    def test_semaforos(self):
        for p,c,n,cap in [(2,2,5,5),(3,7,2,1),(1,8,1,1),(4,2,8,2)]:
            d=sincronizacion.productor_consumidor(p,c,n,cap); self.assertTrue(d['correcto']); self.assertEqual(d['consumidos'],p*n)
    def test_reemplazo(self):
        self.assertEqual([x['fallos'] for x in memoria.comparar(REF,3)],[12,10,8]); self.assertEqual([x['fallos'] for x in memoria.comparar(REF,4)],[9,9,7])
    def test_belady(self):
        r=[1,2,3,4,1,2,5,1,2,3,4,5]; self.assertEqual(memoria.reemplazo(r,3,'FIFO')['fallos'],9); self.assertEqual(memoria.reemplazo(r,4,'FIFO')['fallos'],10)
    def test_memoria(self):
        ops=[dict(accion='asignar',id='A',tamano=9),dict(accion='asignar',id='B',tamano=6),dict(accion='asignar',id='C',tamano=7),dict(accion='liberar',id='B'),dict(accion='asignar',id='D',tamano=12)]
        d=memoria.asignar(32,4,ops); self.assertNotIn('D',d['contigua']); self.assertIn('D',d['tabla']); self.assertEqual(memoria.traducir(d['tabla'],d['tamanos'],4,'C',5)['fisica'],25)
        with self.assertRaises(ValueError): memoria.traducir(d['tabla'],d['tamanos'],4,'C',7)
    def test_io(self): self.assertEqual([x['cpu'] for x in entrada_salida.comparar(4096)],[40960,22528,25])
    def test_buffer(self):
        d=entrada_salida.buffering(10,2); self.assertEqual(d['procesados'],10); self.assertTrue(all(x['ocupacion']<=2 for x in d['eventos']))
    def test_disco(self):
        d=archivos.Disco(); d.crear('chef','/recetas/a','a'*33,'Indexada','640'); self.assertEqual(d.leer('ayudante','/recetas/a',3)['cantidad'],2)
        with self.assertRaises(PermissionError): d.leer('visitante','/recetas/a')
        with self.assertRaises(PermissionError): d.escribir('ayudante','/recetas/a','x')
        d.chmod('chef','/recetas/a','644'); self.assertEqual(d.leer('visitante','/recetas/a')['contenido'],'a'*33); d.eliminar('chef','/recetas/a'); self.assertTrue(all(x is None for x in d.bloques))
    def test_asignaciones_archivos(self):
        for metodo,n in [('Contigua',1),('Enlazada',3),('Indexada',2)]:
            d=archivos.Disco(); d.crear('chef','/recetas/a','a'*33,metodo,'644'); self.assertEqual(d.leer('chef','/recetas/a',3)['cantidad'],n)
    def test_auth(self):
        s=seguridad.Seguridad(); a=s.login('chef','Chef123!'); self.assertEqual(s.usuario(a['token']),'chef'); s.logout(a['token'])
        with self.assertRaises(PermissionError): s.usuario(a['token'])
        with self.assertRaises(PermissionError): s.login('chef','no')
    def test_cifrado(self):
        x=os.urandom(200); e=seguridad.cifrar(x,'clave123'); self.assertEqual(seguridad.descifrar(e,'clave123'),x)
        with self.assertRaises(ValueError): seguridad.descifrar(e,'otra1234')
        with self.assertRaises(ValueError): seguridad.descifrar(e[:-1]+bytes([e[-1]^1]),'clave123')
    def test_rpc(self):
        for m,e in [('normal','Recibido'),('error','Error RPC'),('caido','Nodo no disponible')]: self.assertEqual(distribuidos.rpc('Pedido',m)['estado'],e)
    def test_mensajes(self):
        for m,e in [('normal','Recibido'),('error','Mensaje rechazado'),('caido','Nodo no disponible')]:
            d=distribuidos.mensajes('Pedido de ají',m); self.assertEqual(d['estado'],e)
            if m=='normal': self.assertEqual(d['respuesta']['recibido'],'Pedido de ají')
if __name__=='__main__': unittest.main()
