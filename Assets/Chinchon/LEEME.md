# Chinchón 3D: mesa para 4 jugadores y baraja española

Todo es original (modelado y dibujado desde cero), así que no hay licencias de terceros.

## Contenido
| Carpeta | Qué hay |
|---|---|
| `Models/` | `Mesa.fbx` (1,10 × 1,10 m, tapete a 0,76 m), `Silla.fbx`, `Carta.fbx` (62 × 96 mm, 3 materiales: frente, reverso y canto) |
| `Textures/Cartas/` | 48 cartas (`oros_01` … `bastos_12`; 10 = sota, 11 = caballo, 12 = rey), `comodin_1/2` y `reverso` |
| `Textures/Entorno/` | `Madera`, `Tapete`, `Tela` (tileables) |
| `Scripts/` | `Carta`, `Baraja`, `BarajaEspanolaData`, `RepartoDemo` |
| `Scripts/Editor/` | Menú **Chinchón** y los ajustes de importación |
| `Generadores~/` | Scripts de Python/Blender que generan todo (Unity ignora esta carpeta) |

Los cortes del marco de cada carta indican el palo, como en la baraja tradicional: oros 0, copas 1, espadas 2, bastos 3.

## Pasos en Unity
1. Abre el proyecto y espera a que importe.
2. Menú **Chinchón → 1. Crear materiales y prefabs**: crea `Materials/`, `Prefabs/` (Mesa, Silla, Carta) y `Data/BarajaEspanola.asset`.
3. Menú **Chinchón → 2. Crear escena de la mesa**: crea `Scenes/Mesa.unity` con la mesa, las 4 sillas, el mazo, el descarte y la cámara del jugador 0.
4. Dale a **Play**: se baraja y se reparten 7 cartas a cada jugador, y una va al descarte. Pulsa **R** para repartir de nuevo.

## Convenciones
- Carta: +Y es la cara y +Z la parte de arriba del dibujo. `Carta.Voltear()` la gira.
- Cada `Jugador N` tiene su eje Z mirando al centro de la mesa.
- `Baraja.usar48Cartas` elige entre 40 cartas (sin 8 ni 9) y 48; `comodines` va de 0 a 2.
