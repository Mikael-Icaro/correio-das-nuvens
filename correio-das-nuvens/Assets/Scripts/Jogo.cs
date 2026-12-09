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

    public void Comecar()
    {
        Limpar();
        Sessao.Nova();
        Mundo.Criar(raiz, "fase1");
        hud = Hud.Criar(raiz);
        emFase = true;
        Som.Musica("music_level");
        hud.Aviso("Praça das Nuvens: recolha " + Sessao.cartasMeta + " cartas", 4f);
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
        MenuLista.Criar(telaPausa, 40f, ("Continuar", () => Pausar(false)), ("Recomeçar fase", Comecar), ("Menu principal", MostrarMenu));
    }

    public void Vitoria(Vector3 posto)
    {
        acabou = true;
        Som.ParaMusica();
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
        int bonusTempo = Mathf.Max(0, 240 - tempo) * 5, bonusVida = Sessao.vidas * 200;
        Sessao.pontos += bonusTempo + bonusVida;
        Sessao.SalvarRecorde();
        Fim("Entrega concluída!",
            "Cartas: " + Sessao.cartas + " / " + Sessao.cartasMeta + "\nMoedas: " + Sessao.moedas +
            "\nTempo: " + (tempo / 60) + ":" + (tempo % 60).ToString("00") + "  (bônus " + bonusTempo + ")" +
            "\nVidas restantes: " + Sessao.vidas + "  (bônus " + bonusVida + ")\n\nTotal: " + Sessao.pontos);
    }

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
            "\nPontos: " + Sessao.pontos, -120f, 540f);
    }

    // a derrota tem menos texto: painel 40 px mais baixo, com o conteúdo 20 px abaixo do topo antigo
    void Fim(string titulo, string corpo, float botoes = -140f, float altura = 580f)
    {
        Transform t = UI.Tela(raiz, "fim", 25);
        UI.Veu(t, new Color(0.17f, 0.14f, 0.31f, 0.5f));
        UnityEngine.UI.Image c = UI.Imagem(t, "ui_panel", UI.Meio, Vector2.zero, new Vector2(640f, altura));
        float dy = (altura - 580f) / 2f;
        UI.Texto(c.transform, titulo, 44, UI.Laranja, UI.Meio, new Vector2(0f, 225f + dy), new Vector2(600f, 60f));
        UI.Texto(c.transform, corpo, 25, UI.Tinta, UI.Meio, new Vector2(0f, 55f + dy), new Vector2(580f, 260f));
        MenuLista.Criar(t, botoes, ("Jogar de novo", Comecar), ("Menu principal", MostrarMenu));
    }
}

public class Flutua : MonoBehaviour
{
    Vector3 o;
    void Start() { o = transform.position; }
    void Update() { transform.position = o + new Vector3(0f, Mathf.Sin(Time.time * 1.4f) * 0.06f, 0f); }
}
