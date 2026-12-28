"""Genera mapa.js y puertos.js para El navegante.

Uso: pip install shapely scipy numpy
     python3 generar.py ne_10m_land.geojson
El mapa es de Natural Earth (dominio público):
https://github.com/nvkelso/natural-earth-vector/blob/master/geojson/ne_10m_land.geojson

Todo se guarda en grados Mercator: x es la longitud; y, la latitud proyectada.
"""
import json, math, sys
from pathlib import Path
import numpy as np
import shapely
from shapely.geometry import LineString, Point, box, shape
from shapely.ops import nearest_points, unary_union
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components, dijkstra

# Puertos que existían hacia el 46 a. C.: nombre, región, nombre actual, longitud, latitud.
# Quedan fuera a propósito: Cartago (en ruinas), Corinto (refundada en 44 a. C.), Valentia
# (arrasada en 75 a. C.), Cesarea Marítima y Barcino (posteriores), Gades y Tingis (pasados los Pilares).
PUERTOS = [
    ("Carteia", "Hispania", "San Roque, España", -5.41, 36.18), ("Málaca", "Hispania", "Málaga, España", -4.42, 36.71),
    ("Abdera", "Hispania", "Adra, España", -3.02, 36.74), ("Cartago Nova", "Hispania", "Cartagena, España", -0.99, 37.59),
    ("Sagunto", "Hispania", "Sagunto, España", -0.21, 39.64), ("Tarraco", "Hispania", "Tarragona, España", 1.24, 41.10),
    ("Emporion", "Hispania", "Empúries, España", 3.12, 42.14), ("Ebusus", "islas Baleares", "Ibiza, España", 1.45, 38.90),
    ("Palma", "islas Baleares", "Palma, España", 2.63, 39.55),
    ("Narbo", "Galia", "Narbona, Francia", 3.10, 43.10), ("Massalia", "Galia", "Marsella, Francia", 5.34, 43.30),
    ("Antípolis", "Galia", "Antibes, Francia", 7.13, 43.58), ("Aleria", "Córcega", "Aléria, Francia", 9.55, 42.10),
    ("Olbia", "Cerdeña", "Olbia, Italia", 9.55, 40.92), ("Caralis", "Cerdeña", "Cagliari, Italia", 9.11, 39.20),
    ("Genua", "Italia", "Génova, Italia", 8.92, 44.40), ("Pisae", "Italia", "Pisa, Italia", 10.28, 43.68),
    ("Ostia", "Italia", "Ostia, Italia", 12.27, 41.75), ("Puteoli", "Italia", "Pozzuoli, Italia", 14.12, 40.82),
    ("Tarento", "Italia", "Tarento, Italia", 17.19, 40.46), ("Brundisium", "Italia", "Brindisi, Italia", 17.97, 40.65),
    ("Ancona", "Italia", "Ancona, Italia", 13.51, 43.62), ("Rávena", "Italia", "Rávena, Italia", 12.28, 44.42),
    ("Aquilea", "Italia", "Aquilea, Italia", 13.40, 45.63),
    ("Panormo", "Sicilia", "Palermo, Italia", 13.37, 38.13), ("Lilibeo", "Sicilia", "Marsala, Italia", 12.43, 37.80),
    ("Messana", "Sicilia", "Mesina, Italia", 15.57, 38.20), ("Siracusa", "Sicilia", "Siracusa, Italia", 15.29, 37.06),
    ("Melita", "isla de Malta", "Malta", 14.52, 35.90),
    ("Iader", "Iliria", "Zadar, Croacia", 15.22, 44.12), ("Salona", "Iliria", "Solin, Croacia", 16.45, 43.52),
    ("Epidauro", "Iliria", "Cavtat, Croacia", 18.21, 42.58), ("Dirraquio", "Iliria", "Durrës, Albania", 19.45, 41.31),
    ("Corcira", "Grecia", "Corfú, Grecia", 19.93, 39.62), ("Patras", "Grecia", "Patras, Grecia", 21.73, 38.25),
    ("Gitión", "Grecia", "Gitión, Grecia", 22.57, 36.76), ("El Pireo", "Grecia", "El Pireo, Grecia", 23.63, 37.94),
    ("Tesalónica", "Macedonia", "Salónica, Grecia", 22.92, 40.63), ("Cidonia", "Creta", "La Canea, Grecia", 24.02, 35.52),
    ("Mitilene", "isla de Lesbos", "Mitilene, Grecia", 26.56, 39.10), ("Rodas", "isla de Rodas", "Rodas, Grecia", 28.23, 36.44),
    ("Bizancio", "Tracia", "Estambul, Turquía", 28.98, 41.01), ("Éfeso", "Asia Menor", "Selçuk, Turquía", 27.26, 37.94),
    ("Halicarnaso", "Asia Menor", "Bodrum, Turquía", 27.42, 37.03), ("Atalea", "Asia Menor", "Antalya, Turquía", 30.70, 36.88),
    ("Side", "Asia Menor", "Side, Turquía", 31.38, 36.77), ("Tarso", "Asia Menor", "Tarso, Turquía", 34.85, 36.72),
    ("Pafos", "Chipre", "Pafos, Chipre", 32.41, 34.75), ("Salamina", "Chipre", "Famagusta, Chipre", 33.92, 35.18),
    ("Seleucia Pieria", "Siria", "Samandağ, Turquía", 35.92, 36.12), ("Laodicea", "Siria", "Latakia, Siria", 35.77, 35.52),
    ("Berito", "Fenicia", "Beirut, Líbano", 35.52, 33.91), ("Sidón", "Fenicia", "Sidón, Líbano", 35.36, 33.56),
    ("Tiro", "Fenicia", "Tiro, Líbano", 35.19, 33.27), ("Ptolemaida", "Fenicia", "Acre, Israel", 35.06, 32.92),
    ("Jope", "Judea", "Jaffa, Israel", 34.75, 32.05), ("Pelusio", "Egipto", "Tell el-Farama, Egipto", 32.56, 31.05),
    ("Alejandría", "Egipto", "Alejandría, Egipto", 29.88, 31.21), ("Paretonio", "Egipto", "Marsa Matruh, Egipto", 27.24, 31.36),
    ("Apolonia", "Cirenaica", "Susa, Libia", 21.97, 32.91), ("Berenice", "Cirenaica", "Bengasi, Libia", 20.05, 32.11),
    ("Leptis Magna", "África", "Khoms, Libia", 14.30, 32.64), ("Oea", "África", "Trípoli, Libia", 13.19, 32.91),
    ("Tacapas", "África", "Gabès, Túnez", 10.12, 33.89), ("Hadrumeto", "África", "Susa, Túnez", 10.65, 35.83),
    ("Útica", "África", "cerca de Bizerta, Túnez", 10.20, 37.08),
    ("Hipona", "Numidia", "Annaba, Argelia", 7.77, 36.90), ("Icosium", "Mauritania", "Argel, Argelia", 3.06, 36.77),
    ("Iol", "Mauritania", "Cherchell, Argelia", 2.19, 36.62), ("Rusadir", "Mauritania", "Melilla, España", -2.93, 35.29),
]
# Estrechos demasiado angostos para el barco del juego: se ensanchan
ESTRECHOS = [
    [(26.05, 40.0), (26.2, 40.04), (26.37, 40.13), (26.4, 40.2), (26.6, 40.32), (26.75, 40.42), (27.0, 40.5)],
    [(28.97, 40.93), (29.0, 41.02), (29.06, 41.1), (29.09, 41.18), (29.15, 41.28)],
    [(15.58, 37.95), (15.61, 38.15), (15.64, 38.25), (15.72, 38.33)],
]
ANCHO = .08          # mitad del ancho de esos estrechos
FINO = (-10, 30, 45, 60)  # zona con costa detallada (Mercator, múltiplos de LADO): Mediterráneo y mar Negro
Q = 250              # unidades enteras por grado
LADO, BORDE = 5, 5   # losas de 5 grados, con un traslape de 5 unidades para que no se vean uniones
RADIO = .028         # radio del barco; igual que en index.html

merc = lambda lat: math.degrees(math.asinh(math.tan(math.radians(lat))))
lat_de = lambda y: np.degrees(np.arctan(np.sinh(np.radians(y))))
aqui = Path(__file__).resolve().parent.parent

crudo = [shape(f["geometry"]) for f in json.load(open(sys.argv[1]))["features"]]
tierra = unary_union([shapely.make_valid(g) for g in crudo]).intersection(box(-180, -80, 180, 83.6))
tierra = shapely.transform(tierra, lambda a: np.column_stack(
    [a[:, 0], np.degrees(np.arcsinh(np.tan(np.radians(a[:, 1]))))]))
for e in ESTRECHOS:
    tierra = tierra.difference(LineString([(x, merc(y)) for x, y in e]).buffer(ANCHO))


def partes(g):
    return [p for p in getattr(g, "geoms", [g]) if p.geom_type == "Polygon"]


def limpiar(g, tol, area):
    ps = [p for p in partes(g) if p.area >= area]
    return shapely.make_valid(unary_union(ps).simplify(tol))


fina = limpiar(tierra.intersection(box(*FINO).buffer(1)), .01, .002)
gruesa = limpiar(tierra, .04, .03)
losas, puntos = {}, 0
for zona, detalle in ((fina, True), (gruesa, False)):
    shapely.prepare(zona)
    x0, y0, x1, y1 = zona.bounds
    for i in range(math.floor(x0 / LADO), math.ceil(x1 / LADO)):
        for j in range(math.floor(y0 / LADO), math.ceil(y1 / LADO)):
            if detalle != (FINO[0] <= i * LADO < FINO[2] and FINO[1] <= j * LADO < FINO[3]):
                continue
            m = BORDE / Q
            for p in partes(zona.intersection(box(i * LADO - m, j * LADO - m, (i + 1) * LADO + m, (j + 1) * LADO + m))):
                for r in [p.exterior, *p.interiors]:
                    c = np.rint(np.array(r.coords)[:-1] * Q).astype(int)
                    c = c[np.any(c != np.roll(c, 1, axis=0), axis=1)]
                    if len(c) < 3:
                        continue
                    puntos += len(c)
                    d = np.vstack([c[:1], np.diff(c, axis=0)])
                    losas.setdefault(f"{i},{j}", []).append(" ".join(map(str, d.ravel())))
(aqui / "mapa.js").write_text(
    "// Generado por herramientas/generar.py. Costas: Natural Earth, dominio público.\n"
    f"const MAPA={json.dumps(dict(q=Q, lado=LADO, borde=BORDE, losas=losas), separators=(',', ':'))};\n")
print(len(losas), "losas,", puntos, "puntos")

# Mar navegable: a más de un radio de la costa y conectado con el resto del Mediterráneo
zona = box(-9, merc(30), 37, merc(46))
mar = zona.difference(fina.buffer(RADIO * 1.15))
mar = max(partes(mar), key=lambda p: p.area)
puestos = []
for n, region, hoy, lon, lat in PUERTOS:
    c = Point(lon, merc(lat))
    a = nearest_points(mar, c)[0]
    if a.distance(c) > .12:
        print("lejos de la costa navegable:", n, round(a.distance(c), 3))
    puestos.append((n, region, hoy, round(a.x, 3), round(a.y, 3)))

# Distancias por mar entre puertos, en km, sobre una cuadrícula con ocho direcciones
P = .025
xs, ys = np.arange(-9, 37, P), np.arange(merc(30), merc(46), P)
shapely.prepare(mar)
X, Y = np.meshgrid(xs, ys)
libre = shapely.contains_xy(mar, X, Y)
idn = np.arange(X.size).reshape(X.shape)
km = 111.32 * np.cos(np.radians(lat_de(Y)))
A, B, L = [], [], []
for dx, dy in ((1, 0), (0, 1), (1, 1), (-1, 1)):
    s = (slice(0, X.shape[0] - dy), slice(max(0, -dx), X.shape[1] - max(0, dx)))
    t = (slice(dy, X.shape[0]), slice(max(0, dx), X.shape[1] - max(0, -dx)))
    ok = libre[s] & libre[t]
    A.append(idn[s][ok]); B.append(idn[t][ok]); L.append((km[s] * P * math.hypot(dx, dy))[ok])
G = coo_matrix((np.concatenate(L), (np.concatenate(A), np.concatenate(B))), (X.size, X.size)).tocsr()
_, grupo = connected_components(G, directed=False)
lib = np.flatnonzero(grupo == np.bincount(grupo).argmax())  # solo aguas conectadas entre sí
nodo = [lib[np.argmin((X.flat[lib] - x) ** 2 + (Y.flat[lib] - y) ** 2)] for *_, x, y in puestos]
for p, k in zip(puestos, nodo):
    if math.hypot(X.flat[k] - p[3], Y.flat[k] - p[4]) > .06:
        print("aislado del resto del mar:", p[0])
D = dijkstra(G, directed=False, indices=nodo)[:, nodo]
dist = [[int(round(v)) for v in f] for f in D]
filas = ",\n".join("  " + json.dumps(dict(n=n, region=r, hoy=h, x=x, y=y), ensure_ascii=False)
                   for n, r, h, x, y in puestos)
(aqui / "puertos.js").write_text(
    "// Generado por herramientas/generar.py; los puertos se editan allá.\n"
    f"const PUERTOS=[\n{filas}\n];\n// Kilómetros por mar entre cada par de puertos, en el mismo orden\n"
    f"const DISTANCIAS={json.dumps(dist, separators=(',', ':'))};\n")
print(len(puestos), "puertos; tramo más largo al vecino más cercano:",
      max(sorted(f)[1] for f in dist), "km; mayor distancia:", max(map(max, dist)), "km")
