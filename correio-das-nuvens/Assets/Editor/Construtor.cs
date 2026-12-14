using System.IO;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using UnityEditor.SceneManagement;
using UnityEngine;

// Importa a arte, monta a cena única e compila
public class Importador : AssetPostprocessor
{
    void OnPreprocessTexture()
    {
        if (!assetPath.StartsWith("Assets/Resources/Art/")) return;
        string n = Path.GetFileNameWithoutExtension(assetPath);
        TextureImporter t = (TextureImporter)assetImporter;
        t.textureType = TextureImporterType.Sprite;
        t.spriteImportMode = SpriteImportMode.Single;
        t.filterMode = FilterMode.Point;
        t.textureCompression = TextureImporterCompression.Uncompressed;
        t.mipmapEnabled = false;
        t.alphaIsTransparency = true;
        t.wrapMode = TextureWrapMode.Clamp;
        t.npotScale = TextureImporterNPOTScale.None;
        t.spritePixelsPerUnit = 16;

        TextureImporterSettings s = new TextureImporterSettings();
        t.ReadTextureSettings(s);
        s.spriteMeshType = SpriteMeshType.FullRect;
        s.spriteAlignment = (int)SpriteAlignment.Custom;
        Vector2 pivo = new Vector2(0.5f, 0.5f);
        // quem pisa no chão tem o pivô nos pés
        // b_ e n_ são as variações de tema das fases 2 e 3
        string base_ = n.StartsWith("b_") || n.StartsWith("n_") ? n.Substring(2) : n;
        foreach (string p in new[] { "hero_", "helicep_", "menina_", "sapo_", "robot", "check", "goal_", "sign", "spring_", "hazard_", "deco_", "slug_", "plant", "raio_aviso_" })
            if (base_.StartsWith(p)) pivo = new Vector2(0.5f, 0f);
        if (base_.StartsWith("under_") || base_.StartsWith("plat_") || base_.StartsWith("galho_")) pivo = new Vector2(0.5f, 1f);
        s.spritePivot = pivo;
        if (n == "ui_panel" || n.StartsWith("ui_button")) s.spriteBorder = new Vector4(7, 7, 7, 7);
        t.SetTextureSettings(s);
        if (n == "ui_panel" || n.StartsWith("ui_button")) t.spritePixelsPerUnit = 33;
    }
}

public static class Construtor
{
    const string Cena = "Assets/Jogo.unity";

    public static void Montar()
    {
        AssetDatabase.ImportAsset("Assets/Resources", ImportAssetOptions.ForceUpdate | ImportAssetOptions.ImportRecursive);
        var cena = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        new GameObject("Jogo").AddComponent<Jogo>();
        EditorSceneManager.SaveScene(cena, Cena);
        EditorBuildSettings.scenes = new[] { new EditorBuildSettingsScene(Cena, true) };
        PlayerSettings.companyName = "UniFECAF";
        PlayerSettings.productName = "Correio das Nuvens";
        PlayerSettings.defaultScreenWidth = 1280;
        PlayerSettings.defaultScreenHeight = 720;
        PlayerSettings.fullScreenMode = FullScreenMode.Windowed;
        PlayerSettings.resizableWindow = true;
        PlayerSettings.runInBackground = true;
        Texture2D ic = AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Resources/Art/icon.png");
        PlayerSettings.SetIcons(NamedBuildTarget.Unknown, new[] { ic }, IconKind.Application);
        AssetDatabase.SaveAssets();
    }

    public static void Linux() { Compilar("Build/Linux/CorreioDasNuvens.x86_64"); }
    public static void Testes() { Compilar("Build/QA/CorreioQA.x86_64", "QA"); }

    public static void Windows() { Compilar("Build/Windows/CorreioDasNuvens.exe", BuildTarget.StandaloneWindows64); }

    static void Compilar(string saida, params string[] defines) { Compilar(saida, BuildTarget.StandaloneLinux64, defines); }

    static void Compilar(string saida, BuildTarget alvo, params string[] defines)
    {
        Montar();
        BuildReport r = BuildPipeline.BuildPlayer(new BuildPlayerOptions
        {
            scenes = new[] { Cena },
            locationPathName = saida,
            target = alvo,
            extraScriptingDefines = defines
        });
        Debug.Log("BUILD " + r.summary.result + " " + saida);
        if (r.summary.result != BuildResult.Succeeded) EditorApplication.Exit(1);
    }
}
