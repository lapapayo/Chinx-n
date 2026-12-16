using UnityEngine;

namespace Chinchon
{
    /// <summary>Texturas de la baraja española: 12 cartas por palo, 2 comodines y el reverso.</summary>
    [CreateAssetMenu(fileName = "BarajaEspanola", menuName = "Chinchón/Datos de baraja")]
    public class BarajaEspanolaData : ScriptableObject
    {
        public Texture2D[] oros = new Texture2D[12];
        public Texture2D[] copas = new Texture2D[12];
        public Texture2D[] espadas = new Texture2D[12];
        public Texture2D[] bastos = new Texture2D[12];
        public Texture2D[] comodines = new Texture2D[2];
        public Texture2D reverso;

        /// <param name="numero">1..12 (10 = sota, 11 = caballo, 12 = rey). Para comodines, 1..2.</param>
        public Texture2D Cara(Palo palo, int numero)
        {
            Texture2D[] lista = palo switch
            {
                Palo.Oros => oros,
                Palo.Copas => copas,
                Palo.Espadas => espadas,
                Palo.Bastos => bastos,
                _ => comodines,
            };
            int i = numero - 1;
            return lista != null && i >= 0 && i < lista.Length ? lista[i] : null;
        }
    }
}
