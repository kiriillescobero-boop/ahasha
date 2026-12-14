"""Descarga la página exportada de Canva y comprueba que no está en blanco.
Uso: python3 bajar.py salida.png URL [miniatura.png]
Si se da la miniatura que devolvió Canva al generar, avisa si no se parecen."""
import sys, subprocess, numpy as np
from PIL import Image
out, url = sys.argv[1], sys.argv[2]
tmp = out + '.descarga'
subprocess.run(['curl', '-s', '-m', '90', '-o', tmp, url], check=True)
im = Image.open(tmp).convert('RGB')
a = np.asarray(im.resize((64, 64)), np.float32)
if a.std() < 5:
    print('EN BLANCO: exporta otra página'); sys.exit(1)
if len(sys.argv) > 3:
    t = np.asarray(Image.open(sys.argv[3]).convert('RGB').resize((64, 64)), np.float32)
    mse = ((a - t) ** 2).mean()
    print('parecido con la miniatura:', round(mse), '(ok si < 2500)')
im.save(out)
import os; os.remove(tmp)
print('ok', im.size)
