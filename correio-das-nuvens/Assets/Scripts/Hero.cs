using System.Collections.Generic;
using UnityEngine;

// Nico: andar, correr, pular, escalar cordas e pegar carona no vento
public class Hero : MonoBehaviour
{
    public static Hero I;

    const float VelAndar = 5.5f, VelCorrer = 8.5f, VelPulo = 14f, VelCorda = 4f;
    const float VelVento = 12.5f, QuedaVento = -2.5f, QuedaMax = -18f, Gravidade = 3f;

    Rigidbody2D rb;
    CapsuleCollider2D col;
    SpriteRenderer sr, helice;
    float giro;
    Anim anim;
    Sprite[] fParado, fAndar, fCorrer, fPulo, fQueda, fVento, fDano, fCorda, fFesta;

    float bufferAte, ultimoChao = -10f, invencivelAte, travaAte, cordaLivreEm, proximoPasso, proximoRisco;
    bool noChao, noChaoAntes, pulando, escalando, congelado, festa, caiu;
    float quedaAnterior;
    Plataforma plataforma;
    Collider2D chaoCol;
    readonly List<Corda> cordas = new List<Corda>();
    readonly List<Vento> ventos = new List<Vento>();
    readonly Dictionary<Collider2D, float> ignorados = new Dictionary<Collider2D, float>();

    public int Olhando { get { return sr.flipX ? -1 : 1; } }
    public bool NoVento { get; private set; }
    public int DirVento { get; private set; }
    public bool NoChao { get { return noChao; } }
    public Collider2D Chao { get { return noChao ? chaoCol : null; } }
    public bool Escalando { get { return escalando; } }
    public float Pes { get { return transform.position.y; } }
    public Vector2 Velocidade { get { return rb.linearVelocity; } }
    public Vector2 Centro { get { return (Vector2)transform.position + new Vector2(0f, 0.65f); } }
    public bool invulneravel;

    void Awake()
    {
        I = this;
        sr = GetComponent<SpriteRenderer>();
        sr.sortingOrder = 10;
        anim = gameObject.AddComponent<Anim>();
        rb = gameObject.AddComponent<Rigidbody2D>();
        rb.gravityScale = Gravidade;
        rb.constraints = RigidbodyConstraints2D.FreezeRotation;
        rb.interpolation = RigidbodyInterpolation2D.Interpolate;
        rb.collisionDetectionMode = CollisionDetectionMode2D.Continuous;
        rb.sleepMode = RigidbodySleepMode2D.NeverSleep;
        col = gameObject.AddComponent<CapsuleCollider2D>();
        col.size = new Vector2(0.62f, 1.2f);
        col.offset = new Vector2(0f, 0.6f);
        col.sharedMaterial = new PhysicsMaterial2D("liso") { friction = 0f, bounciness = 0f };

        fParado = Res.Frames("hero_idle", 4);
        fAndar = Res.Frames("hero_walk", 8);
        fCorrer = Res.Frames("hero_run", 8);
        fPulo = Res.Frames("hero_jump", 1);
        fQueda = Res.Frames("hero_fall", 1);
        fVento = Res.Frames("hero_wind", 2);
        fDano = Res.Frames("hero_hurt", 1);
        fCorda = Res.Frames("hero_climb", 4);
        fFesta = Res.Frames("hero_cheer", 2);
        anim.Tocar(fParado, 3f);

        // camada do chapéu: mesmo quadro e pivô da raposa, então anda junto com a cabeça
        GameObject g = new GameObject("ChapeuHelice");
        g.transform.SetParent(transform, false);
        helice = g.AddComponent<SpriteRenderer>();
        helice.sortingOrder = 11;
        helice.enabled = false;
    }

    void LateUpdate()
    {
        helice.enabled = Sessao.chapeuHelice && sr.enabled;
        if (!helice.enabled) return;
        // a pá gira mais depressa no ar e correndo
        giro += Time.deltaTime * (!noChao || Mathf.Abs(rb.linearVelocity.x) > VelAndar + 0.5f ? 24f : 12f);
        helice.sprite = Res.S("helicep_" + sr.sprite.name + "_" + (int)giro % 4);
        helice.flipX = sr.flipX;
    }

    void Update()
    {
        if (Time.timeScale == 0f) return;
        if (festa) { anim.Tocar(fFesta, 4f); return; }
        if (!congelado && Ctl.PuloApertado) bufferAte = Time.time + 0.12f;
        Animar();
        sr.enabled = Time.time >= invencivelAte || ((int)(Time.time * 18f)) % 2 == 0;
    }

    void Animar()
    {
        Vector2 v = rb.linearVelocity;
        float x = congelado ? 0f : Ctl.X;
        anim.pausado = false;
        if (Time.time < travaAte) anim.Tocar(fDano, 1f);
        else if (escalando)
        {
            anim.Tocar(fCorda, 8f);
            anim.pausado = Mathf.Abs(Ctl.Y) < 0.1f;
        }
        else if (NoVento) anim.Tocar(fVento, 10f);
        else if (!noChao) anim.Tocar(v.y > 0.1f ? fPulo : fQueda, 1f);
        else if (Mathf.Abs(x) > 0.1f && Mathf.Abs(v.x) > 0.4f) anim.Tocar(Ctl.Corre ? fCorrer : fAndar, Ctl.Corre ? 16f : 12f);
        else anim.Tocar(fParado, 3f);

        if (!escalando)
        {
            if (NoVento) sr.flipX = DirVento < 0;
            else if (x > 0.1f) sr.flipX = false;
            else if (x < -0.1f) sr.flipX = true;
        }

        if (noChao && Mathf.Abs(v.x) > 1f && Mathf.Abs(x) > 0.1f && Time.time >= proximoPasso)
        {
            proximoPasso = Time.time + (Ctl.Corre ? 0.22f : 0.32f);
            Som.Toca("step", 0.6f);
            if (Ctl.Corre) Fx.Poeira(transform.position, 2);
        }
        if (NoVento && Time.time >= proximoRisco)
        {
            proximoRisco = Time.time + 0.05f;
            Particula p = Particula.Nova(Fx.Pai, "fx_streak", Centro + new Vector2(-DirVento * 0.5f, Random.Range(-0.6f, 0.6f)), new Color(1f, 1f, 1f, 0.9f), 9);
            p.vel = new Vector2(DirVento * 3f, 0f);
            p.vida = 0.3f;
        }
    }

    void FixedUpdate()
    {
        DevolverColisoes();
        VerificarChao();
        if (noChao && !noChaoAntes && quedaAnterior < -6f)
        {
            Fx.Poeira(transform.position, 8);
            Som.Toca("land", 0.8f);
        }
        noChaoAntes = noChao;
        quedaAnterior = rb.linearVelocity.y;

        if (transform.position.y < -2.5f && !caiu) { Cair(); return; }

        float x = congelado ? 0f : Ctl.X, y = congelado ? 0f : Ctl.Y;
        bool travado = Time.time < travaAte;
        Vector2 v = rb.linearVelocity;

        // vento só empurra quem está no ar
        Vento vento = ventos.Find(z => z.Soprando);
        bool antes = NoVento;
        NoVento = vento != null && !noChao && !escalando && !travado && !congelado;
        if (NoVento)
        {
            DirVento = vento.dir;
            if (!antes) { Som.Toca("wind", 0.9f); Fx.Anel(Centro, Color.white); }
        }

        if (!escalando && !congelado && !travado && cordas.Count > 0 && Time.time >= cordaLivreEm)
        {
            bool desceDoTopo = y < -0.5f && noChao && chaoCol != null && chaoCol.usedByEffector;
            if (y > 0.5f || desceDoTopo || (y < -0.5f && !noChao))
            {
                escalando = true;
                pulando = false;
                rb.gravityScale = 0f;
                if (desceDoTopo) Ignorar(chaoCol);
            }
        }
        if (escalando) { Escalar(x, y); return; }

        // descer de um toldo
        if (y < -0.5f && Ctl.PuloSeguro && noChao && chaoCol != null && chaoCol.usedByEffector)
        {
            Ignorar(chaoCol);
            bufferAte = 0f;
            noChao = false;
        }

        float velPlat = noChao && plataforma != null ? plataforma.Velocidade.x : 0f;
        if (!travado)
        {
            if (NoVento)
            {
                float alvo = DirVento * VelVento + x * 2f;
                v.x = Mathf.MoveTowards(v.x, alvo, 60f * Time.fixedDeltaTime);
                if (v.y < QuedaVento) v.y = Mathf.MoveTowards(v.y, QuedaVento, 90f * Time.fixedDeltaTime);
            }
            else
            {
                float alvo = x * (Ctl.Corre ? VelCorrer : VelAndar);
                // no ar, o impulso do vento se perde devagar
                float acel = noChao ? 70f : (Mathf.Abs(v.x) > VelCorrer ? 14f : 40f);
                v.x = Mathf.MoveTowards(v.x - velPlat, alvo, acel * Time.fixedDeltaTime) + velPlat;
            }
        }

        bool podePular = noChao || Time.time - ultimoChao <= 0.1f;
        if (Time.time <= bufferAte && podePular && !congelado && !travado)
        {
            v.y = VelPulo;
            bufferAte = 0f;
            ultimoChao = -10f;
            noChao = false;
            pulando = true;
            Som.Toca("jump", 0.8f);
            Fx.Poeira(transform.position, 5);
        }
        else if (pulando)
        {
            if (v.y <= 0f) pulando = false;
            else if (!Ctl.PuloSeguro) { v.y *= 0.5f; pulando = false; }
        }

        if (v.y < QuedaMax) v.y = QuedaMax;
        rb.linearVelocity = v;
    }

    void Escalar(float x, float y)
    {
        if (cordas.Count == 0) { SoltarCorda(); return; }
        Corda c = cordas[0];
        if (Time.time <= bufferAte)
        {
            bufferAte = 0f;
            SoltarCorda();
            cordaLivreEm = Time.time + 0.3f;
            pulando = true;
            rb.linearVelocity = new Vector2(x * VelAndar, VelPulo * 0.8f);
            Som.Toca("jump", 0.8f);
            return;
        }
        if (y < 0f && noChao) { SoltarCorda(); cordaLivreEm = Time.time + 0.2f; return; }
        // no alto da corda, apertar para o lado solta com um pulinho
        if (Mathf.Abs(x) > 0.5f && Mathf.Abs(y) < 0.1f)
        {
            SoltarCorda();
            cordaLivreEm = Time.time + 0.35f;
            rb.linearVelocity = new Vector2(x * VelAndar, 8f);
            return;
        }
        float vx = Mathf.Clamp((c.transform.position.x - rb.position.x) * 12f, -4f, 4f);
        float vy = y * VelCorda;
        if (vy > 0f && rb.position.y >= c.topo) vy = 0f;
        rb.linearVelocity = new Vector2(vx, vy);
    }

    void SoltarCorda()
    {
        escalando = false;
        rb.gravityScale = Gravidade;
    }

    void VerificarChao()
    {
        noChao = false;
        plataforma = null;
        chaoCol = null;
        Bounds b = col.bounds;
        foreach (Collider2D h in Physics2D.OverlapBoxAll(new Vector2(b.center.x, b.min.y - 0.04f), new Vector2(0.52f, 0.1f), 0f))
        {
            if (h == col || h.isTrigger || ignorados.ContainsKey(h)) continue;
            Plataforma p = h.GetComponent<Plataforma>();
            float vc = p != null ? p.Velocidade.y : 0f;
            if (rb.linearVelocity.y - vc > 0.1f) continue;
            noChao = true;
            chaoCol = h;
            plataforma = p;
            ultimoChao = Time.time;
            break;
        }
    }

    void Ignorar(Collider2D c)
    {
        Physics2D.IgnoreCollision(col, c, true);
        ignorados[c] = Time.time + 0.35f;
    }

    void DevolverColisoes()
    {
        if (ignorados.Count == 0) return;
        List<Collider2D> volta = new List<Collider2D>();
        foreach (KeyValuePair<Collider2D, float> p in ignorados)
            if (Time.time >= p.Value) volta.Add(p.Key);
        foreach (Collider2D c in volta)
        {
            if (c != null) Physics2D.IgnoreCollision(col, c, false);
            ignorados.Remove(c);
        }
    }

    public void Quicar(float vel)
    {
        if (escalando) SoltarCorda();
        Vector2 v = rb.linearVelocity;
        v.y = vel;
        rb.linearVelocity = v;
        pulando = false;
        noChao = false;
    }

    public void Ferir(float origemX)
    {
        if (invulneravel || congelado || Time.time < invencivelAte) return;
        if (escalando) SoltarCorda();
#if QA
        Debug.Log("QA DANO em " + transform.position.ToString("F1") + " origem x " + origemX.ToString("F1") + (Sessao.chapeuHelice ? " (chapéu)" : ""));
#endif
        float lado = transform.position.x >= origemX ? 1f : -1f;
        rb.linearVelocity = new Vector2(lado * 6f, 9f);
        invencivelAte = Time.time + 1.4f;
        travaAte = Time.time + 0.35f;
        Cam.I.Treme(0.2f, 0.16f);
        if (Sessao.chapeuHelice)
        {
            Sessao.chapeuHelice = false;
            // o chapéu salta da cabeça e cai girando
            Particula solto = Particula.Nova(Fx.Pai, "helice_0", (Vector2)transform.position + new Vector2(0f, 1.4f), Color.white, 12);
            solto.vel = new Vector2(-lado * 3f, 6f);
            solto.gravidade = 16f;
            solto.giro = lado * 360f;
            solto.vida = 0.9f;
            Som.Toca("shieldbreak");
            Fx.Estouro(Centro, "fx_spark", new Color(1f, 0.5f, 0.65f), 12, 5f);
            Fx.Texto(Centro, "Chapéu de hélice!", Color.white);
            return;
        }
        Som.Toca("hurt");
        Fx.Estouro(Centro, "fx_paper", Color.white, 8, 5f);
        if (--Sessao.vidas <= 0) Morrer();
    }

    void Cair()
    {
        caiu = true;
#if QA
        Debug.Log("QA QUEDA em " + transform.position.ToString("F1") + " balsa " + (FindAnyObjectByType<Plataforma>() != null ? FindAnyObjectByType<Plataforma>().transform.position.x.ToString("F1") : "-"));
#endif
        Som.Toca("hurt");
        Cam.I.Treme(0.2f, 0.16f);
        if (!invulneravel) Sessao.vidas--;
        else Debug.Log("QA CAIU em " + transform.position);
        if (Sessao.vidas <= 0) { Morrer(); return; }
        Mundo m = Mundo.I;
        Galho.ReporTodos();
        rb.position = m.Retorno;
        transform.position = m.Retorno;
        rb.linearVelocity = Vector2.zero;
        ventos.Clear();
        cordas.Clear();
        escalando = false;
        rb.gravityScale = Gravidade;
        invencivelAte = Time.time + 1.4f;
        caiu = false;
        Cam.I.Encaixar();
    }

    void Morrer()
    {
        congelado = true;
        rb.linearVelocity = Vector2.zero;
        rb.simulated = false;
        sr.enabled = true;
        anim.Tocar(fDano, 1f);
        Jogo.I.FimDeJogo();
    }

    public void Comemorar()
    {
        congelado = true;
        festa = true;
        NoVento = false;
        sr.enabled = true;
        rb.linearVelocity = new Vector2(0f, rb.linearVelocity.y);
    }

    void OnTriggerEnter2D(Collider2D o)
    {
        Corda c = o.GetComponent<Corda>();
        if (c != null && !cordas.Contains(c)) cordas.Add(c);
        Vento v = o.GetComponent<Vento>();
        if (v != null && !ventos.Contains(v)) ventos.Add(v);
    }

    void OnTriggerExit2D(Collider2D o)
    {
        Corda c = o.GetComponent<Corda>();
        if (c != null) cordas.Remove(c);
        Vento v = o.GetComponent<Vento>();
        if (v != null) ventos.Remove(v);
    }
}
