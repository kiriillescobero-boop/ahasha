"""Convierte una ilustración en lámina de pintar por números.
Uso: python3 convertir.py entrada.png salida_base [K]
Genera salida_base.png (mapa de zonas, paleta indexada) y salida_base.json (colores y orden).
"""
import sys, json
import numpy as np, cv2
from sklearn.cluster import MiniBatchKMeans
from scipy import ndimage as nd

N = 800

def convertir(src, out, K=30, min_area=150):
    img = cv2.imread(src, cv2.IMREAD_COLOR)
    img = cv2.resize(img, (N, N), interpolation=cv2.INTER_AREA)
    # 1) Aplanar texturas sin perder bordes
    flat = img.copy()
    for _ in range(3):
        flat = cv2.bilateralFilter(flat, 9, 40, 7)
    lab = cv2.cvtColor(flat, cv2.COLOR_BGR2LAB).reshape(-1, 3).astype(np.float32)
    # 2) Líneas negras del dibujo: se quitan y luego se rellenan con la zona vecina
    lum = lab[:, 0].reshape(N, N)
    dark = lum < 55
    thick = cv2.morphologyEx(dark.astype(np.uint8), cv2.MORPH_OPEN, np.ones((4, 4), np.uint8)).astype(bool)
    lines = dark & ~thick
    # 3) Agrupar colores
    keep = ~lines.reshape(-1)
    km = MiniBatchKMeans(n_clusters=K, random_state=1, batch_size=4096, n_init=3).fit(lab[keep][::3])
    labels = km.predict(lab).reshape(N, N)
    labels[lines] = -1
    # rellenar líneas con la zona más cercana
    idx = nd.distance_transform_edt(labels < 0, return_distances=False, return_indices=True)
    labels = labels[idx[0], idx[1]]
    # 4) Suavizar bordes (votación de vecinos)
    for _ in range(2):
        votes = np.zeros((K, N, N), np.float32)
        for k in range(K):
            votes[k] = cv2.blur((labels == k).astype(np.float32), (5, 5))
        labels = votes.argmax(0)
    # 5) Zonas muy pequeñas se juntan con la vecina
    for _ in range(4):
        changed = False
        for k in range(K):
            comp, n = nd.label(labels == k)
            if n == 0:
                continue
            sizes = nd.sum(np.ones_like(comp), comp, range(1, n + 1))
            small = np.where(sizes < min_area)[0] + 1
            if len(small) == 0:
                continue
            mask = np.isin(comp, small)
            tmp = labels.copy(); tmp[mask] = -1
            ii = nd.distance_transform_edt(tmp < 0, return_distances=False, return_indices=True)
            labels[mask] = tmp[ii[0], ii[1]][mask]
            changed = True
        if not changed:
            break
    # colores finales (media del original en cada grupo)
    rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB).reshape(-1, 3)
    used = sorted(set(labels.reshape(-1).tolist()))
    remap = {o: i for i, o in enumerate(used)}
    lab2 = np.vectorize(remap.get)(labels).astype(np.uint8)
    cols = []
    for o in used:
        m = (labels.reshape(-1) == o)
        cols.append([int(v) for v in np.median(rgb[m], axis=0)])
    # 6) Orden: primero lo de fuera y claro, al final lo pequeño y oscuro (ojos, detalles)
    yy, xx = np.mgrid[0:N, 0:N]
    dist = np.hypot(xx - N / 2, yy - N / 2) / (N * 0.7)
    info = []
    for i, c in enumerate(cols):
        m = lab2 == i
        area = m.sum() / (N * N)
        outer = dist[m].mean()
        light = (0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]) / 255
        score = outer * 1.0 + light * 0.5 + min(area, 0.15) * 2.0
        info.append(score)
    order = sorted(range(len(cols)), key=lambda i: -info[i])
    rank = {c: r for r, c in enumerate(order)}
    final = np.vectorize(rank.get)(lab2).astype(np.uint8)
    cols = [cols[i] for i in order]
    from PIL import Image
    im = Image.fromarray(final, mode='P')
    pal = sum(cols, []) + [0] * (768 - 3 * len(cols))
    im.putpalette(pal)
    im.save(out + '.png', optimize=True)
    json.dump({'colors': ['#%02X%02X%02X' % tuple(c) for c in cols]}, open(out + '.json', 'w'))
    return final, cols

if __name__ == '__main__':
    K = int(sys.argv[3]) if len(sys.argv) > 3 else 30
    f, c = convertir(sys.argv[1], sys.argv[2], K)
    print(len(c), 'colores')
