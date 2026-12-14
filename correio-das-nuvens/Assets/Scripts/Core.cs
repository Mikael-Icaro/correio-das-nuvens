using System.Collections.Generic;
using UnityEngine;

// Recursos, entrada, estado da partida e som
public static class Res
{
    static Dictionary<string, Sprite> sprites;

    public static Sprite S(string nome)
    {
        if (sprites == null)
        {
            sprites = new Dictionary<string, Sprite>();
            foreach (Sprite s in Resources.LoadAll<Sprite>("Art")) sprites[s.name] = s;
        }
        sprites.TryGetValue(nome, out Sprite r);
        if (r == null) Debug.LogWarning("Sprite ausente: " + nome);
        return r;
    }

    // prefixo_0, prefixo_1 e assim por diante
    public static Sprite[] Frames(string prefixo, int n)
    {
        Sprite[] f = new Sprite[n];
        for (int i = 0; i < n; i++) f[i] = S(prefixo + "_" + i);
        return f;
    }

    public static Font Fonte
    {
        get { return Resources.Load<Font>("Fonts/texto"); }
    }
}

public static class Ctl
{
    // entrada simulada, usada só pela build de testes
    public static bool simulada;
    public static float simX, simY;
    public static bool simPulo, simCorre;
    static bool simPuloAntes;
    static int simQuadro = -1;
    static bool simPuloAgora;

    static bool K(KeyCode a, KeyCode b) { return Input.GetKey(a) || Input.GetKey(b); }

    public static float X
    {
        get
        {
            if (simulada) return simX;
            return (K(KeyCode.RightArrow, KeyCode.D) ? 1f : 0f) - (K(KeyCode.LeftArrow, KeyCode.A) ? 1f : 0f);
        }
    }

    public static float Y
    {
        get
        {
            if (simulada) return simY;
            return (K(KeyCode.UpArrow, KeyCode.W) ? 1f : 0f) - (K(KeyCode.DownArrow, KeyCode.S) ? 1f : 0f);
        }
    }

    public static bool PuloApertado
    {
        get
        {
            if (!simulada) return Input.GetKeyDown(KeyCode.Space) || Input.GetKeyDown(KeyCode.Z);
            if (simQuadro != Time.frameCount)
            {
                simQuadro = Time.frameCount;
                simPuloAgora = simPulo && !simPuloAntes;
                simPuloAntes = simPulo;
            }
            return simPuloAgora;
        }
    }

    public static bool PuloSeguro { get { return simulada ? simPulo : Input.GetKey(KeyCode.Space) || Input.GetKey(KeyCode.Z); } }
    public static bool Corre { get { return simulada ? simCorre : K(KeyCode.LeftShift, KeyCode.RightShift) || Input.GetKey(KeyCode.X); } }
    public static bool Pausa { get { return Input.GetKeyDown(KeyCode.Escape) || Input.GetKeyDown(KeyCode.P); } }
    public static bool Mudo { get { return Input.GetKeyDown(KeyCode.N); } }
    public static bool Cima { get { return Input.GetKeyDown(KeyCode.UpArrow) || Input.GetKeyDown(KeyCode.W); } }
    public static bool Baixo { get { return Input.GetKeyDown(KeyCode.DownArrow) || Input.GetKeyDown(KeyCode.S); } }
    public static bool Confirma { get { return Input.GetKeyDown(KeyCode.Return) || Input.GetKeyDown(KeyCode.KeypadEnter) || Input.GetKeyDown(KeyCode.Space); } }
}

// cartas além da meta aparecem como extra: "8 / 8 +1", nunca "9 / 8"
public static class Contagem
{
    public static string Cartas()
    {
        int extra = Sessao.cartas - Sessao.cartasMeta;
        return extra > 0 ? Sessao.cartasMeta + " / " + Sessao.cartasMeta + " +" + extra : Sessao.cartas + " / " + Sessao.cartasMeta;
    }
}

public static class Sessao
{
    public const int VidasMax = 5;
    public static int pontos, vidas, cartas, cartasTotal, cartasMeta, moedas;
    public static bool chapeuHelice;
    public static float lentoAte, tempo;
    // somas da aventura inteira e o estado de quando a fase atual começou
    public static int cartasSoma, cartasMetaSoma;
    public static float tempoSoma;
    static int pontosInicio, vidasInicio, moedasInicio, somaInicio, metaInicio;
    static float tempoSomaInicio;

    // fator de velocidade dos obstáculos (relógio)
    public static float Ritmo { get { return Time.time < lentoAte ? 0.4f : 1f; } }

    public static int Recorde { get { return PlayerPrefs.GetInt("recorde", 0); } }

    public static void Nova()
    {
        pontos = 0; vidas = 3; cartas = 0; moedas = 0; tempo = 0f;
        chapeuHelice = false; lentoAte = 0f;
        cartasSoma = cartasMetaSoma = 0; tempoSoma = 0f;
    }

    public static void GuardarInicio()
    {
        pontosInicio = pontos; vidasInicio = vidas; moedasInicio = moedas;
        somaInicio = cartasSoma; metaInicio = cartasMetaSoma; tempoSomaInicio = tempoSoma;
    }

    // recomeçar a fase: pontos e somas voltam ao que eram na entrada dela
    public static void VoltarInicio()
    {
        pontos = pontosInicio; vidas = vidasInicio; moedas = moedasInicio;
        cartasSoma = somaInicio; cartasMetaSoma = metaInicio; tempoSoma = tempoSomaInicio;
    }

    public static void SalvarRecorde()
    {
        if (pontos <= Recorde) return;
        PlayerPrefs.SetInt("recorde", pontos);
        PlayerPrefs.Save();
    }
}

public class Som : MonoBehaviour
{
    static Som i;
    AudioSource fx, musica, vento, fundo;
    readonly Dictionary<string, AudioClip> clips = new Dictionary<string, AudioClip>();
    public static bool mudo;
    static bool forcarMudo;

    static Som I
    {
        get
        {
            if (i == null)
            {
                GameObject go = new GameObject("Som");
                DontDestroyOnLoad(go);
                i = go.AddComponent<Som>();
                i.fx = go.AddComponent<AudioSource>();
                i.musica = go.AddComponent<AudioSource>();
                i.musica.loop = true;
                i.musica.volume = 0.55f;
                i.fundo = go.AddComponent<AudioSource>();
                i.fundo.loop = true;
                i.fundo.volume = 0.35f;
                foreach (AudioClip c in Resources.LoadAll<AudioClip>("Audio")) i.clips[c.name] = c;
            }
            return i;
        }
    }

    public static void Iniciar()
    {
        forcarMudo = System.Array.IndexOf(System.Environment.GetCommandLineArgs(), "-mudo") >= 0;
        mudo = PlayerPrefs.GetInt("mudo", 0) == 1;
        Aplicar();
    }

    static void Aplicar() { AudioListener.volume = mudo || forcarMudo ? 0f : 1f; }

    public static void AlternarMudo()
    {
        mudo = !mudo;
        PlayerPrefs.SetInt("mudo", mudo ? 1 : 0);
        PlayerPrefs.Save();
        Aplicar();
    }

    public static void Toca(string nome, float volume = 1f)
    {
        if (I.clips.TryGetValue(nome, out AudioClip c)) I.fx.PlayOneShot(c, volume);
    }

    public static void Musica(string nome)
    {
        if (!I.clips.TryGetValue(nome, out AudioClip c)) return;
        if (I.musica.clip == c && I.musica.isPlaying) return;
        I.musica.clip = c;
        I.musica.Play();
    }

    public static void ParaMusica() { I.musica.Stop(); }

    // som de ambiente em volta contínua (chuva); nome vazio desliga
    public static void Ambiente(string nome)
    {
        if (nome == null || !I.clips.TryGetValue(nome, out AudioClip c)) { I.fundo.Stop(); I.fundo.clip = null; return; }
        if (I.fundo.clip == c && I.fundo.isPlaying) return;
        I.fundo.clip = c;
        I.fundo.Play();
    }
}
