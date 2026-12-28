# Lo tuyo es mío

- `dist/` es el juego listo para subir a una web con https (GitHub Pages, por ejemplo). Funciona sin conexión después de abrirlo una vez.
- `src/` es el código, `tools/models.py` crea los modelos en Blender y `tools/textures.py`, las texturas.
- Recompilar: `npm install && node build.mjs`
- Pruebas automáticas: `tools/play.cjs`, `a.cjs`, `b.cjs`, `c.cjs`, `d.cjs`

## Instalar en el iPad
1. Sube el contenido de `dist/` a una web con https.
2. Abre la dirección en Safari y espera a ver el título.
3. Compartir > Añadir a pantalla de inicio.
4. Abre el icono una vez con Internet. Después ya funciona en modo avión.

## Teclado
WASD mover, Mayús correr, Espacio saltar, E acción o bajar de la chata, C despacio, ratón cámara, H bocina, Esc pausa.

Three.js (MIT), Rapier (Apache 2.0), letras Jersey 15 y Figtree (OFL).

## Personajes en pixel art
- El cuerpo, la ropa y el pelo se modelan en Blender con los programas de `blender/` y se rehacen con `bash tools/mod.sh cuerpo ropa cosas perro`.
- `src/pixel.js` dibuja a cada personaje en una grilla chica: pocos tonos por color, contorno de un píxel y la cara puesta píxel por píxel.
- Muestras: `personajes.png`, `caras.png` y `movimiento.mp4`.
- La forma base del cuerpo sale de los recursos CC0 de MakeHuman.

## Isla grande, casa, montaña y Silas

- `src/obra.js`: piezas de construcción (madera, piedra, hierro), apoyo estructural, derrumbes, pozos y trampas, y el camino que elige quien quiere entrar a robar.
- `src/vecino.js`: Silas. Rutina, memoria, mentiras, robos, conversaciones.
- `src/mina.js`: la mina por fuera y por dentro.
- `src/world.js`: isla de 1000 m con camino a la mina, sendero a la cima y terreno que se puede cavar (`hundir`).
- Pruebas nuevas: `tools/par.sh e1 mapa vista silas cima`, `e2 panel casa piedra hierro`, `e3 robo abierta pozo red miente dormir conocer`, `e4 subir chata tirolesa picar altos noche cofre`, `e6 vieja dedo cama caer`.
- Las partidas de la isla chica se conservan. Solo se reinician los lugares.

## Naufragio, pueblo y pelea

- `src/escenas.js`: la llegada en balsa y la pelea junto al fuego. Se pueden saltar.
- `src/pueblo.js`: los otros nueve, con sus diálogos y su rutina, primero en el pueblo y después cada uno en su zona.
- `S.intro` y `S.reparto` en la partida guardada dicen si ya se vio el naufragio y si ya fue la pelea.
- Pruebas: `tools/par.sh p1 naufragio pueblo pelea zonas noche`, `tools/par.sh p2 saltar vieja2 costo1 costo10`, `tools/viejas.sh a b c d play r t1 u`.

## Versión final

- `src/vidas.js`: qué quiere, guarda y siente cada vecino, y cómo termina su historia.
- `src/pueblo.js` y `src/vecino.js`: los nueve roban de noche (uno por noche, con un día de descanso después de cada golpe), caen en trampas, se hieren, pueden morir, recuerdan y refuerzan su campamento.
- `src/barco.js`: grada, casco en tres etapas, diez piezas y botadura. `src/cosas.js`: sus modelos, las ruinas y los cactus.
- `src/clima.js`, `src/fauna.js`, `src/volcan.js`: clima, animales y volcán.
- `src/escenas.js`: la salida en barco. Seis finales: `diez`, `casi`, `pareja`, `solo`, `rey`, `quedas`.
- Pruebas: `tools/par.sh f1 fauna bichos clima zonas campo trato noches muerte barco final:diez` y `tools/par.sh f2 guardar alta alta2 manejo`, de a cuatro.
- Pantallas, armas y partida entera: `tools/par.sh g1 ipad acostado parado tablet`, `tools/par.sh g2 armas mano lanza arco`, `g2 lanzah segura perro revisar`, `g2 traer` y `node tools/g3.cjs` (sigue los objetivos hasta zarpar).
