"""SO-Sim: aplicación de escritorio nativa con Tkinter."""
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
import threading, queue, json
from modulos import procesos, sincronizacion, memoria, entrada_salida, archivos, seguridad, distribuidos

BG='#f2f5f9'; WHITE='#ffffff'; INK='#203049'; MUTED='#586b80'; NAV='#19283d'; ACC='#226b87'
COLORS=['#337d9b','#a05b80','#298778','#b47732','#7668a8','#526aaf']

def fmt(x):
    if x is None: return '—'
    if isinstance(x,list): return ' · '.join(fmt(v) for v in x)
    if isinstance(x,bool): return 'Sí' if x else 'No'
    return str(x)

class App(tk.Tk):
    def __init__(self):
        super().__init__(); self.title('SO-Sim'); self.geometry('1250x820'); self.minsize(900,620); self.configure(bg=BG)
        self.seg=seguridad.Seguridad(); self.disco=archivos.Disco(); self.auth=None; self.busy=False; self.current=0
        style=ttk.Style(self); style.theme_use('clam')
        style.configure('.',font=('Segoe UI',10),background=BG,foreground=INK)
        style.configure('TFrame',background=BG); style.configure('TLabel',background=BG,foreground=INK)
        style.configure('Title.TLabel',font=('Segoe UI',23,'bold')); style.configure('Sub.TLabel',font=('Segoe UI',11),foreground=MUTED)
        style.configure('Heading.TLabel',font=('Segoe UI',13,'bold')); style.configure('TButton',padding=(11,7))
        style.configure('Accent.TButton',background=ACC,foreground=WHITE); style.map('Accent.TButton',background=[('active','#18556c')])
        style.configure('TNotebook',background=BG,borderwidth=0); style.configure('TNotebook.Tab',padding=(12,9),background='#e4ebf2'); style.map('TNotebook.Tab',background=[('selected',WHITE)],foreground=[('selected',ACC)])
        style.configure('Treeview',background=WHITE,fieldbackground=WHITE,rowheight=28); style.configure('Treeview.Heading',font=('Segoe UI',10,'bold'),background='#e1e9f1')
        self.nav=tk.Frame(self,bg=NAV,width=225); self.nav.pack(side='left',fill='y'); self.nav.pack_propagate(False)
        tk.Label(self.nav,text='SO-Sim',font=('Segoe UI',26,'bold'),fg=WHITE,bg=NAV).pack(anchor='w',padx=22,pady=(26,4))
        tk.Label(self.nav,text='Sistemas Operativos',fg='#a9bfd2',bg=NAV,font=('Segoe UI',11)).pack(anchor='w',padx=22,pady=(0,24))
        self.names=['Inicio','Procesos e hilos','Sincronización','Gestión de memoria','E/S y archivos','Seguridad','Sistemas distribuidos']; self.navs=[]
        for i,n in enumerate(self.names):
            b=tk.Button(self.nav,text=('⌂  ' if i==0 else f'{i:02d}  ')+n,anchor='w',relief='flat',bd=0,bg=NAV,fg=WHITE,activebackground='#304b66',activeforeground=WHITE,font=('Segoe UI',11),padx=18,pady=13,command=lambda i=i:self.show(i)); b.pack(fill='x',padx=9,pady=2); self.navs.append(b)
        self.session=tk.Label(self.nav,text='Sin sesión',bg=NAV,fg='#a9bfd2',wraplength=195,justify='left'); self.session.pack(side='bottom',anchor='w',padx=20,pady=24)
        self.main=ttk.Frame(self,padding=24); self.main.pack(side='left',fill='both',expand=True); self.show(0)
    def show(self,i):
        if self.busy: return
        self.current=i
        for b in self.main.winfo_children(): b.destroy()
        for j,b in enumerate(self.navs): b.configure(bg='#304b66' if i==j else NAV)
        ttk.Label(self.main,text=self.names[i],style='Title.TLabel').pack(anchor='w')
        subtitles=['Selecciona un módulo para comenzar.','Planificación de CPU y ejecución de procesos reales.','Productor-consumidor con semáforos y mutex.','Asignación, traducción de direcciones y reemplazo de páginas.','Transferencias, búferes y gestión del disco.','Autenticación, permisos y cifrado de archivos.','Comunicación entre nodos independientes.']
        ttk.Label(self.main,text=subtitles[i],style='Sub.TLabel').pack(anchor='w',pady=(3,17))
        [self.home,self.process_page,self.sync_page,self.memory_page,self.io_page,self.security_page,self.distributed_page][i]()
    def home(self):
        desc=['FCFS, SJF, Round Robin, Prioridad y diagramas de Gantt.','Hilos concurrentes y registro del búfer compartido.','FIFO, LRU, Óptimo, asignación y paginación.','Sondeo, interrupciones, DMA y disco virtual.','Roles, hash con sal, AES-GCM y virtualización.','RPC y paso de mensajes por TCP.']
        f=ttk.Frame(self.main); f.pack(fill='both',expand=True)
        for i,n in enumerate(self.names[1:]):
            card=tk.Frame(f,bg=WHITE,highlightbackground='#dbe3ec',highlightthickness=1,padx=20,pady=18); card.grid(row=i//2,column=i%2,sticky='nsew',padx=6,pady=6)
            tk.Label(card,text=f'0{i+1}  {n}',bg=WHITE,fg=INK,font=('Segoe UI',14,'bold')).pack(anchor='w')
            tk.Label(card,text=desc[i],bg=WHITE,fg=MUTED,wraplength=280,justify='left').pack(anchor='w',pady=10)
            ttk.Button(card,text='Abrir módulo',command=lambda i=i:self.show(i+1)).pack(anchor='w')
        for c in range(2): f.columnconfigure(c,weight=1)
    def tabs(self,names):
        nb=ttk.Notebook(self.main); nb.pack(fill='both',expand=True); result=[]
        for n in names:
            f=ttk.Frame(nb,padding=12); nb.add(f,text=n); result.append(f)
        return result
    def section(self,parent,description):
        ttk.Label(parent,text=description,wraplength=830,justify='left').pack(anchor='w',pady=(0,8))
        form=ttk.Frame(parent); form.pack(fill='x'); actions=ttk.Frame(parent); actions.pack(fill='x',pady=8)
        holder=ttk.Frame(parent); holder.pack(fill='both',expand=True)
        canvas=tk.Canvas(holder,bg=BG,highlightthickness=0); v=ttk.Scrollbar(holder,orient='vertical',command=canvas.yview); v.pack(side='right',fill='y'); canvas.pack(side='left',fill='both',expand=True); canvas.configure(yscrollcommand=v.set)
        out=ttk.Frame(canvas); win=canvas.create_window(0,0,window=out,anchor='nw'); out.bind('<Configure>',lambda e:canvas.configure(scrollregion=canvas.bbox('all'))); canvas.bind('<Configure>',lambda e:canvas.itemconfigure(win,width=e.width))
        return form,actions,out
    def entry(self,f,label,value='',row=0,col=0,options=None,secret=False,width=20):
        cell=ttk.Frame(f); cell.grid(row=row,column=col,sticky='ew',padx=(0,12),pady=4); f.columnconfigure(col,weight=1)
        ttk.Label(cell,text=label).pack(anchor='w'); var=tk.StringVar(value=value)
        w=ttk.Combobox(cell,textvariable=var,values=options,state='readonly',width=width) if options else ttk.Entry(cell,textvariable=var,show='*' if secret else '',width=width)
        w.pack(fill='x'); return var
    def area(self,f,label,value,row=0,height=4):
        ttk.Label(f,text=label).grid(row=row,column=0,columnspan=4,sticky='w'); w=tk.Text(f,height=height,font=('Consolas',10),bg=WHITE,fg=INK,relief='solid',bd=1,wrap='word'); w.insert('1.0',value); w.grid(row=row+1,column=0,columnspan=4,sticky='ew',pady=(2,5)); f.columnconfigure(0,weight=1); return w
    def button(self,f,label,fn):
        b=ttk.Button(f,text=label,command=fn,style='Accent.TButton'); b.pack(side='left',padx=(0,5),pady=2); return b
    def clear(self,o):
        for w in o.winfo_children(): w.destroy()
    def label(self,o,s,heading=False):
        ttk.Label(o,text=s,style='Heading.TLabel' if heading else 'TLabel',wraplength=850,justify='left').pack(anchor='w',pady=(8,4))
    def table(self,o,headers,rows):
        rows=list(rows); fr=ttk.Frame(o); fr.pack(fill='x',pady=5); tree=ttk.Treeview(fr,columns=list(range(len(headers))),show='headings',height=max(1,min(10,len(rows))))
        sx=ttk.Scrollbar(fr,orient='horizontal',command=tree.xview); sy=ttk.Scrollbar(fr,orient='vertical',command=tree.yview); tree.configure(xscrollcommand=sx.set,yscrollcommand=sy.set); sx.pack(side='bottom',fill='x'); sy.pack(side='right',fill='y'); tree.pack(fill='x',expand=True)
        for i,h in enumerate(headers):
            tree.heading(i,text=h); length=max([len(h)]+[len(fmt(r[i])) for r in rows[:100]]); tree.column(i,width=max(80,min(410,length*7+18)),minwidth=65,stretch=True)
        for r in rows: tree.insert('', 'end',values=[fmt(v) for v in r])
        return tree
    def log(self,o,lines):
        text=tk.Text(o,height=min(16,max(3,sum(max(1,line.count('\n')+1+(len(line)//100)) for line in lines)+1)),wrap='word',bg=WHITE,fg=INK,font=('Consolas',10),relief='flat',padx=8,pady=8); text.pack(fill='x',pady=5); text.insert('1.0','\n'.join(lines)); text.config(state='disabled')
    def bars(self,o,items):
        items=list(items); c=tk.Canvas(o,height=32*len(items)+10,bg=WHITE,highlightthickness=0); c.pack(fill='x',pady=5)
        def draw(e=None):
            c.delete('all'); w=max(c.winfo_width(),320); mx=max([v for _,v in items]+[1]);
            for i,(n,v) in enumerate(items):
                y=8+i*32; c.create_text(10,y+10,text=n,anchor='w',fill=INK); c.create_rectangle(150,y,w-65,y+20,fill='#e5edf3',outline=''); c.create_rectangle(150,y,150+(w-215)*v/mx,y+20,fill=ACC,outline=''); c.create_text(w-8,y+10,text=str(v),anchor='e',fill=INK)
        c.bind('<Configure>',draw)
    def cells(self,o,values):
        c=tk.Canvas(o,bg=WHITE,height=((len(values)+11)//12)*36+8,highlightthickness=0); c.pack(fill='x',pady=4)
        for i,v in enumerate(values):
            x=5+i%12*60; y=5+i//12*36; c.create_rectangle(x,y,x+56,y+32,fill='#e4edf5' if v is None else '#b7dce7',outline=''); c.create_text(x+28,y+8,text=str(i),font=('Segoe UI',8),fill=MUTED); c.create_text(x+28,y+22,text=fmt(v).split('/')[-1][:8],fill=INK,font=('Segoe UI',9))
    def execute(self,o,work,render):
        if self.busy: return
        self.clear(o); self.label(o,'Ejecutando…'); self.busy=True; q=queue.Queue()
        def worker():
            try: q.put((True,work()))
            except Exception as e: q.put((False,str(e) or type(e).__name__))
        threading.Thread(target=worker,daemon=True).start()
        def poll():
            try: ok,d=q.get_nowait()
            except queue.Empty: self.after(40,poll); return
            self.busy=False; self.clear(o)
            try:
                if ok: render(d)
                else: self.label(o,'Error: '+d)
            except Exception as e: self.label(o,'Error al mostrar resultados: '+str(e))
        self.after(40,poll)
    def safe(self,o,fn):
        try: fn()
        except Exception as e: self.clear(o); self.label(o,'Error: '+str(e))
    def process_page(self):
        a,b=self.tabs(['Planificador CPU','Procesos e hilos reales']); f,act,o=self.section(a,'Una fila por proceso: PID, llegada, ráfaga, prioridad. Menor número = mayor prioridad.')
        p=self.area(f,'Procesos','P1,0,5,3\nP2,1,3,4\nP3,2,8,1\nP4,3,6,2'); q=self.entry(f,'Quantum','4',2)
        def run():
            ps=[]
            for line in p.get('1.0','end').strip().splitlines():
                if not line.strip(): continue
                pid,l,r,pr=line.split(','); ps.append(dict(id=pid,llegada=int(l),rafaga=int(r),prioridad=int(pr)))
            quantum=int(q.get()); self.execute(o,lambda:procesos.comparar(ps,quantum),render)
        def render(ds):
            self.label(o,'Comparación de promedios',True); self.table(o,['Algoritmo','Espera','Respuesta','Retorno','CPU %','Rendimiento'],[[d['algoritmo'],*[d['promedio'][k] for k in ('espera','respuesta','retorno','utilizacion','rendimiento')]] for d in ds]); self.label(o,'Espera promedio'); self.bars(o,[(d['algoritmo'],d['promedio']['espera']) for d in ds]); self.label(o,'Respuesta promedio'); self.bars(o,[(d['algoritmo'],d['promedio']['respuesta']) for d in ds])
            for d in ds:
                self.label(o,d['algoritmo']+' · Gantt',True); gs=d['gantt']; w=max(680,min(6000,len(gs)*48)); fr=ttk.Frame(o); fr.pack(fill='x'); c=tk.Canvas(fr,height=63,bg=WHITE,highlightthickness=0,scrollregion=(0,0,w,63)); c.pack(fill='x'); sb=ttk.Scrollbar(fr,orient='horizontal',command=c.xview); sb.pack(fill='x'); c.configure(xscrollcommand=sb.set); total=gs[-1]['fin']; pal={p['id']:COLORS[i%len(COLORS)] for i,p in enumerate(d['procesos'])}
                for g in gs:
                    x=g['inicio']/total*(w-20)+10; x2=g['fin']/total*(w-20)+10; c.create_rectangle(x,5,x2,36,fill=pal.get(g['id'],'#78879a'),outline=WHITE); 
                    if x2-x>20: c.create_text((x+x2)/2,20,text=g['id'][:10],fill=WHITE); c.create_text(x,46,text=str(g['inicio']),anchor='w',fill=INK)
                c.create_text(w-10,46,text=str(total),anchor='e',fill=INK); self.table(o,['PID','Llegada','Ráfaga','Prioridad','Inicio','Fin','Espera','Respuesta','Retorno'],[[p[k] for k in ('id','llegada','rafaga','prioridad','inicio','fin','espera','respuesta','retorno')] for p in d['procesos']])
        self.button(act,'Comparar algoritmos',lambda:self.safe(o,run)); f,act,o2=self.section(b,'Creación de un subproceso y tres hilos reales: PID, PPID y TID.'); self.button(act,'Ejecutar demostración',lambda:self.execute(o2,procesos.demo_procesos,lambda d:self.log(o2,d['log']+[d['nota']])))
    def sync_page(self):
        f,a,o=self.section(self.main,'Los semáforos vacíos, llenos y mutex protegen el búfer compartido.')
        vs=[self.entry(f,n,v,0,i) for i,(n,v) in enumerate([('Productores','2'),('Consumidores','2'),('Insumos por productor','5'),('Capacidad','5')])]
        def render(d):
            self.label(o,f"Producidos: {d['producidos']}   |   Consumidos: {d['consumidos']}   |   Máximo: {d['maximo']}/{d['capacidad']}   |   Correcto: {fmt(d['correcto'])}",True); self.table(o,['Paso','Hora','ID hilo','Actor','Acción','Insumo','Búfer','Ocupación'],[[e[k] for k in ('paso','hora','hilo','actor','accion','item','buffer','ocupacion')] for e in d['eventos']]); self.bars(o,[(str(e['paso'])+' '+e['actor'],e['ocupacion']) for e in d['eventos'][:20]])
        def run():
            args=[int(v.get()) for v in vs]; self.execute(o,lambda:sincronizacion.productor_consumidor(*args),render)
        self.button(a,'Ejecutar hilos',lambda:self.safe(o,run))
    def memory_page(self):
        a,b=self.tabs(['Reemplazo de páginas','Asignación y paginación']); f,act,o=self.section(a,'Compara los tres algoritmos con una misma cadena de referencias.')
        refs=self.entry(f,'Referencias','2,3,2,1,5,2,4,5,3,2,5,2,6,1,3,6',0,0,width=55); m=self.entry(f,'Marcos','3',0,1)
        def render(ds):
            self.table(o,['Algoritmo','Fallos','Aciertos','Tasa de aciertos %'],[[d[k] for k in ('algoritmo','fallos','aciertos','tasa')] for d in ds]); self.bars(o,[(d['algoritmo'],d['fallos']) for d in ds])
            for d in ds:
                self.label(o,d['algoritmo'],True); self.table(o,['Paso','Página','Marcos','Fallo','Víctima'],[[s[k] for k in ('paso','pagina','marcos','fallo','victima')] for s in d['pasos']])
        def run():
            rr=[int(x) for x in refs.get().replace(',',' ').split()]; mm=int(m.get()); self.execute(o,lambda:memoria.comparar(rr,mm),render)
        self.button(act,'Comparar reemplazos',lambda:self.safe(o,run)); f,act,o2=self.section(b,'First-fit y paginación. Operaciones: asignar,PID,tamaño o liberar,PID.')
        total=self.entry(f,'Memoria total','32',0,0); page=self.entry(f,'Tamaño de página','4',0,1); ops=self.area(f,'Operaciones','asignar,A,9\nasignar,B,6\nasignar,C,7\nliberar,B\nasignar,D,12',1,5); pid=self.entry(f,'PID para traducir (opcional)','C',3,0); addr=self.entry(f,'Dirección virtual','5',3,1)
        def run2():
            oo=[]
            for line in ops.get('1.0','end').strip().splitlines():
                if not line.strip(): continue
                parts=[x.strip() for x in line.split(',')]; ac,p=parts[:2]
                if (ac=='asignar' and len(parts)==3): oo.append(dict(accion=ac,id=p,tamano=int(parts[2])))
                elif ac=='liberar' and len(parts)==2: oo.append(dict(accion=ac,id=p))
                else: raise ValueError('Formato de operación inválido.')
            t,pg,pp,ad=int(total.get()),int(page.get()),pid.get().strip(),int(addr.get()) if pid.get().strip() else 0
            def work():
                d=memoria.asignar(t,pg,oo)
                if pp: d['traduccion']=memoria.traducir(d['tabla'],d['tamanos'],pg,pp,ad)
                return d
            self.execute(o2,work,render2)
        def render2(d):
            self.label(o2,'Asignación contigua final',True); self.cells(o2,d['contigua']); self.label(o2,'Marcos finales',True); self.cells(o2,d['marcos']); self.table(o2,['PID','Tamaño','Marcos'],[[p,d['tamanos'][p],v] for p,v in d['tabla'].items()]); self.table(o2,['Operación','Resultado','Libre','Mayor hueco','Frag. externa','Frag. interna'],[[h[k] for k in ('operacion','mensaje','libre','mayor','externa','interna')] for h in d['historia']]); self.label(o2,'Fragmentación externa: libre menos mayor hueco. Residuo: '+str(d['residuo']));
            if 'traduccion' in d: self.table(o2,['PID','Virtual','Página','Marco','Desplazamiento','Física'],[[d['traduccion'][k] for k in ('pid','virtual','pagina','marco','desplazamiento','fisica')]])
        self.button(act,'Simular memoria',lambda:self.safe(o2,run2))
    def io_page(self):
        a,b,c=self.tabs(['Métodos de E/S','Búfer','Disco virtual']); f,act,o=self.section(a,'Compara el tiempo de CPU de sondeo, interrupciones y DMA.'); n=self.entry(f,'Bytes a transferir','4096')
        def render(ds):
            self.table(o,['Método','CPU (µs)','Transferencia ideal (µs)','CPU/transferencia %','Descripción'],[[d[k] for k in ('metodo','cpu','transferencia','porcentaje','nota')] for d in ds]); self.bars(o,[(d['metodo'],d['cpu']) for d in ds]); self.label(o,'CPU / tiempo ideal de transferencia; no es una medición física de utilización.')
        def run():
            nn=int(n.get()); self.execute(o,lambda:entrada_salida.comparar(nn),render)
        self.button(act,'Comparar uso de CPU',lambda:self.safe(o,run)); f,act,o2=self.section(b,'El dispositivo deposita unidades y la CPU las retira cada tres ticks.')
        qty=self.entry(f,'Unidades','12',0,0); cap=self.entry(f,'Capacidad','4',0,1)
        def render2(d):
            self.label(o2,f"Ticks: {d['ticks']} | Procesados: {d['procesados']}",True); self.table(o2,['Tick','Ocupación','Recibidos','Procesados','Evento'],[[e[k] for k in ('tick','ocupacion','recibidos','procesados','evento')] for e in d['eventos']]); self.bars(o2,[(f"Tick {e['tick']}",e['ocupacion']) for e in d['eventos'][:20]])
        def run2():
            x,y=int(qty.get()),int(cap.get()); self.execute(o2,lambda:entrada_salida.buffering(x,y),render2)
        self.button(act,'Simular búfer',lambda:self.safe(o2,run2)); f,act,o3=self.section(c,'Disco de 32 bloques de 16 bytes. Inicia sesión en Seguridad para operar; los permisos son octales.')
        path=self.entry(f,'Ruta absoluta','/recetas/aji.txt',0,0); met=self.entry(f,'Asignación','Contigua',0,1,['Contigua','Enlazada','Indexada']); perm=self.entry(f,'Permisos','640',1,0); k=self.entry(f,'Bloque lógico (desde 1)','1',1,1); content=self.area(f,'Contenido','Receta de ají de gallina: pollo, ají amarillo y pan.',2,3)
        def op_run(op):
            if self.busy:return
            u=self.seg.usuario(self.auth['token'] if self.auth else None); r=path.get(); txt=content.get('1.0','end-1c'); m,p=met.get(),perm.get(); extra=None
            if op=='crear': self.disco.crear(u,r,txt,m,p)
            elif op=='leer': extra=self.disco.leer(u,r,int(k.get()))
            elif op=='escribir': self.disco.escribir(u,r,txt)
            elif op=='chmod': self.disco.chmod(u,r,p)
            elif op=='eliminar': self.disco.eliminar(u,r)
            elif op=='reiniciar':
                if u!='chef': raise PermissionError('Solo chef puede reiniciar el disco.')
                self.disco=archivos.Disco()
            d=self.disco.estado(); self.clear(o3); self.label(o3,f'Operación {op} completada. Usuario: {u}',True)
            if extra: self.log(o3,['Contenido: '+extra['contenido'],'Lecturas: '+fmt(extra['lecturas'])+' ('+str(extra['cantidad'])+')'])
            self.label(o3,'Bloques físicos'); self.cells(o3,d['bloques']); self.table(o3,['Ruta','Propietario','Permisos','Método','Bloques','Índice'],[[a[x] for x in ('ruta','propietario','permisos','metodo','bloques','indice')] for a in d['archivos']])
        for op in ('listar','crear','leer','escribir','chmod','eliminar','reiniciar'): self.button(act,op.capitalize(),lambda op=op:self.safe(o3,lambda:op_run(op)))
        act2=ttk.Frame(c); act2.pack(before=act,fill='x'); self.button(act2,'Iniciar sesión',lambda:self.show(5))
        def compare():
            d=archivos.comparar(int(k.get())); self.clear(o3); self.table(o3,['Método','Lecturas'],[[a['metodo'],a['lecturas']] for a in d]); self.bars(o3,[(a['metodo'],a['lecturas']) for a in d])
        self.button(act2,'Comparar lecturas',lambda:self.safe(o3,compare))
    def security_page(self):
        a,b,c,d=self.tabs(['Autenticación y roles','Hash con sal','Cifrado de archivos','Virtualización']); f,act,o=self.section(a,'Cuentas de demostración: chef / Chef123! · ayudante / Ayuda123! · visitante / Visita123!')
        u=self.entry(f,'Usuario','chef',0,0,['chef','ayudante','visitante']); p=self.entry(f,'Contraseña','',0,1,secret=True)
        def roles(): self.table(o,['Rol','Permisos'],[['Administrador','Crear, leer, escribir, cambiar permisos, eliminar según DAC; reiniciar disco'],['Editor','Crear, leer, escribir, cambiar permisos y eliminar según DAC'],['Lector','Solo lectura si DAC lo permite']])
        roles()
        def login():
            if self.busy:return
            new=self.seg.login(u.get(),p.get());
            if self.auth: self.seg.logout(self.auth['token'])
            self.auth=new; p.set(''); self.session.configure(text=new['usuario']+' · '+new['rol']); self.clear(o); self.label(o,'Sesión iniciada: '+new['usuario'],True); roles()
        def logout():
            if self.busy:return
            if self.auth:self.seg.logout(self.auth['token'])
            self.auth=None; self.session.configure(text='Sin sesión'); self.clear(o); self.label(o,'Sesión cerrada.'); roles()
        self.button(act,'Iniciar sesión',lambda:self.safe(o,login)); self.button(act,'Cerrar sesión',logout); self.button(act,'Ir al disco virtual',lambda:self.show(4))
        f,act,o2=self.section(b,'PBKDF2-HMAC-SHA256 con 200 000 iteraciones y sal aleatoria.'); pw=self.entry(f,'Contraseña de ejemplo','Demo123!',secret=True)
        def hash_run():
            s=pw.get(); self.execute(o2,lambda:self.seg.hash_demo(s),lambda ds:self.table(o2,['Sal (hex)','Hash derivado (hex)'],[[x['sal'],x['hash']] for x in ds]))
        self.button(act,'Generar dos hashes',hash_run)
        f,act,o3=self.section(c,'AES-256-GCM con sal y nonce aleatorios. Requiere sesión. Archivos de hasta 2 MB.')
        file=self.entry(f,'Archivo','',0,0,width=50); key=self.entry(f,'Frase de paso (mín. 8 caracteres)','',1,0,secret=True)
        def browse():
            name=filedialog.askopenfilename(parent=self)
            if name:file.set(name)
        self.button(act,'Seleccionar archivo',browse)
        def crypto(op):
            if self.busy:return
            self.seg.usuario(self.auth['token'] if self.auth else None); source=Path(file.get()); secret=key.get()
            if not source.is_file(): raise ValueError('Seleccione un archivo válido.')
            if source.stat().st_size>(2_000_000 if op=='cifrar' else 2_000_048): raise ValueError('Máximo 2 MB.')
            default=source.name+'.sos' if op=='cifrar' else (source.stem if source.suffix=='.sos' else source.name+'.descifrado'); dest=filedialog.asksaveasfilename(parent=self,initialfile=default)
            if not dest:return
            target=Path(dest)
            if target.resolve()==source.resolve():raise ValueError('Elija un destino distinto del archivo original.')
            def work():
                data=source.read_bytes(); result=(seguridad.cifrar if op=='cifrar' else seguridad.descifrar)(data,secret); target.write_bytes(result); return len(result)
            self.execute(o3,work,lambda n:self.label(o3,f'Archivo guardado: {target}\nTamaño: {n} bytes.',True))
        self.button(act,'Cifrar y guardar',lambda:self.safe(o3,lambda:crypto('cifrar'))); self.button(act,'Descifrar y guardar',lambda:self.safe(o3,lambda:crypto('descifrar')))
        self.label(d,'Máquinas virtuales y contenedores',True); self.table(d,['Criterio','Máquina virtual','Contenedor'],[['Aislamiento','SO invitado y hardware virtual','Procesos aislados; kernel compartido'],['Consumo','Mayor','Menor'],['Arranque','Generalmente más lento','Generalmente más rápido'],['SO-Sim','VM Linux para prácticas POSIX','Empaquetado portable']]); self.label(d,'Comparación conceptual. Para fork/exec explícitos en Windows se puede usar WSL o una VM Linux.')
    def distributed_page(self):
        tabs=self.tabs(['RPC','Paso de mensajes']);
        for tab,protocol in zip(tabs,['RPC','Mensajes']): self.communication_tab(tab,protocol)
    def communication_tab(self,tab,protocol):
        rpc=protocol=='RPC'; f,act,o=self.section(tab,'XML-RPC: el cliente invoca registrar() en otro proceso y recibe el resultado.' if rpc else 'TCP: el cliente construye un mensaje JSON, lo envía y recibe una confirmación ACK del receptor.')
        msg=self.entry(f,'Mensaje','Pedido 42: ají de gallina',0,0,width=50); mode=self.entry(f,'Escenario','normal',0,1,['normal','error','caido'])
        def render(d):
            self.label(o,f"{d['estado']}  |  Tiempo: {d['ms']} ms",True)
            canvas=tk.Canvas(o,height=105,bg=WHITE,highlightthickness=0); canvas.pack(fill='x',pady=5)
            def draw(e):
                w=e.width; canvas.delete('all'); canvas.create_rectangle(15,20,150,85,fill='#d9eaf1',outline=''); canvas.create_rectangle(w-150,20,w-15,85,fill='#d9eaf1',outline=''); canvas.create_text(82,52,text='Callao',fill=INK); canvas.create_text(w-82,52,text='Miraflores',fill=INK); canvas.create_line(155,38,w-155,38,arrow='last',fill=ACC,width=2); canvas.create_text(w/2,25,text='registrar()' if rpc else 'SEND JSON',fill=INK); 
                if d['respuesta'] is not None: canvas.create_line(w-155,70,155,70,arrow='last',fill=ACC,width=2); canvas.create_text(w/2,85,text='Resultado' if rpc else 'ACK / ERROR',fill=INK)
            canvas.bind('<Configure>',draw); self.log(o,d['eventos']);
            if d['respuesta'] is not None:self.log(o,[json.dumps(d['respuesta'],ensure_ascii=False,indent=2)])
        def run():
            s,m=msg.get(),mode.get(); self.execute(o,lambda:(distribuidos.rpc if rpc else distribuidos.mensajes)(s,m),render)
        self.button(act,'Enviar RPC' if rpc else 'Enviar mensaje',run)

if __name__=='__main__': App().mainloop()
