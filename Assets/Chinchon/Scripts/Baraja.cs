using System.Collections.Generic;
using UnityEngine;

namespace Chinchon
{
    /// <summary>Crea, baraja y reparte la baraja española como objetos 3D sobre la mesa.</summary>
    public class Baraja : MonoBehaviour
    {
        public BarajaEspanolaData datos;
        public Carta prefabCarta;
        public Transform mazo;

        [Tooltip("40 cartas (sin 8 ni 9) o 48 cartas")]
        public bool usar48Cartas = false;
        [Range(0, 2)] public int comodines = 2;

        readonly List<Carta> cartas = new();
        public IReadOnlyList<Carta> Cartas => cartas;
        public int Restantes => cartas.Count;

        public void Crear()
        {
            Limpiar();
            Palo[] palos = { Palo.Oros, Palo.Copas, Palo.Espadas, Palo.Bastos };
            foreach (var palo in palos)
            {
                for (int n = 1; n <= 12; n++)
                {
                    if (!usar48Cartas && (n == 8 || n == 9)) continue;
                    cartas.Add(Instanciar(palo, n));
                }
            }
            for (int c = 1; c <= comodines; c++) cartas.Add(Instanciar(Palo.Comodin, c));
            Apilar();
        }

        Carta Instanciar(Palo palo, int n)
        {
            var carta = Instantiate(prefabCarta, mazo ? mazo : transform);
            carta.Configurar(palo, n, datos ? datos.Cara(palo, n) : null);
            return carta;
        }

        public void Barajar()
        {
            for (int i = cartas.Count - 1; i > 0; i--)
            {
                int j = Random.Range(0, i + 1);
                (cartas[i], cartas[j]) = (cartas[j], cartas[i]);
            }
            Apilar();
        }

        /// <summary>Coloca el mazo boca abajo; la carta [Count-1] queda arriba.</summary>
        public void Apilar()
        {
            Transform t = mazo ? mazo : transform;
            for (int i = 0; i < cartas.Count; i++)
            {
                var c = cartas[i];
                c.transform.SetPositionAndRotation(
                    t.position + Vector3.up * (Carta.Grosor * 0.5f + i * Carta.Grosor * 1.05f),
                    t.rotation * Quaternion.Euler(0f, Random.Range(-1.5f, 1.5f), 180f));
            }
        }

        public Carta Robar()
        {
            if (cartas.Count == 0) return null;
            var c = cartas[^1];
            cartas.RemoveAt(cartas.Count - 1);
            return c;
        }

        public void Limpiar()
        {
            foreach (var c in cartas)
                if (c) Destroy(c.gameObject);
            cartas.Clear();
        }
    }
}
