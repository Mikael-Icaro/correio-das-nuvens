using System.Collections.Generic;
using System.Globalization;
using UnityEngine;

// Constrói a fase a partir do arquivo de texto
public class Mundo : MonoBehaviour
{
    public static Mundo I;
    public Vector2 Retorno;
    public int W, H;
    char[,] g;

    string tema = "";

    public static Mundo Criar(Transform raiz, string nome)
    {
        Mundo m = raiz.gameObject.AddComponent<Mundo>();
        I = m;
        m.Montar(Resources.Load<TextAsset>("Levels/" + nome).text);
        return m;
    }

    char Em(int x, int y) { return x < 0 || y < 0 || x >= W || y >= H ? '.' : g[x, y]; }

    void Montar(string texto)
    {
        List<string> linhas = new List<string>(), zonas = new List<string>();
        foreach (string l in texto.Replace("\r", "").Split('\n'))
        {
            if (l.Length == 0) continue;
            if (l[0] == '@') zonas.Add(l);
            else linhas.Add(l);
        }
        H = linhas.Count;
        W = linhas[0].Length;
        g = new char[W, H];
        for (int y = 0; y < H; y++)
            for (int x = 0; x < W; x++)
                g[x, y] = linhas[H - 1 - y][x];

        tema = Fase.Agora.tema;
        Transform fx = Filho("Fx");
        Fx.Pai = fx;
        Sessao.cartasTotal = 0;
        Vector2 inicio = Vector2.one;

        for (int y = 0; y < H; y++)
            for (int x = 0; x < W; x++)
            {
                char c = g[x, y];
                Vector2 centro = new Vector2(x, y);
                Vector2 pe = new Vector2(x, y - 0.5f);
                if (c >= '1' && c <= '9') { CriarAviso(pe, Fase.Agora.dicas[c - '1']); continue; }
                switch (c)
                {
                    case '#': CriarBloco(x, y); break;
                    case '=': CriarToldo(x, y); break;
                    case 'T':
                        Sprite("topo da corda", tema == "b_" ? "b_ropetop" : "ropetop", centro, 1);
                        CriarCorda(x, y);
                        break;
                    case 'H': Sprite("corda", tema == "b_" ? "b_rope" : "rope", centro, 1); CriarCorda(x, y); break;
                    case 'P': inicio = pe + new Vector2(0f, 0.05f); break;
                    case 'm': CriarMorador("menina", pe); break;
                    case 'y': CriarMorador("sapo", pe); break;
                    case 'F':
                        CriarItem(TipoItem.Carta, "letter", 6, centro);
                        ultimoItem.AddComponent<Fujona>();
                        Sessao.cartasTotal++;
                        break;
                    case 'o': CriarItem(TipoItem.Carta, "letter", 6, centro); Sessao.cartasTotal++; break;
                    case 'c': CriarItem(TipoItem.Moeda, "coin", 4, centro); break;
                    case 'U': CriarItem(TipoItem.ChapeuHelice, "helicechao", 4, centro); break;
                    case 'K': CriarItem(TipoItem.Relogio, "clock", 4, centro); break;
                    case '+': CriarItem(TipoItem.Vida, "heal", 4, centro); break;
                    case 'r': CriarInimigo("robot", false, pe); break;
                    case 'B': CriarInimigo("bird", true, centro); break;
                    case 's': CriarInimigo("slug", false, pe); break;
                    case 'n': CriarInimigo("bee", true, centro); break;
                    case 'z': CriarPlanta(pe); break;
                    case 'R': Objeto("raio", pe).AddComponent<Raio>(); break;
                    case 'C':
                        GameObject cp = Sprite("marco", "checkoff_0", pe, 2);
                        cp.AddComponent<Anim>();
                        Gatilho(cp, new Vector2(1f, 3f), new Vector2(0f, 1.5f));
                        cp.AddComponent<Marco>();
                        break;
                    case 'G':
                        GameObject posto = Sprite("posto", "goal_" + tema + "0", pe, tema == "" ? 2 : -2);
                        Gatilho(posto, new Vector2(1.4f, 2.4f), new Vector2(0f, 1.2f));
                        posto.AddComponent<Posto>().aberto = "goal_" + tema + "1";
                        break;
                    case 'S':
                        GameObject mola = Sprite("mola", "spring_0", pe, 5);
                        Gatilho(mola, new Vector2(0.9f, 0.4f), new Vector2(0f, 0.35f));
                        mola.AddComponent<Mola>();
                        break;
                    case '^':
                        GameObject esp = Sprite("espinho", (tema == "b_" ? tema : "") + "hazard_0", pe, 5);
                        Gatilho(esp, new Vector2(0.8f, 0.35f), new Vector2(0f, 0.2f));
                        esp.AddComponent<Espinho>();
                        break;
                    default: Enfeite(c, x, pe); break;
                }
            }

        Colisores();
        if (tema != "") Objeto("clima", Vector2.zero).AddComponent<Clima>().chuva = tema == "n_";
        foreach (string z in zonas) CriarVento(z);

        // paredes invisíveis nas bordas
        for (int i = 0; i < 2; i++)
        {
            GameObject p = new GameObject("parede");
            p.transform.SetParent(transform, false);
            p.transform.position = new Vector2(i == 0 ? -1f : W, H);
            p.AddComponent<BoxCollider2D>().size = new Vector2(1f, H * 4f);
        }

        Retorno = inicio;
        Sessao.cartasMeta = Mathf.Max(1, Sessao.cartasTotal - 3);

        GameObject heroi = Sprite("Nico", "hero_idle_0", inicio, 10);
        heroi.AddComponent<Hero>();

        Cam cam = Cam.I;
        cam.alvo = heroi.transform;
        cam.largura = W;
        cam.altura = H;
        cam.Encaixar();
        Fundo(transform, cam.transform, tema);
    }

    public static void Fundo(Transform pai, Transform cam, string tema = "")
    {
        Camada.Criar(pai, cam, tema + "bg_0", -40, 1f, 0f, 1.2f);
        Camada.Criar(pai, cam, tema + "bg_1", -20, 0.6f, 0f, tema == "b_" ? -3.5f : -10f);
    }

    GameObject Objeto(string nome, Vector2 pos)
    {
        GameObject go = new GameObject(nome);
        go.transform.SetParent(transform, false);
        go.transform.position = pos;
        return go;
    }

    // as mesmas letras do mapa viram o enfeite do tema da fase
    void Enfeite(char c, int x, Vector2 pe)
    {
        switch (c)
        {
            case 'a': Sprite("casa", tema == "" ? "deco_house" + (x % 2) : "deco_" + tema + "casa", pe, tema == "b_" ? -4 : -2); break;
            case 'b': Sprite("arbusto", tema == "b_" ? "deco_b_folhas" : "deco_" + tema + "bush", pe, -1); break;
            case 'l':
                if (tema == "b_") { Sprite("cogumelo", "deco_b_cogu0", pe, -1); break; }
                if (tema == "") { Sprite("poste", "deco_lamp", pe, -1); break; }
                Sprite("lampiao", "deco_n_lampiao", pe, -1);
                Sprite("luz", "halo", pe + new Vector2(0f, 2.1f), -2);
                break;
            case 'f': Sprite("bandeiras", tema == "b_" ? "deco_b_arvore" : "deco_" + tema + "flags", pe, -5); break;
            case 'x': Sprite("caixote", tema == "b_" ? "deco_b_cogu0" : "deco_" + tema + "crate", pe, -1); break;
            case 'v': Sprite("cerca", tema == "b_" ? "deco_b_folhas" : "deco_" + tema + "fence", pe, -1); break;
        }
    }

    void CriarPlanta(Vector2 pe)
    {
        GameObject go = Sprite("planta", "plant_0", pe, 7);
        Gatilho(go, new Vector2(0.8f, 1.3f), new Vector2(0f, 0.65f));
        go.AddComponent<Planta>();
    }

    Transform Filho(string nome)
    {
        GameObject go = new GameObject(nome);
        go.transform.SetParent(transform, false);
        return go.transform;
    }

    GameObject Sprite(string nome, string sprite, Vector2 pos, int ordem)
    {
        GameObject go = new GameObject(nome);
        go.transform.SetParent(transform, false);
        go.transform.position = pos;
        SpriteRenderer sr = go.AddComponent<SpriteRenderer>();
        sr.sprite = Res.S(sprite);
        sr.sortingOrder = ordem;
        return go;
    }

    static void Gatilho(GameObject go, Vector2 tam, Vector2 desloc)
    {
        BoxCollider2D b = go.AddComponent<BoxCollider2D>();
        b.isTrigger = true;
        b.size = tam;
        b.offset = desloc;
    }

    bool Solido(int x, int y) { return Em(x, y) == '#'; }

    // regiões de 5x3 blocos com muita pedra ou quase nenhuma; dentro delas cada bloco sorteia o seu grupo
    static int Acaso(int a, int b) { int h = unchecked(a * 73856093 ^ b * 19349663); h ^= h >> 13; h = unchecked(h * 1274126177); h ^= h >> 16; return h & 0x7fffffff; }

    static int VarTerra(int x, int y)
    {
        bool rochoso = Acaso(Mathf.FloorToInt(x / 5f), Mathf.FloorToInt(y / 3f)) % 100 < 55;
        int r = Acaso(x + 101, y + 57) % 100;
        if (rochoso) return r < 20 ? r % 4 : 4 + r % 6;
        return r < 85 ? r % 4 : 4 + r % 6;
    }

    void CriarBloco(int x, int y)
    {
        int m = (Solido(x, y + 1) ? 1 : 0) | (Solido(x + 1, y) ? 2 : 0) | (Solido(x, y - 1) ? 4 : 0) | (Solido(x - 1, y) ? 8 : 0);
        // nas beiradas do bosque a variante muda bloco a bloco, sem seguir as regiões de pedra
        int v = tema == "b_" && ((m & 5) != 5) ? Acaso(x + 7, y + 3) % 10 : VarTerra(x, y);
        Sprite("bloco", tema + "tile_" + m + "_" + v, new Vector2(x, y), 0);
        if (tema == "b_" && (m & 1) == 0 && Em(x, y + 1) == '.' && Acaso(x + 3, y + 11) % 4 == 0)
            Sprite("tufo", "deco_b_tufo" + (Acaso(x, y) % 2), new Vector2(x, y + 0.5f), -1);
        // no bosque o que pende é cipó, grande: só em alguns blocos
        if ((m & 4) == 0 && (tema != "b_" || Acaso(x, y) % 7 == 0))
            Sprite("rocha", tema + "under_" + (tema == "b_" ? Acaso(y, x) % 3 : (x * 5 + y) % 3), new Vector2(x, y - 0.5f + (tema == "b_" ? 0.25f : 0f)), -1);
    }

    void CriarToldo(int x, int y)
    {
        string k = Em(x - 1, y) != '=' ? "l" : (Em(x + 1, y) != '=' ? "r" : "m");
        Sprite("toldo", tema + "plat_" + k, new Vector2(x, y + 0.5f), 1);
    }

    void CriarCorda(int x, int y)
    {
        GameObject go = new GameObject("trecho de corda");
        go.transform.SetParent(transform, false);
        go.transform.position = new Vector2(x, y);
        Gatilho(go, new Vector2(0.5f, 1f), Vector2.zero);
        int t = y;
        while (Em(x, t) == 'H') t++;
        go.AddComponent<Corda>().topo = t + 0.2f;
    }

    GameObject ultimoItem;

    void CriarMorador(string quem, Vector2 pe)
    {
        GameObject go = Sprite(quem, quem + "_parada_0", pe, 4);
        go.AddComponent<Anim>();
        Morador mo = go.AddComponent<Morador>();
        mo.quem = quem;
    }

    void CriarItem(TipoItem tipo, string prefixo, int n, Vector2 pos)
    {
        GameObject go = Sprite(prefixo, prefixo + "_0", pos, 6);
        ultimoItem = go;
        go.AddComponent<Anim>().Tocar(Res.Frames(prefixo, n), 8f);
        CircleCollider2D c = go.AddComponent<CircleCollider2D>();
        c.isTrigger = true;
        c.radius = 0.4f;
        go.AddComponent<Item>().tipo = tipo;
    }

    void CriarInimigo(string p, bool voa, Vector2 pos)
    {
        GameObject go = Sprite(p, p + "_0", pos, 7);
        Anim a = go.AddComponent<Anim>();
        a.Tocar(Res.Frames(p, p == "bee" ? 8 : 4), p == "bee" ? 16f : voa ? 10f : p == "slug" ? 6f : 8f);
        a.lento = true;
        Rigidbody2D rb = go.AddComponent<Rigidbody2D>();
        rb.bodyType = RigidbodyType2D.Kinematic;
        rb.interpolation = RigidbodyInterpolation2D.Interpolate;
        if (voa) Gatilho(go, new Vector2(0.9f, 0.6f), Vector2.zero);
        else Gatilho(go, new Vector2(0.8f, 0.9f), new Vector2(0f, 0.45f));
        Inimigo i = go.AddComponent<Inimigo>();
        i.voa = voa;
        i.alcance = voa ? 3f : 3.5f;
        i.velocidade = voa ? 2.6f : p == "slug" ? 1.1f : 1.8f;
        // a abelha sobe e desce; o pássaro vai e vem
        i.vertical = p == "bee";
    }

    void CriarAviso(Vector2 pe, string texto)
    {
        GameObject go = Sprite("placa", "sign", pe, 2);
        Gatilho(go, new Vector2(3f, 2.5f), new Vector2(0f, 1.1f));
        go.AddComponent<Aviso>().texto = texto;
    }

    // junta trechos horizontais num só colisor
    void Colisores()
    {
        for (int y = 0; y < H; y++)
        {
            for (int x = 0; x < W;)
            {
                char c = g[x, y];
                if (c == 'Q') { x = CriarGalho(x, y); continue; }
                if (c != '#' && c != '=' && c != 'T' && c != 'M') { x++; continue; }
                int x0 = x;
                bool chao = c == '#', movel = c == 'M';
                while (x < W && (chao ? g[x, y] == '#' : movel ? g[x, y] == 'M' : g[x, y] == '=' || g[x, y] == 'T')) x++;
                float larg = x - x0, cx = x0 + (larg - 1f) / 2f;
                GameObject go = new GameObject(chao ? "chao" : movel ? "plataforma movel" : "toldo");
                go.transform.SetParent(transform, false);
                go.transform.position = new Vector2(cx, y);
                BoxCollider2D b = go.AddComponent<BoxCollider2D>();
                if (chao) { b.size = new Vector2(larg, 1f); continue; }
                b.size = new Vector2(larg, 0.3f);
                b.offset = new Vector2(0f, 0.35f);
                b.usedByEffector = true;
                PlatformEffector2D e = go.AddComponent<PlatformEffector2D>();
                e.useOneWay = true;
                e.surfaceArc = 170f;
                if (movel)
                {
                    Rigidbody2D rb = go.AddComponent<Rigidbody2D>();
                    rb.bodyType = RigidbodyType2D.Kinematic;
                    rb.interpolation = RigidbodyInterpolation2D.Interpolate;
                    go.AddComponent<Plataforma>();
                    GameObject v = Sprite("balsa", "mover", new Vector2(cx, y), 1);
                    v.transform.SetParent(go.transform, true);
                }
            }
        }
    }

    // galho seco: um trecho de Q vira uma peça só, que quebra inteira
    int CriarGalho(int x0, int y)
    {
        int x = x0;
        while (x < W && g[x, y] == 'Q') x++;
        int larg = x - x0;
        GameObject go = Objeto("galho", new Vector2(x0 + (larg - 1f) / 2f, y));
        BoxCollider2D b = go.AddComponent<BoxCollider2D>();
        b.size = new Vector2(larg, 0.3f);
        b.offset = new Vector2(0f, 0.35f);
        b.usedByEffector = true;
        PlatformEffector2D e = go.AddComponent<PlatformEffector2D>();
        e.useOneWay = true;
        e.surfaceArc = 170f;
        Galho gl = go.AddComponent<Galho>();
        gl.col = b;
        for (int i = 0; i < larg; i++)
        {
            GameObject s = Sprite("pedaço de galho", "galho_" + (i == 0 ? "l" : i == larg - 1 ? "r" : "m"), new Vector2(x0 + i, y + 0.5f), 1);
            gl.pecas.Add(s.GetComponent<SpriteRenderer>());
        }
        return x;
    }

    void CriarVento(string linha)
    {
        string[] p = linha.Split(' ');
        float N(int i) { return float.Parse(p[i], CultureInfo.InvariantCulture); }
        Rect r = Rect.MinMaxRect(N(1) - 0.5f, N(3) - 0.5f, N(2) + 0.5f, N(4) + 0.5f);
        GameObject go = new GameObject("vento");
        go.transform.SetParent(transform, false);
        go.transform.position = r.center;
        BoxCollider2D b = go.AddComponent<BoxCollider2D>();
        b.isTrigger = true;
        b.size = r.size;
        Vento v = go.AddComponent<Vento>();
        v.dir = (int)N(5);
        v.area = r;
        if (p.Length > 7) { v.ligado = N(6); v.desligado = N(7); }
    }
}
