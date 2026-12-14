"""Convierte una ilustración en lámina y la deja lista para que la app la descargue.
Uso (desde la raíz del repositorio):
  python3 taller/publicar.py ilustracion.png <categoria> <n> "<título>"
Hace: convertir.py -> preparar (zonas, bordes y números) -> laminas/<cat>-<n>.art
y añade la línea a laminas/indice.tsv. No hace commit."""
import sys, os, subprocess, tempfile, shutil, datetime
png, cat, n, titulo = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
taller = os.path.join(raiz, 'taller')
with tempfile.TemporaryDirectory() as d:
    lam = os.path.join(d, 'lam'); os.makedirs(lam)
    subprocess.run([sys.executable, os.path.join(taller, 'convertir.py'), png, os.path.join(lam, f'{cat}-{n}')], check=True, stdout=subprocess.DEVNULL)
    tit = os.path.join(d, 'titulos.tsv')
    open(tit, 'w', encoding='utf-8').write(f'{cat}\t{n}\t{titulo}\n')
    salida = os.path.join(d, 'art')
    r = subprocess.run([os.path.join(taller, 'preparar', 'bin', 'preview'), 'ilus', lam, tit, salida],
                       capture_output=True, text=True, env={**os.environ, 'JAVA_TOOL_OPTIONS': '-Dfile.encoding=UTF-8 -Dstdout.encoding=UTF-8'})
    print(r.stdout.strip() or r.stderr.strip()[-500:])
    art = os.path.join(salida, f'{cat}-{n}.art')
    if r.returncode != 0 or not os.path.exists(art):
        sys.exit('FALLO al preparar la lámina')
    shutil.copy(art, os.path.join(raiz, 'laminas', f'{cat}-{n}.art'))
    for ext in ('png', 'json'):
        shutil.copy(os.path.join(lam, f'{cat}-{n}.{ext}'), os.path.join(taller, 'fuente', f'{cat}-{n}.{ext}'))
idx = os.path.join(raiz, 'laminas', 'indice.tsv')
lineas = open(idx, encoding='utf-8').read().splitlines() if os.path.exists(idx) else ['# categoria\tnumero\ttitulo\tfecha']
lineas = [l for l in lineas if not l.startswith(f'{cat}\t{n}\t')]
lineas.append(f'{cat}\t{n}\t{titulo}\t{datetime.date.today().isoformat()}')
open(idx, 'w', encoding='utf-8').write('\n'.join(lineas) + '\n')
print('publicada', f'{cat}-{n}', titulo)
