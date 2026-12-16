using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace Chinchon.EditorTools
{
    /// <summary>
    /// Menú "Chinchón": crea materiales URP, prefabs (Mesa, Silla, Carta), los datos de la baraja
    /// y una escena con la mesa para 4 jugadores lista para darle a Play.
    /// </summary>
    public static class ChinchonSetup
    {
        const string Root = "Assets/Chinchon";
        const string Models = Root + "/Models";
        const string Tex = Root + "/Textures";
        const string Mats = Root + "/Materials";
        const string Prefabs = Root + "/Prefabs";
        const string Data = Root + "/Data";
        const string Scenes = Root + "/Scenes";

        public const float AlturaTapete = 0.76f;   // altura de la superficie de juego (m)
        const float LadoMesa = 1.10f;
        const float DistanciaSilla = 0.78f;
        const float DistanciaMano = 0.38f;

        static readonly string[] PalosArchivo = { "oros", "copas", "espadas", "bastos" };

        // ------------------------------------------------------------------ menú
        [MenuItem("Chinchón/1. Crear materiales y prefabs", priority = 1)]
        public static void CrearAssets()
        {
            AssetDatabase.Refresh();
            CrearCarpeta(Mats); CrearCarpeta(Prefabs); CrearCarpeta(Data); CrearCarpeta(Scenes);

            var mats = new Dictionary<string, Material>
            {
                ["Madera"] = CrearMaterial("Madera", Tex + "/Entorno/Madera.png", 0.35f),
                ["Tapete"] = CrearMaterial("Tapete", Tex + "/Entorno/Tapete.png", 0.05f),
                ["Tela"] = CrearMaterial("Tela", Tex + "/Entorno/Tela.png", 0.1f),
                ["CartaFrente"] = CrearMaterial("CartaFrente", Tex + "/Cartas/oros_01.png", 0.25f),
                ["CartaReverso"] = CrearMaterial("CartaReverso", Tex + "/Cartas/reverso.png", 0.25f),
                ["CartaCanto"] = CrearMaterial("CartaCanto", null, 0.2f, new Color(0.95f, 0.93f, 0.88f)),
            };
            CrearMaterial("Suelo", null, 0.2f, new Color(0.33f, 0.25f, 0.2f));

            CrearPrefabMesa(mats);
            CrearPrefabSilla(mats);
            CrearPrefabCarta(mats);
            CrearDatosBaraja();

            AssetDatabase.SaveAssets();
            Debug.Log("[Chinchón] Materiales, prefabs y datos de la baraja creados en " + Root);
        }

        [MenuItem("Chinchón/2. Crear escena de la mesa", priority = 2)]
        public static void CrearEscena()
        {
            if (AssetDatabase.LoadAssetAtPath<GameObject>(Prefabs + "/Carta.prefab") == null)
                CrearAssets();
            if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;

            var escena = EditorSceneManager.NewScene(NewSceneSetup.DefaultGameObjects, NewSceneMode.Single);

            // suelo
            var suelo = GameObject.CreatePrimitive(PrimitiveType.Plane);
            suelo.name = "Suelo";
            suelo.GetComponent<Renderer>().sharedMaterial = AssetDatabase.LoadAssetAtPath<Material>(Mats + "/Suelo.mat");

            // mesa
            var mesa = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(Prefabs + "/Mesa.prefab"));
            mesa.transform.position = Vector3.zero;

            // sillas y puntos de cada jugador (0 = sur/cámara, sentido antihorario visto desde arriba)
            var prefabSilla = AssetDatabase.LoadAssetAtPath<GameObject>(Prefabs + "/Silla.prefab");
            var jugadores = new Transform[4];
            var puntos = new GameObject("Jugadores").transform;
            Vector3[] dirs = { Vector3.back, Vector3.right, Vector3.forward, Vector3.left };
            for (int i = 0; i < 4; i++)
            {
                var rotHaciaCentro = Quaternion.LookRotation(-dirs[i], Vector3.up);
                var silla = (GameObject)PrefabUtility.InstantiatePrefab(prefabSilla);
                silla.name = $"Silla {i}";
                silla.transform.SetPositionAndRotation(dirs[i] * DistanciaSilla, rotHaciaCentro);

                var p = new GameObject($"Jugador {i}").transform;
                p.SetParent(puntos);
                p.SetPositionAndRotation(dirs[i] * DistanciaMano + Vector3.up * AlturaTapete, rotHaciaCentro);
                jugadores[i] = p;
            }

            var mazo = new GameObject("Mazo").transform;
            mazo.position = new Vector3(-0.06f, AlturaTapete, 0f);
            var descarte = new GameObject("Descarte").transform;
            descarte.position = new Vector3(0.06f, AlturaTapete, 0f);

            // lógica de la demo
            var partida = new GameObject("Partida");
            var baraja = partida.AddComponent<Baraja>();
            baraja.datos = AssetDatabase.LoadAssetAtPath<BarajaEspanolaData>(Data + "/BarajaEspanola.asset");
            baraja.prefabCarta = AssetDatabase.LoadAssetAtPath<GameObject>(Prefabs + "/Carta.prefab").GetComponent<Carta>();
            baraja.mazo = mazo;
            var demo = partida.AddComponent<RepartoDemo>();
            demo.baraja = baraja;
            demo.jugadores = jugadores;
            demo.descarte = descarte;

            // cámara en la silla del jugador 0 y luz
            var cam = Camera.main;
            if (cam != null)
            {
                cam.transform.position = new Vector3(0f, 1.22f, -0.86f);
                cam.transform.LookAt(new Vector3(0f, AlturaTapete, -0.08f));
                cam.fieldOfView = 55f;
                cam.nearClipPlane = 0.01f;
            }
            var luz = Object.FindFirstObjectByType<Light>();
            if (luz != null) luz.transform.rotation = Quaternion.Euler(55f, -30f, 0f);

            string ruta = Scenes + "/Mesa.unity";
            EditorSceneManager.SaveScene(escena, ruta);
            var lista = EditorBuildSettings.scenes.ToList();
            if (lista.All(s => s.path != ruta))
            {
                lista.Insert(0, new EditorBuildSettingsScene(ruta, true));
                EditorBuildSettings.scenes = lista.ToArray();
            }
            Debug.Log("[Chinchón] Escena creada: " + ruta + ". Dale a Play para ver el reparto (R = repartir otra vez).");
        }

        // ------------------------------------------------------------------ prefabs
        static void CrearPrefabMesa(Dictionary<string, Material> mats)
        {
            var go = InstanciarModelo("Mesa", "Mesa", mats, LadoMesa);
            if (go == null) return;
            var col = go.AddComponent<BoxCollider>();
            col.center = new Vector3(0f, AlturaTapete - 0.02f, 0f);
            col.size = new Vector3(LadoMesa, 0.04f, LadoMesa);
            GuardarPrefab(go, "Mesa");
        }

        static void CrearPrefabSilla(Dictionary<string, Material> mats)
        {
            var go = InstanciarModelo("Silla", "Silla", mats, 0.44f);
            if (go == null) return;
            // El respaldo está detrás: giramos el modelo para que el frente de la silla mire a +Z.
            var modelo = go.transform.GetChild(0);
            Vector3 frente = FrenteSilla(go);
            float ang = Vector3.SignedAngle(frente, Vector3.forward, Vector3.up);
            modelo.localRotation = Quaternion.AngleAxis(Mathf.Round(ang / 90f) * 90f, Vector3.up) * modelo.localRotation;
            GuardarPrefab(go, "Silla");
        }

        static void CrearPrefabCarta(Dictionary<string, Material> mats)
        {
            var go = InstanciarModelo("Carta", "Carta", mats, Carta.Ancho);
            if (go == null) return;
            var modelo = go.transform.GetChild(0);
            var mr = go.GetComponentInChildren<MeshRenderer>();
            var mf = mr.GetComponent<MeshFilter>();
            int iFrente = System.Array.FindIndex(mr.sharedMaterials, m => m == mats["CartaFrente"]);
            if (iFrente < 0) { Debug.LogError("[Chinchón] Carta.fbx no tiene el material CartaFrente."); iFrente = 0; }

            // Orientamos el modelo para que en la raíz: +Y = cara, +Z = arriba del dibujo.
            if (OrientacionCarta(mf, iFrente, out Vector3 normal, out Vector3 arriba))
                modelo.localRotation = Quaternion.Inverse(Quaternion.LookRotation(arriba, normal)) * modelo.localRotation;

            var col = go.AddComponent<BoxCollider>();
            col.size = new Vector3(Carta.Ancho, 0.002f, Carta.Largo);
            var carta = go.AddComponent<Carta>();
            carta.ConfigurarRender(mr, iFrente);
            GuardarPrefab(go, "Carta");
        }

        static void CrearDatosBaraja()
        {
            string ruta = Data + "/BarajaEspanola.asset";
            var datos = AssetDatabase.LoadAssetAtPath<BarajaEspanolaData>(ruta);
            if (datos == null)
            {
                datos = ScriptableObject.CreateInstance<BarajaEspanolaData>();
                AssetDatabase.CreateAsset(datos, ruta);
            }
            Texture2D T(string n) => AssetDatabase.LoadAssetAtPath<Texture2D>($"{Tex}/Cartas/{n}.png");
            Texture2D[] DelPalo(string p) => Enumerable.Range(1, 12).Select(n => T($"{p}_{n:00}")).ToArray();
            datos.oros = DelPalo(PalosArchivo[0]);
            datos.copas = DelPalo(PalosArchivo[1]);
            datos.espadas = DelPalo(PalosArchivo[2]);
            datos.bastos = DelPalo(PalosArchivo[3]);
            datos.comodines = new[] { T("comodin_1"), T("comodin_2") };
            datos.reverso = T("reverso");
            EditorUtility.SetDirty(datos);
        }

        // ------------------------------------------------------------------ utilidades
        /// <summary>Crea una raíz vacía con el modelo FBX como hijo y le pone nuestros materiales.</summary>
        static GameObject InstanciarModelo(string archivo, string nombre, Dictionary<string, Material> mats, float anchoEsperado)
        {
            var modeloAsset = AssetDatabase.LoadAssetAtPath<GameObject>($"{Models}/{archivo}.fbx");
            if (modeloAsset == null)
            {
                Debug.LogError($"[Chinchón] No encuentro {Models}/{archivo}.fbx");
                return null;
            }
            var raiz = new GameObject(nombre);
            var modelo = Object.Instantiate(modeloAsset, raiz.transform);
            modelo.name = archivo + "_Modelo";
            modelo.transform.localPosition = Vector3.zero;

            foreach (var r in modelo.GetComponentsInChildren<Renderer>())
            {
                var sm = r.sharedMaterials;
                for (int i = 0; i < sm.Length; i++)
                {
                    string clave = sm[i] ? sm[i].name.Replace(" (Instance)", "") : "";
                    if (mats.TryGetValue(clave, out var m)) sm[i] = m;
                }
                r.sharedMaterials = sm;
            }

            // Red de seguridad por si el FBX entra con otra escala (cm vs m).
            var b = Limites(raiz);
            float ancho = Mathf.Max(b.size.x, b.size.z);
            if (ancho > 0f)
            {
                float f = anchoEsperado / ancho;
                if (f > 5f || f < 0.2f)
                {
                    float potencia = Mathf.Pow(10f, Mathf.Round(Mathf.Log10(f)));
                    modelo.transform.localScale *= potencia;
                    Debug.LogWarning($"[Chinchón] {archivo}.fbx venía con otra escala; corregida x{potencia}.");
                }
            }
            return raiz;
        }

        static void GuardarPrefab(GameObject go, string nombre)
        {
            PrefabUtility.SaveAsPrefabAsset(go, $"{Prefabs}/{nombre}.prefab");
            Object.DestroyImmediate(go);
        }

        static Material CrearMaterial(string nombre, string rutaTextura, float suavidad, Color? color = null)
        {
            string ruta = $"{Mats}/{nombre}.mat";
            var shader = Shader.Find("Universal Render Pipeline/Lit") ?? Shader.Find("Standard");
            var mat = AssetDatabase.LoadAssetAtPath<Material>(ruta);
            if (mat == null)
            {
                mat = new Material(shader);
                AssetDatabase.CreateAsset(mat, ruta);
            }
            else mat.shader = shader;

            var tex = rutaTextura != null ? AssetDatabase.LoadAssetAtPath<Texture2D>(rutaTextura) : null;
            if (tex != null)
            {
                if (mat.HasProperty("_BaseMap")) mat.SetTexture("_BaseMap", tex);
                if (mat.HasProperty("_MainTex")) mat.SetTexture("_MainTex", tex);
            }
            Color c = color ?? Color.white;
            if (mat.HasProperty("_BaseColor")) mat.SetColor("_BaseColor", c);
            if (mat.HasProperty("_Color")) mat.SetColor("_Color", c);
            if (mat.HasProperty("_Smoothness")) mat.SetFloat("_Smoothness", suavidad);
            if (mat.HasProperty("_Glossiness")) mat.SetFloat("_Glossiness", suavidad);
            EditorUtility.SetDirty(mat);
            return mat;
        }

        static Bounds Limites(GameObject go)
        {
            var rs = go.GetComponentsInChildren<Renderer>();
            if (rs.Length == 0) return new Bounds(go.transform.position, Vector3.zero);
            var b = rs[0].bounds;
            foreach (var r in rs) b.Encapsulate(r.bounds);
            return b;
        }

        /// <summary>Normal de la cara y dirección "arriba" del dibujo, en el espacio de la raíz del prefab.</summary>
        static bool OrientacionCarta(MeshFilter mf, int subFrente, out Vector3 normal, out Vector3 arriba)
        {
            normal = Vector3.up; arriba = Vector3.forward;
            var mesh = mf.sharedMesh;
            if (mesh == null || !mesh.isReadable || subFrente >= mesh.subMeshCount)
            {
                Debug.LogWarning("[Chinchón] No pude leer la malla de la carta; se asume +Y cara / +Z arriba.");
                return false;
            }
            var v = mesh.vertices; var uv = mesh.uv; var nor = mesh.normals; var tris = mesh.GetTriangles(subFrente);
            Vector3 n = Vector3.zero, alto = Vector3.zero, bajo = Vector3.zero;
            int nAlto = 0, nBajo = 0;
            if (nor != null && nor.Length == v.Length)
            {
                foreach (int i in tris) n += nor[i];
            }
            else
            {
                // En Unity la cara visible tiene los triángulos en sentido horario: normal = Cross(b - a, c - a).
                for (int i = 0; i < tris.Length; i += 3)
                {
                    Vector3 a = v[tris[i]], b = v[tris[i + 1]], c = v[tris[i + 2]];
                    n += Vector3.Cross(b - a, c - a);
                }
            }
            foreach (int i in tris.Distinct())
            {
                if (uv[i].y > 0.9f) { alto += v[i]; nAlto++; }
                else if (uv[i].y < 0.1f) { bajo += v[i]; nBajo++; }
            }
            if (nAlto == 0 || nBajo == 0 || n == Vector3.zero) return false;
            normal = mf.transform.TransformDirection(n).normalized;
            arriba = mf.transform.TransformDirection(alto / nAlto - bajo / nBajo);
            arriba = Vector3.ProjectOnPlane(arriba, normal).normalized;
            normal = Redondear(normal); arriba = Redondear(arriba);
            return true;
        }

        static Vector3 FrenteSilla(GameObject silla)
        {
            var mf = silla.GetComponentInChildren<MeshFilter>();
            var b = Limites(silla);
            if (mf == null || mf.sharedMesh == null || !mf.sharedMesh.isReadable) return Vector3.forward;
            Vector3 suma = Vector3.zero; int cuenta = 0;
            foreach (var lv in mf.sharedMesh.vertices)
            {
                var w = mf.transform.TransformPoint(lv);
                if (w.y > b.max.y - b.size.y * 0.1f) { suma += w; cuenta++; }
            }
            if (cuenta == 0) return Vector3.forward;
            Vector3 respaldo = suma / cuenta - b.center;
            respaldo.y = 0f;
            return respaldo.sqrMagnitude < 1e-6f ? Vector3.forward : -respaldo.normalized;
        }

        static Vector3 Redondear(Vector3 d)
        {
            Vector3 a = new(Mathf.Abs(d.x), Mathf.Abs(d.y), Mathf.Abs(d.z));
            if (a.x >= a.y && a.x >= a.z) return new Vector3(Mathf.Sign(d.x), 0, 0);
            if (a.y >= a.z) return new Vector3(0, Mathf.Sign(d.y), 0);
            return new Vector3(0, 0, Mathf.Sign(d.z));
        }

        static void CrearCarpeta(string ruta)
        {
            if (AssetDatabase.IsValidFolder(ruta)) return;
            string padre = Path.GetDirectoryName(ruta).Replace('\\', '/');
            CrearCarpeta(padre);
            AssetDatabase.CreateFolder(padre, Path.GetFileName(ruta));
        }
    }
}
