# grannomis

Juegos para tablet que se abren en el navegador, sin instalar nada.

| Carpeta | Qué es | Estado |
| --- | --- | --- |
| [`ordenar-inclinando`](ordenar-inclinando/) | Se lanza una bola con un resorte, como en un flíper, y se inclina la tablet para tocar números de menor a mayor | Prueba de control |
| [`el-navegante`](el-navegante/) | Se inclina la tablet para llevar un barco de un puerto a otro del Mediterráneo, en tiempos de Julio César | Primera versión, con reglas provisionales |

## Cómo está organizado

- Cada juego vive en su propia carpeta, con un `index.html` que funciona solo.
- `index.html`, en la raíz, es la página de inicio. Al agregar un juego, se suma ahí su enlace.
- `manifest.webmanifest` e `iconos/` permiten dejar la página como ícono en la pantalla de inicio.
- En `el-navegante`, las reglas (alcance, puertos cerrados, zoom) son constantes al inicio de `index.html`. `mapa.js` y `puertos.js` los genera `herramientas/generar.py`; el mapa incluye todo el mundo, aunque por ahora solo hay puertos en el Mediterráneo. Costas de [Natural Earth](https://www.naturalearthdata.com/), de dominio público.
- Las preferencias, como la velocidad, se guardan solo en el navegador de cada aparato.

El repositorio es público: no debe contener nombres, fotos ni datos personales.
