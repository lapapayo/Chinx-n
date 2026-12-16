using System.Collections;
using UnityEngine;

namespace Chinchon
{
    public enum Palo { Oros, Copas, Espadas, Bastos, Comodin }

    /// <summary>
    /// Una carta 3D de la baraja española. Ejes locales de la carta:
    /// +Y = cara (frente), +Z = parte de arriba del dibujo.
    /// La cara se pinta con un MaterialPropertyBlock, así todas las cartas comparten material.
    /// </summary>
    [DisallowMultipleComponent]
    public class Carta : MonoBehaviour
    {
        public const float Ancho = 0.062f;
        public const float Largo = 0.0961f;
        public const float Grosor = 0.0004f;

        [SerializeField] Palo palo;
        [SerializeField] int numero;
        [SerializeField] Renderer rend;
        [SerializeField] int indiceMaterialFrente;

        static readonly int BaseMapId = Shader.PropertyToID("_BaseMap");
        static readonly int MainTexId = Shader.PropertyToID("_MainTex");
        MaterialPropertyBlock mpb;
        Coroutine movimiento;

        public Palo Palo => palo;
        public int Numero => numero;
        public bool EsComodin => palo == Palo.Comodin;
        public bool BocaArriba => Vector3.Dot(transform.up, Vector3.up) > 0f;

        /// <summary>Lo llama el script de editor al crear el prefab.</summary>
        public void ConfigurarRender(Renderer r, int indiceFrente)
        {
            rend = r;
            indiceMaterialFrente = indiceFrente;
        }

        public void Configurar(Palo p, int n, Texture cara)
        {
            palo = p;
            numero = n;
            name = EsComodin ? $"Comodín {n}" : $"{n} de {p}";
            PonerCara(cara);
        }

        public void PonerCara(Texture cara)
        {
            if (rend == null) rend = GetComponentInChildren<Renderer>();
            if (rend == null || cara == null) return;
            mpb ??= new MaterialPropertyBlock();
            rend.GetPropertyBlock(mpb, indiceMaterialFrente);
            mpb.SetTexture(BaseMapId, cara);
            mpb.SetTexture(MainTexId, cara);
            rend.SetPropertyBlock(mpb, indiceMaterialFrente);
        }

        /// <summary>Mueve la carta con un pequeño arco y la deja en la rotación indicada.</summary>
        public void MoverA(Vector3 destino, Quaternion rotacion, float duracion = 0.35f, float altura = 0.08f)
        {
            if (movimiento != null) StopCoroutine(movimiento);
            movimiento = StartCoroutine(Mover(destino, rotacion, duracion, altura));
        }

        IEnumerator Mover(Vector3 destino, Quaternion rotacion, float duracion, float altura)
        {
            Vector3 p0 = transform.position;
            Quaternion r0 = transform.rotation;
            for (float t = 0f; t < 1f; t += Time.deltaTime / Mathf.Max(0.01f, duracion))
            {
                float e = Mathf.SmoothStep(0f, 1f, t);
                transform.SetPositionAndRotation(
                    Vector3.Lerp(p0, destino, e) + Vector3.up * (Mathf.Sin(e * Mathf.PI) * altura),
                    Quaternion.Slerp(r0, rotacion, e));
                yield return null;
            }
            transform.SetPositionAndRotation(destino, rotacion);
            movimiento = null;
        }

        /// <summary>Da la vuelta a la carta sobre su eje largo.</summary>
        public void Voltear(float duracion = 0.3f)
        {
            MoverA(transform.position, transform.rotation * Quaternion.Euler(0f, 0f, 180f), duracion, 0.05f);
        }
    }
}
