using UnityEngine;

// Peças da fase: itens, inimigos, cordas, vento, plataformas e o posto de entrega
public class Corda : MonoBehaviour { public float topo; }

// corrente de vento: direção fixa e riscos que mostram para onde sopra
public class Vento : MonoBehaviour
{
    public int dir = 1;
    public Rect area;
    float proximo;
    public float ligado, desligado;
    bool soprou = true;

    // rajada rítmica: sopra "ligado" segundos e para "desligado" segundos
    public bool Soprando
    {
        get { return desligado <= 0f || Mathf.Repeat(Time.time, ligado + desligado) < ligado; }
    }

    void Update()
    {
        bool agora = Soprando;
        if (agora && !soprou && Perto()) { Som.Toca("wind", 0.45f); Fx.Anel(new Vector2(dir > 0 ? area.xMin : area.xMax, area.center.y), Color.white); }
        soprou = agora;
        if (!agora)
        {
            // antes de voltar, uns pontinhos avisam o ritmo
            if (Time.time >= proximo && Mathf.Repeat(Time.time, ligado + desligado) > ligado + desligado - 0.5f && Perto())
            {
                proximo = Time.time + 0.08f;
                Particula d = Particula.Nova(Fx.Pai, "fx_dot", new Vector2(dir > 0 ? area.xMin : area.xMax, Random.Range(area.yMin, area.yMax)), Color.white, 3);
                d.vel = new Vector2(dir * 1.2f, 0f);
                d.vida = 0.4f;
            }
            return;
        }
        if (Time.time < proximo) return;
        Cam c = Cam.I;
        if (c == null || Mathf.Abs(c.transform.position.x - area.center.x) > area.width * 0.5f + 12f) return;
        proximo = Time.time + 0.045f;
        float x = Random.Range(area.xMin, area.xMax - 2f);
        if (dir < 0) x = area.xMax - (x - area.xMin);
        Particula p = Particula.Nova(Fx.Pai, "fx_streak", new Vector2(x, Random.Range(area.yMin, area.yMax)), new Color(1f, 1f, 1f, 0.75f), 3);
        p.vel = new Vector2(dir * Random.Range(5f, 8f), 0f);
        p.vida = Random.Range(0.5f, 0.9f);
        p.escala = Random.Range(0.7f, 1.5f);
        if (Random.value < 0.07f)
        {
            Particula f = Particula.Nova(Fx.Pai, "fx_paper", new Vector2(x, Random.Range(area.yMin, area.yMax)), new Color(1f, 1f, 1f, 0.8f), 3);
            f.vel = new Vector2(dir * 5f, Random.Range(-0.4f, 0.4f));
            f.vida = 1.1f;
            f.giro = 200f;
        }
    }

    bool Perto()
    {
        Cam c = Cam.I;
        return c != null && Mathf.Abs(c.transform.position.x - area.center.x) < area.width * 0.5f + 10f;
    }
}

public class Plataforma : MonoBehaviour
{
    public float distancia = 3f, periodo = 5f;
    public Vector2 Velocidade { get; private set; }
    Rigidbody2D rb;
    Vector2 origem;
    float fase;

    void Start()
    {
        rb = GetComponent<Rigidbody2D>();
        origem = rb.position;
    }

    void FixedUpdate()
    {
        fase += Time.fixedDeltaTime * Sessao.Ritmo * Mathf.PI * 2f / periodo;
        Vector2 alvo = origem + new Vector2(Mathf.Sin(fase) * distancia, 0f);
        Velocidade = (alvo - rb.position) / Time.fixedDeltaTime;
        rb.MovePosition(alvo);
    }
}

public enum TipoItem { Carta, Moeda, ChapeuHelice, Relogio, Vida }

public class Item : MonoBehaviour
{
    public TipoItem tipo;
    Vector3 origem;
    bool pego;

    SpriteRenderer brilho;

    void Start()
    {
        origem = transform.position;
        if (tipo != TipoItem.ChapeuHelice) return;
        // halo atrás do chapéu, para ele chamar atenção no mapa (só visual)
        GameObject g = new GameObject("Brilho");
        g.transform.SetParent(transform, false);
        brilho = g.AddComponent<SpriteRenderer>();
        brilho.sprite = Res.S("brilho_helice");
        brilho.sortingOrder = 5;
    }

    void Update()
    {
        if (brilho != null)
        {
            brilho.color = new Color(1f, 1f, 1f, 0.75f + 0.25f * Mathf.Sin(Time.time * 4f));
            transform.position = origem + new Vector3(0f, Mathf.Round(Mathf.Sin(Time.time * 2.5f) * 3f) / 16f, 0f);
            return;
        }
        if (GetComponent<Fujona>() == null) transform.position = origem + new Vector3(0f, Mathf.Sin(Time.time * 3f + origem.x) * 0.08f, 0f);
    }

    void OnTriggerEnter2D(Collider2D o)
    {
        if (pego || o.GetComponent<Hero>() == null) return;
        pego = true;
        Vector2 p = transform.position;
        switch (tipo)
        {
            case TipoItem.Carta:
                Sessao.cartas++;
                Sessao.pontos += GetComponent<Fujona>() != null ? 500 : 100;
                if (GetComponent<Fujona>() != null) Jogo.I.hud.Aviso("Pegou a carta fujona! +500", 3f);
                Som.Toca("letter");
                Fx.Estouro(p, "fx_spark", new Color(1f, 0.9f, 0.4f), 12, 5f, 3f);
                Fx.Texto(p, Sessao.cartas > Sessao.cartasMeta ? "Carta extra!" : "Carta " + Sessao.cartas + "/" + Sessao.cartasMeta, Color.white);
                if (Sessao.cartas == Sessao.cartasMeta) Jogo.I.hud.Aviso("Cartas suficientes! Leve ao posto do correio", 3.5f);
                break;
            case TipoItem.Moeda:
                Sessao.moedas++;
                Sessao.pontos += 10;
                Som.Toca("coin", 0.7f);
                Fx.Estouro(p, "fx_spark", new Color(1f, 0.8f, 0.2f), 5, 3f);
                break;
            case TipoItem.ChapeuHelice:
                Sessao.chapeuHelice = true;
                Som.Toca("power");
                Fx.Anel(p, new Color(1f, 0.55f, 0.7f));
                Jogo.I.hud.Aviso("Chapéu de hélice: protege de um dano", 3f);
                break;
            case TipoItem.Relogio:
                Sessao.lentoAte = Time.time + 8f;
                Som.Toca("power");
                Fx.Anel(p, new Color(0.4f, 1f, 0.9f));
                Jogo.I.hud.Aviso("Relógio: obstáculos mais lentos por 8 segundos", 3f);
                break;
            case TipoItem.Vida:
                if (Sessao.vidas < Sessao.VidasMax) Sessao.vidas++;
                Sessao.pontos += 50;
                Som.Toca("power");
                Fx.Estouro(p, "fx_dot", new Color(1f, 0.4f, 0.55f), 14, 4f);
                break;
        }
        Destroy(gameObject);
    }
}

public class Inimigo : MonoBehaviour
{
    public bool voa, vertical;
    public float alcance = 3f, velocidade = 1.8f;
    Rigidbody2D rb;
    SpriteRenderer sr;
    Anim anim;
    Vector2 origem;
    float t;
    int dir = -1;
    bool morto;
    float queda, andamento, paradoAte;

    void Start()
    {
        rb = GetComponent<Rigidbody2D>();
        sr = GetComponent<SpriteRenderer>();
        anim = GetComponent<Anim>();
        origem = rb.position;
    }

    void FixedUpdate()
    {
        if (morto) return;
        float dt = Time.fixedDeltaTime * Sessao.Ritmo;
        Vector2 p = rb.position;
        if (voa)
        {
            t += dt;
            float x = Mathf.Sin(t * velocidade / alcance) * alcance;
            Vector2 alvo = origem + new Vector2(x, Mathf.Sin(t * 2.6f) * 0.7f);
            if (vertical) alvo = origem + new Vector2(Mathf.Sin(t * 1.1f) * 0.4f, Mathf.Sin(t * 1.9f) * 2f);
            sr.flipX = alvo.x < p.x;
            if (vertical) sr.flipX = Hero.I != null && Hero.I.transform.position.x > p.x;
            rb.MovePosition(alvo);
            return;
        }
        // adversário de chão: acelera, freia na ponta, olha em volta e vira
        bool chao = false;
        foreach (Collider2D h in Physics2D.OverlapPointAll(p + new Vector2(dir * 0.8f, -0.2f)))
            if (!h.isTrigger) chao = true;
        bool ponta = !chao || (p.x - origem.x) * dir > alcance;
        if (ponta && paradoAte <= 0f) paradoAte = 0.6f;
        if (paradoAte > 0f)
        {
            paradoAte -= dt;
            andamento = Mathf.MoveTowards(andamento, 0f, dt * 12f);
            if (paradoAte <= 0f) { dir = -dir; paradoAte = 0f; origemVirada = true; }
        }
        else andamento = Mathf.MoveTowards(andamento, velocidade, dt * 4f);
        if (origemVirada && chao && (p.x - origem.x) * dir <= alcance) origemVirada = false;
        anim.pausado = andamento < 0.2f;
        sr.flipX = dir > 0;
        if (!ponta) rb.MovePosition(p + Vector2.right * (dir * andamento * dt));
    }

    bool origemVirada;

    void Update()
    {
        if (!morto) return;
        if (!voa) return;
        queda -= 24f * Time.deltaTime;
        transform.position += Vector3.up * (queda * Time.deltaTime);
        transform.Rotate(0f, 0f, 300f * Time.deltaTime);
    }

    void OnTriggerStay2D(Collider2D o)
    {
        if (morto) return;
        Hero h = o.GetComponent<Hero>();
        if (h == null) return;
        float meio = transform.position.y + (voa ? 0f : 0.45f);
        if (h.Velocidade.y < -0.5f && h.Pes > meio - 0.2f)
        {
            morto = true;
            h.Quicar(11f);
            Sessao.pontos += 150;
            Som.Toca("stomp");
            Cam.I.Treme(0.1f, 0.08f);
            Vector2 centro = (Vector2)transform.position + new Vector2(0f, voa ? 0f : 0.5f);
            Fx.Estouro(centro, "fx_spark", Color.white, 10, 5f);
            Fx.Texto(centro, "+150", new Color(1f, 0.88f, 0.3f));
            GetComponent<Collider2D>().enabled = false;
            rb.simulated = false;
            anim.enabled = false;
            if (!voa) sr.sprite = Res.S("robotdead_0");
            queda = 5f;
            Destroy(gameObject, 1.2f);
        }
        else h.Ferir(transform.position.x);
    }
}

public class Espinho : MonoBehaviour
{
    void OnTriggerStay2D(Collider2D o)
    {
        Hero h = o.GetComponent<Hero>();
        if (h != null) h.Ferir(transform.position.x);
    }
}

public class Mola : MonoBehaviour
{
    float volta;

    void Update()
    {
        if (volta > 0f && Time.time > volta)
        {
            GetComponent<SpriteRenderer>().sprite = Res.S("spring_0");
            volta = 0f;
        }
    }

    void OnTriggerEnter2D(Collider2D o)
    {
        Hero h = o.GetComponent<Hero>();
        if (h == null || h.Velocidade.y > 1f) return;
        h.Quicar(18f);
        Som.Toca("spring");
        GetComponent<SpriteRenderer>().sprite = Res.S("spring_1");
        volta = Time.time + 0.2f;
        Fx.Poeira(transform.position, 8);
    }
}

public class Aviso : MonoBehaviour
{
    public string texto;

    void OnTriggerEnter2D(Collider2D o) { if (o.GetComponent<Hero>() != null) Jogo.I.hud.Dica(texto); }
    void OnTriggerExit2D(Collider2D o) { if (o.GetComponent<Hero>() != null) Jogo.I.hud.Dica(""); }
}

public class Marco : MonoBehaviour
{
    bool aceso;

    void OnTriggerEnter2D(Collider2D o)
    {
        if (aceso || o.GetComponent<Hero>() == null) return;
        aceso = true;
        Anim a = GetComponent<Anim>();
        a.Tocar(Res.Frames("checkon", 4), 12f);
        Mundo.I.Retorno = transform.position;
        Som.Toca("checkpoint");
        Fx.Estouro((Vector2)transform.position + new Vector2(0f, 1.4f), "fx_spark", new Color(1f, 0.85f, 0.3f), 16, 5f, 2f);
        Jogo.I.hud.Aviso("Ponto de retorno salvo", 2f);
    }
}

public class Posto : MonoBehaviour
{
    public string aberto = "goal_1";
    bool entregue;

    void OnTriggerEnter2D(Collider2D o)
    {
        Hero h = o.GetComponent<Hero>();
        if (entregue || h == null) return;
        if (Sessao.cartas < Sessao.cartasMeta)
        {
            Som.Toca("denied");
            Jogo.I.hud.Aviso("Faltam " + (Sessao.cartasMeta - Sessao.cartas) + " cartas para a entrega", 3f);
            return;
        }
        entregue = true;
        GetComponent<SpriteRenderer>().sprite = Res.S(aberto);
        h.Comemorar();
        Jogo.I.Vitoria(transform.position);
    }
}

// moradores: passeiam, param, viram e cumprimentam; não machucam
public class Morador : MonoBehaviour
{
    public string quem;
    SpriteRenderer sr;
    Anim anim;
    Sprite[] parada, anda;
    float casaX, alvoX, esperaAte, vel, saudouEm = -10f, puloT = 1f, chaoY;
    bool recebeu;
    static readonly string[] Falas = { "Bom dia, carteiro!", "Olha a raposa do correio!", "Boa entrega!", "Cuidado com o vento!" };

    void Start()
    {
        sr = GetComponent<SpriteRenderer>();
        anim = GetComponent<Anim>();
        parada = Res.Frames(quem + "_parada", 4);
        anda = Res.Frames(quem + "_anda", 6);
        casaX = alvoX = transform.position.x;
        chaoY = transform.position.y;
        esperaAte = Time.time + Random.Range(0.5f, 2f);
        anim.Tocar(parada, 6f);
    }

    void Update()
    {
        Hero h = Hero.I;
        Vector3 p = transform.position;
        float dist = h != null ? h.transform.position.x - p.x : 99f;
        bool perto = h != null && Mathf.Abs(dist) < 2.2f && Mathf.Abs(h.transform.position.y - chaoY) < 2f;

        if (perto)
        {
            sr.flipX = dist < 0f;
            vel = 0f;
            anim.Tocar(parada, 8f);
            if (Time.time - saudouEm > 6f)
            {
                saudouEm = Time.time;
                puloT = 0f;
                if (!recebeu && Sessao.cartas > 0)
                {
                    recebeu = true;
                    Sessao.pontos += 50;
                    Som.Toca("letter", 0.7f);
                    Fx.Estouro((Vector2)p + Vector2.up * 1.4f, "fx_paper", Color.white, 5, 3f);
                    Fx.Texto((Vector2)p + Vector2.up * 1.5f, "Uma carta para mim! +50", new Color(1f, 0.9f, 0.45f));
                }
                else Fx.Texto((Vector2)p + Vector2.up * 1.5f, Falas[Random.Range(0, Falas.Length)], Color.white);
            }
            esperaAte = Time.time + 0.8f;
            alvoX = p.x;
        }
        else if (Time.time >= esperaAte)
        {
            if (Mathf.Abs(alvoX - p.x) < 0.05f)
            {
                alvoX = casaX + Random.Range(-1.8f, 1.8f);
                esperaAte = Time.time + Random.Range(0.8f, 2.5f);
                sr.flipX = alvoX < p.x;
                anim.Tocar(parada, 6f);
            }
            else
            {
                sr.flipX = alvoX < p.x;
                vel = Mathf.MoveTowards(vel, Mathf.Min(1.4f, Mathf.Abs(alvoX - p.x) * 3f + 0.3f), Time.deltaTime * 3f);
                p.x = Mathf.MoveTowards(p.x, alvoX, vel * Time.deltaTime);
                anim.Tocar(anda, 10f);
            }
        }
        else anim.Tocar(parada, 6f);

        // pulinho de alegria
        puloT = Mathf.Min(1f, puloT + Time.deltaTime * 3f);
        p.y = chaoY + Mathf.Sin(puloT * Mathf.PI) * 0.4f;
        transform.position = p;
    }
}

// carta que o vento leva: foge quando a raposa chega, some e volta ao começo
public class Fujona : MonoBehaviour
{
    const float Alcance = 7f, Prazo = 6f;
    Vector2 origem;
    float fugindoDesde = -1f, voltaEm, proximoRisco;
    SpriteRenderer sr;
    Collider2D col;

    void Start()
    {
        origem = transform.position;
        sr = GetComponent<SpriteRenderer>();
        col = GetComponent<Collider2D>();
    }

    void Update()
    {
        Hero h = Hero.I;
        if (h == null) return;
        Vector2 p = transform.position;
        if (voltaEm > 0f)
        {
            if (Time.time < voltaEm) return;
            voltaEm = 0f;
            transform.position = origem;
            sr.enabled = col.enabled = true;
            Fx.Anel(origem, Color.white);
            return;
        }
        if (fugindoDesde < 0f)
        {
            transform.position = origem + new Vector2(0f, Mathf.Sin(Time.time * 4f) * 0.2f);
            if (Vector2.Distance(h.Centro, p) < 3.5f)
            {
                fugindoDesde = Time.time;
                Som.Toca("wind", 0.7f);
                Jogo.I.hud.Aviso("Carta fujona! Corra antes que ela suma", 2.5f);
            }
            return;
        }
        float passou = Time.time - fugindoDesde;
        float alvoX = Mathf.Min(origem.x + Alcance, p.x + 5.5f * Time.deltaTime);
        transform.position = new Vector2(alvoX, origem.y + Mathf.Sin(passou * 6f) * 0.5f);
        transform.rotation = Quaternion.Euler(0f, 0f, Mathf.Sin(passou * 9f) * 20f);
        sr.enabled = passou < Prazo - 1.5f || (int)(passou * 10f) % 2 == 0;
        if (Time.time >= proximoRisco)
        {
            proximoRisco = Time.time + 0.08f;
            Particula r = Particula.Nova(Fx.Pai, "fx_streak", p + new Vector2(-0.6f, Random.Range(-0.2f, 0.2f)), new Color(1f, 1f, 1f, 0.8f), 3);
            r.vida = 0.3f;
        }
        if (passou > Prazo)
        {
            fugindoDesde = -1f;
            sr.enabled = col.enabled = false;
            transform.rotation = Quaternion.identity;
            voltaEm = Time.time + 3f;
        }
    }
}
