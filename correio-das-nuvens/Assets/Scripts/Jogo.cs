using System.Collections;
using UnityEngine;
using UnityEngine.EventSystems;

// Controla as telas: menu, fase, pausa, vitória e fim de jogo
public class Jogo : MonoBehaviour
{
    public static Jogo I;
    public Hud hud;

    Transform raiz, telaPausa;
    Camera cam;
    bool emFase, pausado, acabou;
    Transform telaMudo;

    void Awake()
    {
        I = this;
        Application.targetFrameRate = 60;
        QualitySettings.vSyncCount = 1;
        Physics2D.gravity = new Vector2(0f, -9.81f);

        GameObject c = new GameObject("Camera");
        c.tag = "MainCamera";
        cam = c.AddComponent<Camera>();
        cam.orthographic = true;
        cam.orthographicSize = 5.625f;
        cam.clearFlags = CameraClearFlags.SolidColor;
        cam.backgroundColor = new Color32(124, 196, 242, 255);
        c.AddComponent<AudioListener>();
        c.AddComponent<Cam>();

        GameObject es = new GameObject("EventSystem");
        es.AddComponent<EventSystem>();
        es.AddComponent<StandaloneInputModule>();

        Som.Iniciar();
        telaMudo = UI.Tela(transform, "mudo", 50);
        UI.Texto(telaMudo, "som desligado (N)", 18, Color.white, new Vector2(1f, 0f), new Vector2(-14f, 8f), new Vector2(260f, 26f), TextAnchor.LowerRight, true);

        MostrarMenu();
#if QA
        gameObject.AddComponent<Robo>();
#endif
    }

    void Update()
    {
        if (Ctl.Mudo) Som.AlternarMudo();
        telaMudo.gameObject.SetActive(Som.mudo);
        if (!emFase || acabou) return;
        Sessao.tempo += Time.deltaTime;
        if (Ctl.Pausa) Pausar(!pausado);
    }

    void Limpar()
    {
        Time.timeScale = 1f;
        StopAllCoroutines();
        if (raiz != null)
        {
            raiz.gameObject.SetActive(false);
            Destroy(raiz.gameObject);
        }
        raiz = new GameObject("tela").transform;
        emFase = pausado = acabou = false;
        cam.GetComponent<Cam>().alvo = null;
    }

    public void MostrarMenu()
    {
        Limpar();
        Som.Ambiente(null);
        Som.Musica("music_menu");
        cam.transform.position = new Vector3(10f, 6f, -10f);
        Mundo.Fundo(raiz, cam.transform);
        Fx.Pai = raiz;

        GameObject n = new GameObject("Nico no menu");
        n.transform.SetParent(raiz, false);
        n.transform.position = new Vector3(3.2f, 2.2f, 0f);
        n.transform.localScale = Vector3.one * 2f;
        SpriteRenderer sr = n.AddComponent<SpriteRenderer>();
        sr.sortingOrder = 5;
        n.AddComponent<Anim>().Tocar(Res.Frames("hero_idle", 4), 3f);
        for (int i = 0; i < 4; i++)
        {
            GameObject b = new GameObject("chao do menu");
            b.transform.SetParent(raiz, false);
            b.transform.position = new Vector3(1.7f + i, 1.7f, 0f);
            b.AddComponent<SpriteRenderer>().sprite = Res.S("tile_" + (i == 0 ? "2" : i == 3 ? "8" : "10") + "_" + (i % 3));
        }
        n.AddComponent<Flutua>();

        Transform t = UI.Tela(raiz, "menu", 10);
        UI.Imagem(t, "ui_logo", UI.Meio, new Vector2(0f, 210f), new Vector2(570f, 198f));
        Transform principal = Grupo(t, "principal"), ajuda = Grupo(t, "ajuda"), creditos = Grupo(t, "creditos");

        MenuLista.Criar(principal, 30f,
            ("Jogar", Comecar),
            ("Como jogar", () => Trocar(principal, ajuda)),
            ("Créditos", () => Trocar(principal, creditos)),
            ("Sair", Application.Quit));
        UI.Texto(principal, "Recorde: " + Sessao.Recorde, 22, Color.white, new Vector2(0f, 0f), new Vector2(20f, 14f),
            new Vector2(300f, 30f), TextAnchor.LowerLeft, true);

        Cartao(ajuda, "Como jogar",
            "Andar: setas ou A / D\nCorrer: Shift ou X\nPular: Espaço ou Z\nSubir e descer cordas: setas ou W / S\n" +
            "Pausa: Esc ou P      Som: N\n\nRecolha as cartas e leve ao posto do correio.\nPule dentro do vento para ganhar impulso.",
            () => Trocar(ajuda, principal));
        Cartao(creditos, "Créditos",
            "Correio das Nuvens\nTrabalho de Game Development · UniFECAF\n\nArte: Sunny Land e Sunny Land Forest, de ansimuz (CC0)\nTrilha e efeitos: gerados por código do projeto\n" +
            "Fonte Comfortaa, de Johan Aakerlund\n(SIL Open Font License)\nFeito com Unity",
            () => Trocar(creditos, principal));
        ajuda.gameObject.SetActive(false);
        creditos.gameObject.SetActive(false);
    }

    static Transform Grupo(Transform pai, string nome)
    {
        RectTransform r = new GameObject(nome, typeof(RectTransform)).GetComponent<RectTransform>();
        r.SetParent(pai, false);
        r.sizeDelta = new Vector2(1280f, 720f);
        return r;
    }

    static void Trocar(Transform de, Transform para)
    {
        de.gameObject.SetActive(false);
        para.gameObject.SetActive(true);
    }

    static void Cartao(Transform t, string titulo, string corpo, System.Action voltar)
    {
        UnityEngine.UI.Image p = UI.Imagem(t, "ui_panel", UI.Meio, new Vector2(0f, -80f), new Vector2(720f, 480f));
        UI.Texto(p.transform, titulo, 40, UI.Laranja, UI.Meio, new Vector2(0f, 190f), new Vector2(600f, 56f));
        UI.Texto(p.transform, corpo, 22, UI.Tinta, UI.Meio, new Vector2(0f, 20f), new Vector2(660f, 280f));
        MenuLista.Criar(t, -260f, ("Voltar", voltar));
    }

    // "-fase 2" na linha de comando faz o Jogar começar direto nessa fase
    static int FaseInicial()
    {
        string[] a = System.Environment.GetCommandLineArgs();
        int i = System.Array.IndexOf(a, "-fase");
        return i >= 0 && i + 1 < a.Length && int.TryParse(a[i + 1], out int n) ? Mathf.Clamp(n, 1, Fase.Todas.Length) : 1;
    }

    public void Comecar() { ComecarNa(FaseInicial()); }

    public void ComecarNa(int fase)
    {
        Sessao.Nova();
        Fase.Atual = fase;
        Sessao.GuardarInicio();
        CarregarFase();
    }

    public void Recomecar()
    {
        Sessao.VoltarInicio();
        CarregarFase();
    }

    void CarregarFase()
    {
        Limpar();
        Sessao.cartas = 0;
        Sessao.tempo = 0f;
        Sessao.lentoAte = 0f;
        Sessao.chapeuHelice = false;
        Fase f = Fase.Agora;
        Mundo.Criar(raiz, f.arquivo);
        hud = Hud.Criar(raiz);
        emFase = true;
        Som.Musica(f.musica);
        Som.Ambiente(f.tema == "n_" ? "rain" : null);
        hud.Aviso(f.nome + ": recolha " + Sessao.cartasMeta + " cartas", 4f);
    }

    // passa de fase: quem chega com poucas vidas entra com três
    public void Proxima()
    {
        Fase.Atual = Mathf.Min(Fase.Atual + 1, Fase.Todas.Length);
        Sessao.vidas = Mathf.Max(Sessao.vidas, 3);
        Sessao.GuardarInicio();
        Apresentar();
    }

    // cartão de passagem entre as fases
    void Apresentar()
    {
        Limpar();
        Fase f = Fase.Agora;
        Som.Ambiente(null);
        Som.Musica("music_menu");
        cam.transform.position = new Vector3(10f, 6f, -10f);
        Mundo.Fundo(raiz, cam.transform, f.tema);
        Fx.Pai = raiz;
        Transform t = UI.Tela(raiz, "passagem", 15);
        UI.Veu(t, new Color(0.17f, 0.14f, 0.31f, 0.35f));
        UnityEngine.UI.Image c = UI.Imagem(t, "ui_panel", UI.Meio, new Vector2(0f, 40f), new Vector2(760f, 380f));
        UI.Texto(c.transform, "Fase " + Fase.Atual + " de " + Fase.Todas.Length, 26, UI.Azul, UI.Meio, new Vector2(0f, 130f), new Vector2(700f, 36f));
        UI.Texto(c.transform, f.nome, 46, UI.Laranja, UI.Meio, new Vector2(0f, 75f), new Vector2(700f, 64f));
        UI.Texto(c.transform, f.apresentacao, 25, UI.Tinta, UI.Meio, new Vector2(0f, -10f), new Vector2(660f, 80f));
        UnityEngine.UI.Image nico = UI.Imagem(c.transform, "hero_idle_0", UI.Meio, new Vector2(0f, -115f), new Vector2(132f, 128f));
        nico.preserveAspect = true;
        UI.Imagem(c.transform, "letter_0", UI.Meio, new Vector2(-190f, -115f), new Vector2(72f, 60f)).preserveAspect = true;
        UI.Imagem(c.transform, "letter_0", UI.Meio, new Vector2(190f, -115f), new Vector2(72f, 60f)).preserveAspect = true;
        MenuLista.Criar(t, -215f, ("Começar", CarregarFase));
    }

    public void Pausar(bool p)
    {
        pausado = p;
        Time.timeScale = p ? 0f : 1f;
        Som.Toca("pause");
        if (telaPausa != null) Destroy(telaPausa.gameObject);
        if (!p) return;
        telaPausa = UI.Tela(raiz, "pausa", 20);
        UI.Veu(telaPausa, new Color(0.17f, 0.14f, 0.31f, 0.55f));
        UnityEngine.UI.Image c = UI.Imagem(telaPausa, "ui_panel", UI.Meio, Vector2.zero, new Vector2(460f, 370f));
        UI.Texto(c.transform, "Pausa", 46, UI.Laranja, UI.Meio, new Vector2(0f, 125f), new Vector2(400f, 60f));
        MenuLista.Criar(telaPausa, 40f, ("Continuar", () => Pausar(false)), ("Recomeçar fase", Recomecar), ("Menu principal", MostrarMenu));
    }

    public void Vitoria(Vector3 posto)
    {
        acabou = true;
        Som.ParaMusica();
        Som.Ambiente(null);
        Som.Toca("win");
        StartCoroutine(Festa(posto));
    }

    IEnumerator Festa(Vector3 posto)
    {
        hud.Dica("");
        int tempo = Mathf.RoundToInt(Sessao.tempo);
        for (int i = 0; i < 6; i++)
        {
            Vector2 p = (Vector2)posto + new Vector2(Random.Range(-3f, 3f), Random.Range(2f, 5f));
            Fx.Estouro(p, i % 2 == 0 ? "fx_paper" : "fx_spark", i % 2 == 0 ? Color.white : new Color(1f, 0.8f, 0.3f), 16, 6f, 4f);
            Fx.Anel(p, Color.white);
            yield return new WaitForSeconds(0.3f);
        }
        yield return new WaitForSeconds(0.5f);
        int bonusTempo = Mathf.Max(0, Fase.Agora.tempoBonus - tempo) * 5, bonusVida = Sessao.vidas * 200;
        Sessao.pontos += bonusTempo + bonusVida;
        Sessao.cartasSoma += Sessao.cartas;
        Sessao.cartasMetaSoma += Sessao.cartasTotal;
        Sessao.tempoSoma += tempo;
        Sessao.SalvarRecorde();
        if (Fase.Atual == Fase.Todas.Length) { Final(); yield break; }
        Fim("Entrega concluída!",
            "Cartas: " + Sessao.cartas + " / " + Sessao.cartasMeta + "\nMoedas: " + Sessao.moedas +
            "\nTempo: " + Relogio(tempo) + "  (bônus " + bonusTempo + ")" +
            "\nVidas restantes: " + Sessao.vidas + "  (bônus " + bonusVida + ")\n\nTotal: " + Sessao.pontos,
            ("Próxima fase", Proxima));
    }

    static string Relogio(int s) { return (s / 60) + ":" + (s % 60).ToString("00"); }

    public void FimDeJogo()
    {
        acabou = true;
        Som.ParaMusica();
        Som.Toca("gameover");
        Sessao.SalvarRecorde();
        StartCoroutine(Derrota());
    }

    IEnumerator Derrota()
    {
        yield return new WaitForSeconds(1.1f);
        Fim("A entrega falhou", "As cartas voaram de volta para as nuvens.\n\nCartas: " + Sessao.cartas + " / " + Sessao.cartasMeta +
            "\nPontos: " + Sessao.pontos, ("Tentar de novo", TentarDeNovo), -120f, 540f);
    }

    // depois de perder, a fase recomeça com três vidas
    void TentarDeNovo()
    {
        Sessao.VoltarInicio();
        Sessao.vidas = Mathf.Max(Sessao.vidas, 3);
        CarregarFase();
    }

    // a derrota tem menos texto: painel 40 px mais baixo, com o conteúdo 20 px abaixo do topo antigo
    void Fim(string titulo, string corpo, (string, System.Action) seguir, float botoes = -140f, float altura = 580f)
    {
        Transform t = UI.Tela(raiz, "fim", 25);
        UI.Veu(t, new Color(0.17f, 0.14f, 0.31f, 0.5f));
        UnityEngine.UI.Image c = UI.Imagem(t, "ui_panel", UI.Meio, Vector2.zero, new Vector2(640f, altura));
        float dy = (altura - 580f) / 2f;
        UI.Texto(c.transform, titulo, 44, UI.Laranja, UI.Meio, new Vector2(0f, 225f + dy), new Vector2(600f, 60f));
        UI.Texto(c.transform, corpo, 25, UI.Tinta, UI.Meio, new Vector2(0f, 55f + dy), new Vector2(580f, 260f));
        MenuLista.Criar(t, botoes, seguir, ("Menu principal", MostrarMenu));
    }

    // encerramento: a tempestade passa e a praça comemora a última entrega
    void Final()
    {
        Limpar();
        Som.Ambiente(null);
        Som.Musica("music_menu");
        Som.Toca("win");
        cam.transform.position = new Vector3(10f, 6f, -10f);
        Mundo.Fundo(raiz, cam.transform);
        Fx.Pai = raiz;
        for (int x = -1; x <= 21; x++)
        {
            Cena("tile_" + (x == -1 ? 6 : x == 21 ? 12 : 14) + "_" + (x * 7 + 22) % 4, new Vector2(x, 1f), 0);
            Cena("tile_" + (x == -1 ? 3 : x == 21 ? 9 : 11) + "_" + (x * 5 + 11) % 10, new Vector2(x, 0f), 0);
        }
        Cena("deco_house0", new Vector2(1.6f, 1.5f), -2);
        Cena("deco_house1", new Vector2(18.2f, 1.5f), -2);
        Cena("deco_bush", new Vector2(15.4f, 1.5f), -1);
        // os botões ficam no meio: a festa acontece dos dois lados deles
        Animado("menina_parada", 4, 6f, new Vector2(4.5f, 2.5f), 4, false);
        Animado("sapo_parada", 4, 6f, new Vector2(14f, 2.2f), 4, true);
        GameObject nico = Animado("hero_cheer", 2, 4f, new Vector2(5.9f, 1.5f), 5, false);
        nico.transform.localScale = Vector3.one * 2f;
        Animado("letter", 6, 8f, new Vector2(5.2f, 4.4f), 6, false);
        Animado("letter", 6, 8f, new Vector2(13.4f, 3.9f), 6, false);
        Animado("letter", 6, 8f, new Vector2(15f, 3.1f), 6, false);

        Transform t = UI.Tela(raiz, "final", 25);
        UnityEngine.UI.Image c = UI.Imagem(t, "ui_panel", UI.Meio, new Vector2(0f, 130f), new Vector2(760f, 400f));
        UI.Texto(c.transform, "Todas as cartas entregues!", 42, UI.Laranja, UI.Meio, new Vector2(0f, 145f), new Vector2(720f, 60f));
        UI.Texto(c.transform, "A tempestade passou e Nico voltou para a praça.\n\nCartas: " + Sessao.cartasSoma + " / " + Sessao.cartasMetaSoma +
            "     Moedas: " + Sessao.moedas + "\nTempo total: " + Relogio(Mathf.RoundToInt(Sessao.tempoSoma)) +
            "\nPontos: " + Sessao.pontos + "     Recorde: " + Sessao.Recorde + "\n\nObrigado por jogar!",
            24, UI.Tinta, UI.Meio, new Vector2(0f, -25f), new Vector2(700f, 270f));
        MenuLista.Criar(t, -128f, ("Jogar de novo", () => ComecarNa(1)), ("Menu principal", MostrarMenu));
        StartCoroutine(Confete());
    }

    GameObject Cena(string sprite, Vector2 pos, int ordem)
    {
        GameObject go = new GameObject(sprite);
        go.transform.SetParent(raiz, false);
        go.transform.position = pos;
        SpriteRenderer sr = go.AddComponent<SpriteRenderer>();
        sr.sprite = Res.S(sprite);
        sr.sortingOrder = ordem;
        return go;
    }

    GameObject Animado(string prefixo, int n, float fps, Vector2 pos, int ordem, bool virado)
    {
        GameObject go = Cena(prefixo + "_0", pos, ordem);
        go.GetComponent<SpriteRenderer>().flipX = virado;
        go.AddComponent<Anim>().Tocar(Res.Frames(prefixo, n), fps);
        return go;
    }

    IEnumerator Confete()
    {
        while (true)
        {
            Particula p = Particula.Nova(raiz, Random.value < 0.5f ? "fx_paper" : "fx_spark", new Vector2(Random.Range(0f, 20f), 12f),
                Random.value < 0.5f ? Color.white : new Color(1f, 0.8f, 0.3f), 8);
            p.vel = new Vector2(Random.Range(-0.6f, 0.6f), -Random.Range(1.5f, 3f));
            p.vida = 4f;
            p.giro = Random.Range(-180f, 180f);
            yield return new WaitForSeconds(0.12f);
        }
    }
}

public class Flutua : MonoBehaviour
{
    Vector3 o;
    void Start() { o = transform.position; }
    void Update() { transform.position = o + new Vector3(0f, Mathf.Sin(Time.time * 1.4f) * 0.06f, 0f); }
}
