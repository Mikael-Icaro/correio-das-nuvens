using System.Collections.Generic;
using UnityEngine;

// Perigos das fases 2 e 3: galho que quebra, planta carnívora, raio e a chuva

public class Galho : MonoBehaviour
{
    const float Aguenta = 0.65f, Volta = 2.8f;
    public readonly List<SpriteRenderer> pecas = new List<SpriteRenderer>();
    public Collider2D col;
    float pisado = -1f, caido = -1f, proximaFolha;
    Vector3[] origem;
    static readonly List<Galho> todos = new List<Galho>();

    void Start()
    {
        origem = new Vector3[pecas.Count];
        for (int i = 0; i < pecas.Count; i++) origem[i] = pecas[i].transform.position;
        todos.Add(this);
    }

    void OnDestroy() { todos.Remove(this); }

    // chamado quando a raposa volta ao ponto de retorno
    public static void ReporTodos() { foreach (Galho g in todos) g.Repor(false); }

    void Repor(bool efeito)
    {
        pisado = caido = -1f;
        col.enabled = true;
        for (int i = 0; i < pecas.Count; i++)
        {
            pecas[i].transform.position = origem[i];
            pecas[i].transform.rotation = Quaternion.identity;
            pecas[i].color = Color.white;
            if (efeito) Fx.Poeira(origem[i], 3);
        }
    }

    void Update()
    {
        float dt = Time.deltaTime * Sessao.Ritmo;
        if (caido >= 0f)
        {
            caido += dt;
            for (int i = 0; i < pecas.Count; i++)
            {
                pecas[i].transform.position = origem[i] + Vector3.down * (9f * caido * caido);
                pecas[i].transform.rotation = Quaternion.Euler(0f, 0f, (i % 2 == 0 ? 90f : -70f) * caido);
                pecas[i].color = new Color(1f, 1f, 1f, Mathf.Clamp01(1.4f - caido * 2f));
            }
            Hero h = Hero.I;
            // só volta se não for aparecer em cima da raposa
            if (caido > Volta && (h == null || !Perto(h.Centro))) Repor(true);
            return;
        }
        if (pisado < 0f)
        {
            if (Hero.I != null && Hero.I.Chao == col)
            {
                pisado = 0f;
                Som.Toca("crack", 0.8f);
            }
            return;
        }
        pisado += dt;
        float treme = (int)(pisado * 30f) % 2 == 0 ? 1f / 16f : -1f / 16f;
        for (int i = 0; i < pecas.Count; i++) pecas[i].transform.position = origem[i] + new Vector3(0f, i % 2 == 0 ? treme : -treme, 0f);
        if (Time.time >= proximaFolha)
        {
            proximaFolha = Time.time + 0.09f;
            Particula p = Particula.Nova(Fx.Pai, "fx_folha", col.bounds.center + new Vector3(Random.Range(-1f, 1f), -0.2f, 0f), Color.white, 8);
            p.vel = new Vector2(Random.Range(-0.8f, 0.8f), -0.5f);
            p.gravidade = 7f;
            p.vida = 0.7f;
            p.giro = 300f;
        }
        if (pisado >= Aguenta)
        {
            caido = 0f;
            col.enabled = false;
            Som.Toca("snap", 0.9f);
            Fx.Estouro(col.bounds.center, "fx_folha", Color.white, 10, 4f);
        }
    }

    bool Perto(Vector2 p)
    {
        Vector2 c = new Vector2((origem[0].x + origem[origem.Length - 1].x) * 0.5f, origem[0].y);
        return Mathf.Abs(p.x - c.x) < pecas.Count * 0.5f + 0.5f && Mathf.Abs(p.y - c.y) < 1.2f;
    }
}

// planta carnívora: parada, treme (aviso) e dá o bote; pisão vence quando ela não está no bote
public class Planta : MonoBehaviour
{
    const float Parada = 1.7f, Aviso = 0.6f, Bote = 0.6f;
    float t;
    SpriteRenderer sr;
    BoxCollider2D col;
    // acabou de dar o bote: há quase todo o tempo parado pela frente
    public bool Livre { get { return t < 0.3f; } }
    Sprite[] quieta, bote;
    Vector3 origem;
    bool morta, mordeu;

    void Start()
    {
        sr = GetComponent<SpriteRenderer>();
        col = GetComponent<BoxCollider2D>();
        quieta = Res.Frames("plant", 5);
        bote = Res.Frames("plantbite", 4);
        origem = transform.position;
        t = Mathf.Repeat(origem.x * 0.37f, Parada);
    }

    void Update()
    {
        if (morta) return;
        t = Mathf.Repeat(t + Time.deltaTime * Sessao.Ritmo, Parada + Aviso + Bote);
        Hero h = Hero.I;
        if (h != null) sr.flipX = h.transform.position.x > origem.x;
        Vector3 p = origem;
        if (t < Parada)
        {
            sr.sprite = quieta[(int)(t * 7f) % quieta.Length];
            sr.color = Color.white;
            Caixa(0.8f, 1.3f);
            mordeu = false;
        }
        else if (t < Parada + Aviso)
        {
            sr.sprite = bote[0];
            p.x += (int)(t * 26f) % 2 == 0 ? 1f / 16f : -1f / 16f;
            sr.color = (int)(t * 8f) % 2 == 0 ? Color.white : new Color(1f, 0.72f, 0.72f);
            Caixa(0.8f, 1.3f);
        }
        else
        {
            sr.sprite = bote[Mathf.Min(3, 1 + (int)((t - Parada - Aviso) / Bote * 3f))];
            sr.color = Color.white;
            Caixa(1.9f, 2f);
            if (!mordeu)
            {
                mordeu = true;
                if (h != null && Vector2.Distance(h.Centro, origem) < 9f) Som.Toca("chomp", 0.7f);
            }
        }
        transform.position = p;
    }

    bool NoBote { get { return t >= Parada + Aviso; } }

    void Caixa(float larg, float alt)
    {
        col.size = new Vector2(larg, alt);
        col.offset = new Vector2(0f, alt * 0.5f);
    }

    void OnTriggerStay2D(Collider2D o)
    {
        if (morta) return;
        Hero h = o.GetComponent<Hero>();
        if (h == null) return;
        if (!NoBote && h.Velocidade.y < -0.5f && h.Pes > origem.y + 0.55f)
        {
            morta = true;
            col.enabled = false;
            h.Quicar(11f);
            Sessao.pontos += 150;
            Som.Toca("stomp");
            Cam.I.Treme(0.1f, 0.08f);
            Fx.Estouro((Vector2)origem + Vector2.up, "fx_spark", Color.white, 10, 5f);
            Fx.Texto((Vector2)origem + Vector2.up * 0.5f, "+150", new Color(1f, 0.88f, 0.3f));
            sr.sprite = Res.S("robotdead_0");
            sr.color = Color.white;
            Destroy(gameObject, 0.5f);
        }
        else h.Ferir(origem.x);
    }
}

// raio: a nuvem fica à vista; o chão solta faíscas antes de o raio cair no mesmo lugar
public class Raio : MonoBehaviour
{
    public const float Periodo = 3.4f, Aviso = 1.2f, Queda = 0.35f, Alto = 5.2f;
    float t, proximaFaisca;
    SpriteRenderer nuvem, raio, chao, guia, ponta;
    bool caindo, avisou, chegou;
    Vector2 pe;
    // o raio acabou de cair: é a hora de passar
    public bool Livre { get { return t < 0.3f; } }

    void Start()
    {
        pe = transform.position;
        t = Mathf.Repeat(pe.x * 0.23f, Periodo);
        nuvem = Peca("nuvem_raio", pe + new Vector2(0f, Alto), 8);
        raio = Peca("raio", pe + new Vector2(0f, (Alto - 0.5f) * 0.5f), 7);
        raio.drawMode = SpriteDrawMode.Tiled;
        raio.size = new Vector2(18f / 16f, Alto - 0.5f);
        ponta = Peca("raio_ponta", pe, 8);
        chao = Peca("raio_aviso_0", pe, 8);
        guia = Peca("raio_guia_0", pe + new Vector2(0f, (Alto - 0.5f) * 0.5f), 7);
        guia.drawMode = SpriteDrawMode.Tiled;
        guia.size = new Vector2(7f / 16f, Alto - 1f);
        raio.enabled = chao.enabled = guia.enabled = ponta.enabled = false;
    }

    SpriteRenderer Peca(string sprite, Vector2 pos, int ordem)
    {
        GameObject go = new GameObject(sprite);
        go.transform.SetParent(transform, false);
        go.transform.position = pos;
        SpriteRenderer s = go.AddComponent<SpriteRenderer>();
        s.sprite = Res.S(sprite);
        s.sortingOrder = ordem;
        return s;
    }

    void Update()
    {
        t = Mathf.Repeat(t + Time.deltaTime * Sessao.Ritmo, Periodo);
        float inicioAviso = Periodo - Queda - Aviso, inicioQueda = Periodo - Queda;
        bool aviso = t >= inicioAviso && t < inicioQueda;
        bool agora = t >= inicioQueda;
        Hero h = Hero.I;
        bool perto = h != null && Mathf.Abs(h.transform.position.x - pe.x) < 11f && Mathf.Abs(h.transform.position.y - pe.y) < 7f;

        nuvem.transform.position = pe + new Vector2(0f, Alto + Mathf.Round(Mathf.Sin(Time.time * 1.7f + pe.x) * 2f) / 16f);
        nuvem.sprite = Res.S(aviso && (int)(t * 8f) % 2 == 0 ? "nuvem_raio_aviso" : "nuvem_raio");
        chao.enabled = aviso;
        guia.enabled = aviso;
        if (aviso) guia.sprite = Res.S("raio_guia_" + (int)(t * 8f) % 2);
        if (aviso)
        {
            chao.sprite = Res.S("raio_aviso_" + (int)(t * 12f) % 2);
            if (!avisou && perto) Som.Toca("zap", 0.5f);
            avisou = true;
            if (Time.time >= proximaFaisca)
            {
                proximaFaisca = Time.time + 0.1f;
                Particula p = Particula.Nova(Fx.Pai, "fx_dot", pe + new Vector2(Random.Range(-0.6f, 0.6f), 0.1f), new Color(1f, 0.9f, 0.45f), 9);
                p.vel = new Vector2(Random.Range(-0.4f, 0.4f), Random.Range(1f, 2.5f));
                p.vida = 0.35f;
            }
        }
        raio.enabled = ponta.enabled = agora;
        if (agora)
        {
            // a luz desce do alto em 3 passos até o chão e só fere quando chega lá
            float f = Mathf.Clamp01((t - inicioQueda) / (Queda * 0.75f));
            int passo = f >= 1f ? 3 : Mathf.Min(2, (int)(f * 3f));
            float alt = (Alto - 0.5f) * (passo + 1) / 4f;
            if (passo == 3) alt = Alto - 0.5f;
            raio.size = new Vector2(18f / 16f, alt);
            raio.transform.position = pe + new Vector2(0f, Alto - 0.5f - alt * 0.5f + 0.5f * 0f);
            ponta.transform.position = pe + new Vector2(0f, Alto - 0.5f - alt + 0.1f);
            ponta.enabled = passo < 3;
            if (!caindo)
            {
                if (perto) Som.Toca("thunder", 0.8f);
            }
            if (passo == 3 && !chegou)
            {
                chegou = true;
                Fx.Estouro(pe + Vector2.up * 0.2f, "fx_spark", new Color(1f, 0.9f, 0.4f), 10, 5f);
                if (perto)
                {
                    Cam.I.Treme(0.15f, 0.07f);
                    Jogo.I.hud.Clarao();
                }
            }
            if (passo == 3 && h != null && Mathf.Abs(h.transform.position.x - pe.x) < 0.75f &&
                h.transform.position.y > pe.y - 0.6f && h.transform.position.y < pe.y + Alto - 0.8f)
                h.Ferir(pe.x);
        }
        else { chegou = false; avisou = false; }
        caindo = agora;
    }
}

// chuva (fase 3) e folhas que caem (fase 2), presas à câmera
public class Clima : MonoBehaviour
{
    public bool chuva;
    Transform[] gotas;
    Vector2[] vel;

    void Start()
    {
        int n = chuva ? 110 : 9;
        gotas = new Transform[n];
        vel = new Vector2[n];
        for (int i = 0; i < n; i++)
        {
            GameObject go = new GameObject(chuva ? "gota" : "folha");
            go.transform.SetParent(transform, false);
            SpriteRenderer s = go.AddComponent<SpriteRenderer>();
            s.sprite = Res.S(chuva ? "fx_chuva" : "fx_folha");
            s.sortingOrder = chuva ? 14 : -5;
            s.color = new Color(1f, 1f, 1f, chuva ? 0.4f : 0.9f);
            if (chuva) go.transform.rotation = Quaternion.Euler(0f, 0f, -11f);
            gotas[i] = go.transform;
            Nova(i, true);
        }
    }

    void Nova(int i, bool qualquerAltura)
    {
        Vector3 c = Cam.I.transform.position;
        gotas[i].position = new Vector3(c.x + Random.Range(-12f, 14f), c.y + (qualquerAltura ? Random.Range(-6f, 7f) : Random.Range(6f, 8f)), 0f);
        vel[i] = chuva ? new Vector2(-3f, -Random.Range(14f, 17f)) : new Vector2(-Random.Range(0.4f, 1.4f), -Random.Range(0.8f, 1.6f));
    }

    void LateUpdate()
    {
        if (Time.timeScale == 0f) return;
        Vector3 c = Cam.I.transform.position;
        for (int i = 0; i < gotas.Length; i++)
        {
            Vector3 p = gotas[i].position + (Vector3)(vel[i] * Time.deltaTime);
            if (!chuva)
            {
                p.x += Mathf.Sin(Time.time * 2f + i) * 0.6f * Time.deltaTime;
                gotas[i].rotation = Quaternion.Euler(0f, 0f, Mathf.Sin(Time.time * 3f + i) * 35f);
            }
            gotas[i].position = p;
            if (p.y < c.y - 6.5f || Mathf.Abs(p.x - c.x) > 16f) Nova(i, false);
        }
    }
}
