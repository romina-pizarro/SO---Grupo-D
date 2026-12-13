"""Demostración POSIX de la semana 3; ejecutar en Linux/macOS o WSL."""
import os, sys
if __name__=='__main__':
    if not hasattr(os,'fork'):
        print('fork() no está disponible en Windows. Use WSL/Linux o la demo portable del simulador.'); sys.exit(0)
    print(f'Padre PID={os.getpid()}',flush=True)
    pid=os.fork()
    if pid==0:
        print(f'Hijo antes de exec PID={os.getpid()}',flush=True)
        try: os.execl(sys.executable,sys.executable,'-c','import os; print("Programa nuevo, mismo PID:", os.getpid())')
        except OSError: os._exit(1)
    _,status=os.waitpid(pid,0)
    print('Padre: hijo finalizado, código',os.waitstatus_to_exitcode(status))
