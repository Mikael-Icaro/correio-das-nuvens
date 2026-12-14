// As três fases: nome, arquivo do mapa, tema do cenário, música e placas
public class Fase
{
    public string arquivo, nome, tema, musica, apresentacao;
    public int tempoBonus;
    public string[] dicas;

    public static int Atual = 1;

    public static readonly Fase[] Todas =
    {
        new Fase
        {
            arquivo = "fase1", nome = "Praça das Nuvens", tema = "", musica = "music_level", tempoBonus = 240,
            apresentacao = "Recolha as cartas e leve ao posto do correio.",
            dicas = new[]
            {
                "Setas ou A/D andam. Shift corre. Espaço pula. Recolha as cartas!",
                "Pise nos gambás para espantá-los. Toldos podem ser atravessados por baixo.",
                "Corda: segure para cima. No alto, aperte para o lado para soltar.",
                "VENTO: pule dentro dos riscos brancos e ele leva você bem longe!",
                "Últimas ilhas! Há vento à frente: pule da beirada.",
            },
        },
        new Fase
        {
            arquivo = "fase2", nome = "Bosque do Outono", tema = "b_", musica = "music_level2", tempoBonus = 300,
            apresentacao = "Cuidado onde para: os galhos secos quebram debaixo dos pés.",
            dicas = new[]
            {
                "Galhos claros e rachados quebram! Pise e pule logo. Eles voltam depois.",
                "A planta carnívora treme antes do bote. Espere o bote passar ou pise nela.",
                "Escada de corda: segure para cima e, no alto, aperte para o lado.",
                "Cogumelo lá no alto: pule em cima dele para alcançar o esconderijo.",
                "Vento na clareira: pule da beirada e deixe ele levar.",
            },
        },
        new Fase
        {
            arquivo = "fase3", nome = "Noite de Tempestade", tema = "n_", musica = "music_level3", tempoBonus = 330,
            apresentacao = "Os raios avisam antes de cair: faíscas no chão. Espere e passe.",
            dicas = new[]
            {
                "RAIOS: quando o chão soltar faíscas, saia de baixo da nuvem. Depois passe!",
                "Galhos molhados também quebram. Pule sem demorar.",
                "Rajadas vão e voltam: espere os pontinhos brancos e pule quando o vento vier.",
                "A balsa leva você sobre o vão. Espere ela chegar.",
                "A última entrega é na casa de janela acesa!",
            },
        },
    };

    public static Fase Agora { get { return Todas[Atual - 1]; } }
}
