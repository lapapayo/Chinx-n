using UnityEditor;

namespace Chinchon.EditorTools
{
    /// <summary>
    /// Ajustes de importación para los assets de Assets/Chinchon. Solo se aplican la primera vez
    /// que se importa cada archivo (sin .meta), así que puedes cambiarlos luego en el Inspector.
    /// </summary>
    public class ChinchonImportSettings : AssetPostprocessor
    {
        const string Root = "Assets/Chinchon/";

        void OnPreprocessModel()
        {
            if (!assetPath.StartsWith(Root) || !assetImporter.importSettingsMissing) return;
            var mi = (ModelImporter)assetImporter;
            mi.globalScale = 1f;
            mi.useFileScale = true;
            mi.bakeAxisConversion = false;
            mi.importCameras = false;
            mi.importLights = false;
            mi.importAnimation = false;
            mi.animationType = ModelImporterAnimationType.None;
            mi.materialImportMode = ModelImporterMaterialImportMode.ImportViaMaterialDescription;
            // La carta es diminuta: la dejamos legible para que el setup detecte su orientación.
            mi.isReadable = assetPath.EndsWith("Carta.fbx") || assetPath.EndsWith("Silla.fbx");
        }

        void OnPreprocessTexture()
        {
            if (!assetPath.StartsWith(Root) || !assetImporter.importSettingsMissing) return;
            var ti = (TextureImporter)assetImporter;
            ti.textureType = TextureImporterType.Default;
            ti.sRGBTexture = true;
            ti.mipmapEnabled = true;
            ti.anisoLevel = 8;
            if (assetPath.Contains("/Cartas/"))
            {
                ti.wrapMode = UnityEngine.TextureWrapMode.Clamp;
                ti.alphaSource = TextureImporterAlphaSource.None;
                ti.maxTextureSize = 1024;
            }
            else
            {
                ti.wrapMode = UnityEngine.TextureWrapMode.Repeat;
                ti.maxTextureSize = 1024;
            }
        }
    }
}
