#if QA
using System;
using System.Collections;
using System.IO;
using UnityEngine;

// Só existe na build de testes: joga a fase sozinho e salva as telas
public class Robo : MonoBehaviour
{
    string pasta;
    bool imortal;

    // com "-imortal" as vidas não acabam: serve para percorrer a fase inteira e conferir as telas
    void Update() { if (imortal && Sessao.vidas < 3) Sessao.vidas = 3; }

    IEnumerator Start()
    {
        string[] a = Environment.GetCommandLineArgs();
        int i = Array.IndexOf(a, "-qa");
        if (i < 0) yield break;
        pasta = a[i + 1];
        imortal = Array.IndexOf(a, "-imortal") >= 0;
        Directory.CreateDirectory(pasta);
        string roteiro = File.ReadAllText(a[i + 2]);
        Ctl.simulada = true;
        QualitySettings.vSyncCount = 0;
        Application.targetFrameRate = 60;
        yield return new WaitForSeconds(1.5f);
        foreach (string linha in roteiro.Split('\n'))
        {
            string[] p = linha.Trim().Split(new[] { ' ' }, StringSplitOptions.RemoveEmptyEntries);
            if (p.Length == 0 || p[0].StartsWith("#")) continue;
            float v = p.Length > 1 && float.TryParse(p[1], System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out float n) ? n : 0f;
            yield return Comando(p[0], v, p);
            Hero h = Hero.I;
            Debug.Log("QA " + linha.Trim() + " => " + (h != null ? h.transform.position.ToString("F1") : "-") +
                " cartas " + Sessao.cartas + " vidas " + Sessao.vidas);
            if (h != null && Sessao.vidas <= 0 && (p[0] == "anda" || p[0] == "corre" || p[0] == "salta" || p[0] == "pula")) { Debug.Log("QA MORREU"); break; }
        }
        Debug.Log("QA FIM");
        Application.Quit();
    }

    static T MaisPerto<T>(T[] lista, float x) where T : Component
    {
        T melhor = null;
        foreach (T i in lista)
            if (melhor == null || Mathf.Abs(i.transform.position.x - x) < Mathf.Abs(melhor.transform.position.x - x)) melhor = i;
        return melhor;
    }

    void Solta() { Ctl.simX = 0f; Ctl.simY = 0f; Ctl.simPulo = false; Ctl.simCorre = false; }

    IEnumerator Comando(string c, float v, string[] p)
    {
        Hero h = Hero.I;
        float limite = Time.time + 12f;
        switch (c)
        {
            case "jogar": Jogo.I.Comecar(); yield return new WaitForSeconds(0.5f); Hero.I.invulneravel = p.Length < 2; break;
            case "fase":     // "fase 2" entra direto na fase, vulnerável
                Jogo.I.ComecarNa((int)v); yield return new WaitForSeconds(0.5f); break;
            case "confirma": Jogo.I.SendMessage("Proxima"); yield return new WaitForSeconds(0.5f); break;
            case "espia":
                Debug.Log("QA espia heroi " + h.transform.position.ToString("F2") + " chao " + h.NoChao + " v " + h.Velocidade + " balsa " + FindAnyObjectByType<Plataforma>().transform.position.ToString("F2"));
                break;
            case "ferir": h.Ferir(h.transform.position.x + 1f); yield return new WaitForSeconds(v); break;
            case "chapeu": Sessao.chapeuHelice = true; yield return null; break;
            case "lento": Time.timeScale = v; break;
            case "dispara": Ctl.simX = v; Ctl.simCorre = p.Length > 2; break;   // segura a direção até "para"
            case "para": Solta(); break;
            case "menu": Jogo.I.MostrarMenu(); yield return new WaitForSeconds(1f); break;
            case "pausa": Jogo.I.Pausar(v > 0f); yield return new WaitForSecondsRealtime(0.5f); break;
            case "foto":
                yield return new WaitForEndOfFrame();
                ScreenCapture.CaptureScreenshot(Path.Combine(pasta, p[1] + ".png"));
                yield return new WaitForSecondsRealtime(0.25f);
                break;
            case "espera": yield return new WaitForSeconds(v); break;
            case "tp":
                float y = float.Parse(p[2], System.Globalization.CultureInfo.InvariantCulture);
                h.transform.position = new Vector3(v, y);
                h.GetComponent<Rigidbody2D>().position = new Vector2(v, y);
                h.GetComponent<Rigidbody2D>().linearVelocity = Vector2.zero;
                Cam.I.Encaixar();
                yield return new WaitForSeconds(0.4f);
                break;
            case "anda":
            case "corre":
            {
                float d = Mathf.Sign(v - h.transform.position.x);
                Ctl.simX = d;
                Ctl.simCorre = c == "corre";
                while (h != null && (v - h.transform.position.x) * d > 0f && Time.time < limite) yield return null;
                Solta();
                yield return new WaitForSeconds(0.15f);
                break;
            }
            case "pula":     // pula agora indo até x e espera pousar
            case "salta":    // igual, correndo
            {
                float d = Mathf.Sign(v - h.transform.position.x);
                Ctl.simX = d;
                Ctl.simCorre = c == "salta";
                Ctl.simPulo = true;
                yield return new WaitForSeconds(0.15f);
                while (Time.time < limite && !h.NoChao)
                {
                    Ctl.simX = (v - h.transform.position.x) * d > 0f ? d : 0f;
                    yield return null;
                }
                while (Time.time < limite && (v - h.transform.position.x) * d > 0.1f) { Ctl.simPulo = false; yield return null; }
                Solta();
                yield return new WaitForSeconds(0.25f);
                break;
            }
            case "ar":       // pula na direção e segue até x, sem esperar pousar
            {
                float d = Mathf.Sign(v - h.transform.position.x);
                Ctl.simX = d;
                Ctl.simCorre = true;
                Ctl.simPulo = true;
                while ((v - h.transform.position.x) * d > 0f && Time.time < limite) yield return null;
                break;
            }
            case "pousa":
                while (!h.NoChao && Time.time < limite) yield return null;
                Solta();
                yield return new WaitForSeconds(0.2f);
                break;
            case "sobe":
                Ctl.simY = 1f;
                while (h.transform.position.y < v && Time.time < limite) yield return null;
                Solta();
                break;
            case "lado":     // solta da corda para o lado e pousa
                Ctl.simX = v;
                yield return new WaitForSeconds(0.45f);
                while (!h.NoChao && Time.time < limite) yield return null;
                Solta();
                break;
            case "raio":     // espera o raio perto de x cair
            {
                Raio alvo = MaisPerto(FindObjectsByType<Raio>(), v);
                while (Time.time < limite && !alvo.Livre) yield return null;
                break;
            }
            case "planta":
            {
                Planta alvo = MaisPerto(FindObjectsByType<Planta>(), v);
                if (alvo == null) break;
                while (Time.time < limite && alvo != null && !alvo.Livre) yield return null;
                break;
            }
            case "abelha":   // espera a abelha perto de x subir
            {
                Inimigo alvo = null;
                foreach (Inimigo i in FindObjectsByType<Inimigo>()) if (i.vertical && Mathf.Abs(i.transform.position.x - v) < 3f) alvo = i;
                float alto = float.Parse(p[2], System.Globalization.CultureInfo.InvariantCulture);
                while (Time.time < limite && alvo != null && alvo.transform.position.y < alto) yield return null;
                break;
            }
            case "vento":    // espera a rajada perto de x começar
            {
                Vento alvo = MaisPerto(FindObjectsByType<Vento>(), v);
                while (Time.time < limite && alvo.Soprando) yield return null;
                while (Time.time < limite && !alvo.Soprando) yield return null;
                break;
            }
            case "bicho":    // "bicho 81 < 79": espera o bicho de chão perto de 81 passar para esse lado
            {
                Inimigo alvo = null;
                foreach (Inimigo i in FindObjectsByType<Inimigo>())
                    if (!i.voa && (alvo == null || Mathf.Abs(i.transform.position.x - v) < Mathf.Abs(alvo.transform.position.x - v))) alvo = i;
                float lim = float.Parse(p[3], System.Globalization.CultureInfo.InvariantCulture);
                while (Time.time < limite && alvo != null && (p[2] == "<" ? alvo.transform.position.x > lim : alvo.transform.position.x < lim)) yield return null;
                break;
            }
            case "vence":    // cumpre a meta de cartas e encosta na casa de entrega (para fotografar as passagens)
            {
                Sessao.cartas = Sessao.cartasMeta;
                Posto posto = FindAnyObjectByType<Posto>();
                h.invulneravel = true;
                h.transform.position = posto.transform.position + new Vector3(-0.2f, 0.05f, 0f);
                h.GetComponent<Rigidbody2D>().position = h.transform.position;
                Cam.I.Encaixar();
                yield return new WaitForSeconds(5f);
                break;
            }
            case "comeca": Jogo.I.SendMessage("CarregarFase"); yield return new WaitForSeconds(1f); break;
            case "morre":
                Sessao.vidas = 1; Sessao.chapeuHelice = false; h.invulneravel = false; h.Ferir(h.transform.position.x + 1f);
                yield return new WaitForSeconds(2f); break;
            case "recomeca": Jogo.I.Recomecar(); yield return new WaitForSeconds(1f); break;
            case "balsa":    // espera a plataforma móvel passar de x ("<" ou ">")
            {
                Plataforma pl = FindAnyObjectByType<Plataforma>();
                float alvo = float.Parse(p[2], System.Globalization.CultureInfo.InvariantCulture);
                while (Time.time < limite && (p[1] == "<" ? pl.transform.position.x > alvo : pl.transform.position.x < alvo)) yield return null;
                break;
            }
        }
    }
}
#endif
