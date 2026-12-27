# grannomis

Juegos para tablet que se abren en el navegador, sin instalar nada.

| Carpeta | Qué es | Estado |
| --- | --- | --- |
| [`ordenar-inclinando`](ordenar-inclinando/) | Se lanza una bola con un resorte, como en un flíper, y se inclina la tablet para tocar números de menor a mayor | Prueba de control |

## Cómo está organizado

- Cada juego vive en su propia carpeta, con un `index.html` que funciona solo.
- `index.html`, en la raíz, es la página de inicio. Al agregar un juego, se suma ahí su enlace.
- `manifest.webmanifest` e `iconos/` permiten dejar la página como ícono en la pantalla de inicio.
- Las preferencias, como la velocidad, se guardan solo en el navegador de cada aparato.

El repositorio es público: no debe contener nombres, fotos ni datos personales.
