using System.Collections;
using System.Collections.Generic;
using UnityEngine;
#if ENABLE_INPUT_SYSTEM
using UnityEngine.InputSystem;
#endif

namespace Chinchon
{
    /// <summary>
    /// Demo: baraja y reparte 7 cartas a cada uno de los 4 jugadores (como en el chinchón)
    /// y deja una carta boca arriba en el descarte. Pulsa R para repartir de nuevo.
    /// </summary>
    public class RepartoDemo : MonoBehaviour
    {
        public Baraja baraja;
        [Tooltip("Puntos de cada jugador sobre la mesa. Su eje Z (forward) apunta al centro de la mesa.")]
        public Transform[] jugadores = new Transform[4];
        public Transform descarte;
        [Tooltip("Índice del jugador humano: sus cartas se ven boca arriba.")]
        public int jugadorLocal = 0;
        public int cartasPorJugador = 7;
        public float separacion = 0.045f;
        public float pausa = 0.06f;

        readonly List<Carta>[] manos = { new(), new(), new(), new() };

        void Start() => StartCoroutine(Repartir());

        void Update()
        {
#if ENABLE_INPUT_SYSTEM
            if (Keyboard.current != null && Keyboard.current.rKey.wasPressedThisFrame)
            {
                StopAllCoroutines();
                StartCoroutine(Repartir());
            }
#endif
        }

        [ContextMenu("Repartir de nuevo")]
        public void RepartirDeNuevo()
        {
            StopAllCoroutines();
            StartCoroutine(Repartir());
        }

        IEnumerator Repartir()
        {
            foreach (var m in manos) m.Clear();
            baraja.Crear();
            baraja.Barajar();
            yield return new WaitForSeconds(0.4f);

            for (int ronda = 0; ronda < cartasPorJugador; ronda++)
            {
                for (int j = 0; j < jugadores.Length; j++)
                {
                    var c = baraja.Robar();
                    if (c == null) yield break;
                    manos[j].Add(c);
                    Colocar(j, c, manos[j].Count - 1, cartasPorJugador);
                    yield return new WaitForSeconds(pausa);
                }
            }

            var primera = baraja.Robar();
            if (primera != null && descarte != null)
                primera.MoverA(descarte.position + Vector3.up * Carta.Grosor, descarte.rotation, 0.4f);
        }

        void Colocar(int jugador, Carta c, int indice, int total)
        {
            Transform t = jugadores[jugador];
            if (t == null) return;
            float x = (indice - (total - 1) * 0.5f) * separacion;
            Vector3 pos = t.position + t.right * x + Vector3.up * (Carta.Grosor * (indice + 1));
            // Arriba del dibujo hacia el centro de la mesa; boca arriba solo para el jugador local.
            Quaternion rot = t.rotation;
            if (jugador != jugadorLocal) rot *= Quaternion.Euler(0f, 0f, 180f);
            c.MoverA(pos, rot);
        }
    }
}
