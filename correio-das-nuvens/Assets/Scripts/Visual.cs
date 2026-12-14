using UnityEngine;

// Animação por quadros, câmera, parallax e partículas
public class Anim : MonoBehaviour
{
    public Sprite[] quadros;
    public float fps = 8f;
    public bool pausado;
    public bool lento;
    SpriteRenderer sr;
    float t;

    void Awake() { sr = GetComponent<SpriteRenderer>(); }

    public void Tocar(Sprite[] f, float v)
    {
        fps = v;
        if (quadros == f) return;
        quadros = f;
        t = 0f;
        if (sr != null && f.Length > 0) sr.sprite = f[0];
    }

    void Update()
    {
        if (pausado || quadros == null || quadros.Length == 0) return;
        t += Time.deltaTime * fps * (lento ? Sessao.Ritmo : 1f);
        sr.sprite = quadros[(int)t % quadros.Length];
    }
}

public class Cam : MonoBehaviour
{
    public static Cam I;
    public Transform alvo;
    public float largura, altura;
    public Camera cam;
    float tremeAte, forca, frente;
    Vector3 base_;
    Vector3 vel;

    void Awake() { I = this; cam = GetComponent<Camera>(); }

    public void Treme(float duracao, float f)
    {
        tremeAte = Time.time + duracao;
        forca = f;
    }

    Vector3 Destino()
    {
        float meiaH = cam.orthographicSize, meiaW = meiaH * cam.aspect;
        float x = Mathf.Clamp(alvo.position.x + frente, -0.5f + meiaW, largura - 0.5f - meiaW);
        float y = Mathf.Clamp(alvo.position.y + 1.6f, -0.5f + meiaH, altura - 0.5f - meiaH);
        return new Vector3(x, y, -10f);
    }

    public void Encaixar()
    {
        base_ = Destino();
        vel = Vector3.zero;
        transform.position = base_;
    }

    void LateUpdate()
    {
        if (alvo == null) return;
        Hero h = Hero.I;
        if (h != null) frente = Mathf.MoveTowards(frente, h.Olhando * 1.8f, Time.deltaTime * 3f);
        base_ = Vector3.SmoothDamp(base_, Destino(), ref vel, 0.14f);
        Vector3 p = base_;
        if (Time.time < tremeAte) p += (Vector3)(Random.insideUnitCircle * forca);
        transform.position = p;
    }
}

// camada que repete na horizontal e acompanha a câmera
public class Camada : MonoBehaviour
{
    public float fator, deriva, desloc;
    float larg;
    Transform camT;

    // fator: 1 = presa na câmera; desloc: altura em relação ao centro da câmera
    public static void Criar(Transform pai, Transform cam, string sprite, int ordem, float fator, float deriva, float desloc)
    {
        GameObject go = new GameObject("Fundo " + sprite);
        go.transform.SetParent(pai, false);
        SpriteRenderer sr = go.AddComponent<SpriteRenderer>();
        sr.sprite = Res.S(sprite);
        Vector2 tam = sr.sprite.bounds.size;
        sr.drawMode = SpriteDrawMode.Tiled;
        sr.size = new Vector2(tam.x * 6f, tam.y);
        sr.sortingOrder = ordem;
        Camada c = go.AddComponent<Camada>();
        c.larg = tam.x;
        c.fator = fator;
        c.deriva = deriva;
        c.desloc = desloc;
        c.camT = cam;
    }

    void LateUpdate()
    {
        Vector3 p = camT.position;
        float x = Mathf.Repeat(p.x * (1f - fator) + Time.time * deriva, larg);
        float y = p.y + desloc - (p.y - 8f) * (1f - fator) * 0.2f;
        transform.position = new Vector3(p.x - x + larg * 0.5f, y, 0f);
    }
}

public class Particula : MonoBehaviour
{
    public Vector2 vel;
    public float vida = 0.6f, gravidade, giro, escala = 1f, crescer;
    public Color cor = Color.white;
    float t;
    SpriteRenderer sr;

    void Awake() { sr = GetComponent<SpriteRenderer>(); }

    void Update()
    {
        t += Time.deltaTime;
        if (t >= vida) { Destroy(gameObject); return; }
        vel.y -= gravidade * Time.deltaTime;
        transform.position += (Vector3)(vel * Time.deltaTime);
        transform.Rotate(0f, 0f, giro * Time.deltaTime);
        float k = t / vida;
        Color c = cor;
        c.a *= Mathf.Clamp01((1f - k) * 2f);
        sr.color = c;
        transform.localScale = Vector3.one * (escala * (1f + crescer * k));
    }

    public static Particula Nova(Transform pai, string sprite, Vector2 pos, Color cor, int ordem = 15)
    {
        GameObject go = new GameObject("p");
        go.transform.SetParent(pai, false);
        go.transform.position = pos;
        SpriteRenderer sr = go.AddComponent<SpriteRenderer>();
        sr.sprite = Res.S(sprite);
        sr.sortingOrder = ordem;
        sr.color = cor;
        Particula p = go.AddComponent<Particula>();
        p.cor = cor;
        return p;
    }
}

public static class Fx
{
    public static Transform Pai;

    public static void Estouro(Vector2 pos, string sprite, Color cor, int n, float vel, float gravidade = 8f)
    {
        for (int i = 0; i < n; i++)
        {
            Particula p = Particula.Nova(Pai, sprite, pos, cor);
            float a = (i + Random.value) / n * Mathf.PI * 2f;
            p.vel = new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * vel * Random.Range(0.4f, 1f) + Vector2.up;
            p.gravidade = gravidade;
            p.vida = Random.Range(0.4f, 0.8f);
            p.escala = Random.Range(0.6f, 1.2f);
            p.giro = Random.Range(-240f, 240f);
        }
    }

    public static void Poeira(Vector2 pos, int n)
    {
        for (int i = 0; i < n; i++)
        {
            Particula p = Particula.Nova(Pai, "fx_dot", pos + new Vector2(Random.Range(-0.25f, 0.25f), 0.05f), new Color(1f, 1f, 1f, 0.8f), 9);
            p.vel = new Vector2(Random.Range(-1.4f, 1.4f), Random.Range(0.2f, 0.9f));
            p.vida = Random.Range(0.25f, 0.45f);
            p.escala = Random.Range(0.7f, 1.4f);
            p.crescer = 0.6f;
        }
    }

    public static void Anel(Vector2 pos, Color cor)
    {
        Particula p = Particula.Nova(Pai, "fx_ring", pos, cor);
        p.vida = 0.4f;
        p.escala = 0.4f;
        p.crescer = 3f;
    }

    public static void Texto(Vector2 pos, string texto, Color cor)
    {
        GameObject go = new GameObject("texto");
        go.transform.SetParent(Pai, false);
        go.transform.position = new Vector3(pos.x, pos.y + 1.8f, 0f);
        // quatro cópias escuras fazem o contorno; a última é a letra
        Vector3[] desvio = { Vector3.left, Vector3.right, Vector3.up, Vector3.down, Vector3.zero };
        for (int i = 0; i < desvio.Length; i++)
        {
            GameObject g = new GameObject(i < 4 ? "contorno" : "frente");
            g.transform.SetParent(go.transform, false);
            g.transform.localPosition = desvio[i] * 0.06f;
            TextMesh tm = g.AddComponent<TextMesh>();
            tm.font = Res.Fonte;
            tm.text = texto;
            tm.fontSize = 64;
            tm.characterSize = 0.06f;
            tm.anchor = TextAnchor.MiddleCenter;
            tm.color = i < 4 ? new Color(0.17f, 0.14f, 0.31f) : cor;
            MeshRenderer mr = g.GetComponent<MeshRenderer>();
            mr.sharedMaterial = tm.font.material;
            mr.sortingOrder = i < 4 ? 20 : 21;
        }
        Particula_Sobe s = go.AddComponent<Particula_Sobe>();
        s.fim = Time.time + 0.9f;
    }
}

public class Particula_Sobe : MonoBehaviour
{
    public float fim;

    void Update()
    {
        transform.position += Vector3.up * (1.3f * Time.deltaTime);
        if (Cam.I != null)
        {
            // carta pega na beirada: o aviso não sai cortado
            float meia = Cam.I.cam.orthographicSize * Cam.I.cam.aspect - 2f, cx = Cam.I.transform.position.x;
            Vector3 p = transform.position;
            // nem por baixo do placar, no alto
            p.y = Mathf.Min(p.y, Cam.I.transform.position.y + Cam.I.cam.orthographicSize * 0.55f);
            p.x = Mathf.Clamp(p.x, cx - meia, cx + meia);
            transform.position = p;
        }
        if (Time.time > fim) Destroy(gameObject);
    }
}
