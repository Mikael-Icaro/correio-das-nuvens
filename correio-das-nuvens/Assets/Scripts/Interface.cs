using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

// Peças de interface montadas por código: cartões de envelope, botões e textos
public static class UI
{
    public static readonly Color Tinta = new Color32(43, 35, 80, 255);
    public static readonly Color Laranja = new Color32(255, 122, 61, 255);
    public static readonly Color Azul = new Color32(47, 120, 208, 255);
    public static readonly Vector2 Meio = new Vector2(0.5f, 0.5f);

    public static Transform Tela(Transform pai, string nome, int ordem)
    {
        GameObject go = new GameObject(nome);
        go.transform.SetParent(pai, false);
        Canvas c = go.AddComponent<Canvas>();
        c.renderMode = RenderMode.ScreenSpaceOverlay;
        c.sortingOrder = ordem;
        CanvasScaler s = go.AddComponent<CanvasScaler>();
        s.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
        s.referenceResolution = new Vector2(1280, 720);
        s.matchWidthOrHeight = 0.5f;
        go.AddComponent<GraphicRaycaster>();
        return go.transform;
    }

    public static Image Imagem(Transform pai, string sprite, Vector2 ancora, Vector2 pos, Vector2 tam)
    {
        GameObject go = new GameObject(sprite ?? "caixa", typeof(RectTransform));
        RectTransform r = go.GetComponent<RectTransform>();
        r.SetParent(pai, false);
        r.anchorMin = r.anchorMax = r.pivot = ancora;
        r.anchoredPosition = pos;
        r.sizeDelta = tam;
        Image i = go.AddComponent<Image>();
        if (sprite != null)
        {
            i.sprite = Res.S(sprite);
            if (i.sprite != null && i.sprite.border != Vector4.zero) i.type = Image.Type.Sliced;
        }
        i.raycastTarget = false;
        return i;
    }

    public static Image Veu(Transform pai, Color cor)
    {
        Image i = Imagem(pai, null, Meio, Vector2.zero, new Vector2(4000, 3000));
        i.color = cor;
        return i;
    }

    public static Text Texto(Transform pai, string texto, int tam, Color cor, Vector2 ancora, Vector2 pos, Vector2 caixa,
        TextAnchor alinhamento = TextAnchor.MiddleCenter, bool contorno = false)
    {
        GameObject go = new GameObject("texto", typeof(RectTransform));
        RectTransform r = go.GetComponent<RectTransform>();
        r.SetParent(pai, false);
        r.anchorMin = r.anchorMax = r.pivot = ancora;
        r.anchoredPosition = pos;
        r.sizeDelta = caixa;
        Text t = go.AddComponent<Text>();
        t.font = Res.Fonte;
        t.fontSize = tam;
        t.color = cor;
        t.text = texto;
        t.alignment = alinhamento;
        t.horizontalOverflow = HorizontalWrapMode.Wrap;
        t.verticalOverflow = VerticalWrapMode.Overflow;
        t.lineSpacing = 1.15f;
        t.raycastTarget = false;
        if (contorno)
        {
            Outline o = go.AddComponent<Outline>();
            o.effectColor = Tinta;
            o.effectDistance = new Vector2(2f, -2f);
            Shadow s = go.AddComponent<Shadow>();
            s.effectColor = Tinta;
            s.effectDistance = new Vector2(0f, -3f);
        }
        return t;
    }
}

// lista de botões usada por teclado e mouse
public class MenuLista : MonoBehaviour
{
    readonly List<Image> botoes = new List<Image>();
    readonly List<Action> acoes = new List<Action>();
    int sel;
    float liberaEm;

    public static MenuLista Criar(Transform pai, float y, params (string, Action)[] opcoes)
    {
        GameObject go = new GameObject("menu", typeof(RectTransform));
        RectTransform r = go.GetComponent<RectTransform>();
        r.SetParent(pai, false);
        r.sizeDelta = Vector2.zero;
        MenuLista m = go.AddComponent<MenuLista>();
        for (int i = 0; i < opcoes.Length; i++)
        {
            int n = i;
            Image img = UI.Imagem(r, "ui_button", UI.Meio, new Vector2(0f, y - i * 66f), new Vector2(330f, 60f));
            img.raycastTarget = true;
            UI.Texto(img.transform, opcoes[i].Item1, 28, UI.Tinta, UI.Meio, new Vector2(0f, 2f), new Vector2(320f, 50f));
            m.botoes.Add(img);
            m.acoes.Add(opcoes[i].Item2);
            EventTrigger t = img.gameObject.AddComponent<EventTrigger>();
            EventTrigger.Entry entra = new EventTrigger.Entry { eventID = EventTriggerType.PointerEnter };
            entra.callback.AddListener(_ => m.sel = n);
            EventTrigger.Entry clica = new EventTrigger.Entry { eventID = EventTriggerType.PointerClick };
            clica.callback.AddListener(_ => m.Escolher(n));
            t.triggers.Add(entra);
            t.triggers.Add(clica);
        }
        return m;
    }

    void OnEnable()
    {
        sel = 0;
        liberaEm = Time.unscaledTime + 0.25f;
    }

    void Escolher(int n)
    {
        Som.Toca("click");
        acoes[n]();
    }

    void Update()
    {
        if (Ctl.Cima) { sel = (sel + botoes.Count - 1) % botoes.Count; Som.Toca("click", 0.5f); }
        if (Ctl.Baixo) { sel = (sel + 1) % botoes.Count; Som.Toca("click", 0.5f); }
        for (int i = 0; i < botoes.Count; i++)
        {
            botoes[i].sprite = Res.S(i == sel ? "ui_buttonsel" : "ui_button");
            float k = i == sel ? 1.06f + Mathf.Sin(Time.unscaledTime * 6f) * 0.012f : 1f;
            botoes[i].transform.localScale = new Vector3(k, k, 1f);
        }
        if (Time.unscaledTime > liberaEm && Ctl.Confirma) Escolher(sel);
    }
}

public class Hud : MonoBehaviour
{
    Image[] vidas = new Image[Sessao.VidasMax];
    Image caixaDica, caixaVento, setaVento, painelAviso;
    Text pontos, cartas, fase, dica, aviso, extra, vento;
    float avisoAte;
    Image iconeCarta;
    int cartasAntes;
    float pulsoAte;
    Image clarao;

    // relâmpago: a tela clareia por um instante
    public void Clarao() { if (clarao != null) clarao.color = new Color(0.85f, 0.88f, 1f, 0.28f); }

    public static Hud Criar(Transform pai)
    {
        Hud h = UI.Tela(pai, "HUD", 5).gameObject.AddComponent<Hud>();
        h.Montar();
        return h;
    }

    void Montar()
    {
        Transform t = transform;
        Vector2 se = new Vector2(0f, 1f), sd = new Vector2(1f, 1f), sm = new Vector2(0.5f, 1f), bm = new Vector2(0.5f, 0f);

        clarao = UI.Veu(t, new Color(1f, 1f, 1f, 0f));
        Image p1 = UI.Imagem(t, "ui_panel", se, new Vector2(14f, -12f), new Vector2(268f, 108f));
        for (int i = 0; i < vidas.Length; i++)
            vidas[i] = UI.Imagem(p1.transform, "ui_life", se, new Vector2(18f + i * 46f, -12f), new Vector2(44f, 44f));
        pontos = UI.Texto(p1.transform, "", 24, UI.Tinta, se, new Vector2(24f, -60f), new Vector2(230f, 32f), TextAnchor.MiddleLeft);

        Image p2 = UI.Imagem(t, "ui_panel", sd, new Vector2(-14f, -12f), new Vector2(270f, 108f));
        iconeCarta = UI.Imagem(p2.transform, "letter_0", se, new Vector2(10f, -8f), new Vector2(76f, 66f));
        // o pulo do envelope cresce a partir do meio, sem avançar sobre o número
        iconeCarta.rectTransform.pivot = new Vector2(0.5f, 0.5f);
        iconeCarta.rectTransform.anchoredPosition = new Vector2(48f, -41f);
        cartas = UI.Texto(p2.transform, "", 36, UI.Tinta, se, new Vector2(92f, -16f), new Vector2(160f, 46f), TextAnchor.MiddleLeft);
        extra = UI.Texto(p2.transform, "", 19, UI.Azul, se, new Vector2(20f, -70f), new Vector2(240f, 28f), TextAnchor.MiddleLeft);

        fase = UI.Texto(t, "Fase " + Fase.Atual + " · " + Fase.Agora.nome, 26, Color.white, sm, new Vector2(0f, -18f), new Vector2(520f, 36f), TextAnchor.MiddleCenter, true);

        caixaVento = UI.Imagem(t, "ui_buttonsel", sm, new Vector2(0f, -62f), new Vector2(220f, 52f));
        vento = UI.Texto(caixaVento.transform, "VENTO", 28, UI.Tinta, UI.Meio, new Vector2(-24f, 2f), new Vector2(140f, 40f));
        setaVento = UI.Imagem(caixaVento.transform, "ui_arrowright", UI.Meio, new Vector2(66f, 0f), new Vector2(42f, 42f));

        caixaDica = UI.Imagem(t, "ui_panel", bm, new Vector2(0f, 16f), new Vector2(900f, 74f));
        dica = UI.Texto(caixaDica.transform, "", 24, UI.Tinta, UI.Meio, new Vector2(0f, 3f), new Vector2(860f, 60f));
        caixaDica.gameObject.SetActive(false);

        painelAviso = UI.Imagem(t, "ui_button", sm, new Vector2(0f, -124f), new Vector2(740f, 56f));
        aviso = UI.Texto(painelAviso.transform, "", 24, UI.Tinta, UI.Meio, new Vector2(0f, 2f), new Vector2(710f, 44f));
        painelAviso.gameObject.SetActive(false);
    }

    public void Dica(string s)
    {
        if (caixaDica == null) return;
        dica.text = s;
        caixaDica.gameObject.SetActive(s.Length > 0);
    }

    public void Aviso(string s, float seg)
    {
        aviso.text = s;
        avisoAte = Time.time + seg;
        painelAviso.gameObject.SetActive(true);
    }

    void Update()
    {
        if (clarao.color.a > 0f) clarao.color = new Color(clarao.color.r, clarao.color.g, clarao.color.b, Mathf.Max(0f, clarao.color.a - Time.deltaTime * 1.4f));
        for (int i = 0; i < vidas.Length; i++)
        {
            vidas[i].gameObject.SetActive(i < Mathf.Max(3, Sessao.vidas));
            vidas[i].sprite = Res.S(i < Sessao.vidas ? "ui_life" : "ui_lifeempty");
        }
        pontos.text = "Pontos  " + Sessao.pontos.ToString("00000");
        cartas.text = Contagem.Cartas();
        cartas.color = Sessao.cartas >= Sessao.cartasMeta ? new Color32(30, 140, 80, 255) : (Color32)UI.Tinta;
        if (Sessao.cartas != cartasAntes) { cartasAntes = Sessao.cartas; pulsoAte = Time.time + 0.3f; }
        float k = 1f + Mathf.Max(0f, pulsoAte - Time.time) * 0.5f;
        iconeCarta.transform.localScale = new Vector3(k, k, 1f);

        string e = "Moedas " + Sessao.moedas;
        if (Time.time < Sessao.lentoAte) e += "  ·  Relógio " + Mathf.CeilToInt(Sessao.lentoAte - Time.time) + "s";
        else if (Sessao.chapeuHelice) e += "  ·  Protegido";
        extra.text = e;

        Hero h = Hero.I;
        bool v = h != null && h.NoVento;
        caixaVento.gameObject.SetActive(v);
        if (v) setaVento.sprite = Res.S(h.DirVento > 0 ? "ui_arrowright" : "ui_arrowleft");

        if (painelAviso.gameObject.activeSelf && Time.time > avisoAte) painelAviso.gameObject.SetActive(false);
    }
}
