# Correio das Nuvens

Jogo de plataforma 2D feito na Unity (C#). Nico, uma raposa carteira com chapéu de hélice, atravessa três fases entregando cartas antes que a noite caia.

Projeto da disciplina Game Development (UniFECAF).

## Como jogar

Baixe o zip do seu sistema, extraia e abra o executável:

- Linux: `CorreioDasNuvens.x86_64`
- Windows: `CorreioDasNuvens.exe`

Para compilar a partir do código: abra a pasta `correio-das-nuvens` na Unity 6000.6.10f1 e rode o menu de build, ou use o modo em linha de comando:

```
Unity -batchmode -quit -projectPath correio-das-nuvens -executeMethod Construtor.Montar
Unity -batchmode -quit -projectPath correio-das-nuvens -executeMethod Construtor.Linux
```

(`Construtor.Windows` gera a versão de Windows.)

## Controles

| Ação | Teclas |
|---|---|
| Andar | Setas ou A / D |
| Correr | Shift ou X |
| Pular (segure para pular mais alto) | Espaço ou Z |
| Subir e descer cordas | Cima / Baixo (W / S) |
| Pausa | Esc ou P |
| Som liga/desliga | N |

## Mecânicas

- **Cartas:** cada fase pede um número de cartas (8 ou 9) e termina na casa de entrega. A contagem aparece no placar.
- **Vidas, pontos e moedas:** três vidas, pontos por carta, moeda e inimigo derrotado, recorde salvo entre partidas.
- **Inimigos:** pise neles para derrotá-los. Os gambás andam pelo chão e as águias voam.
- **Chapéu de hélice:** item que protege de um dano e faz a hélice girar.
- **Cordas e escadas:** segure para cima para subir e aperte para o lado no alto para soltar.
- **Vento:** os riscos brancos levam Nico para longe quando ele pula dentro deles.
- **Molas, balsas e toldos:** a balsa atravessa os vãos, a mola lança para o alto e o toldo pode ser atravessado por baixo.
- **Checkpoints:** morrer volta ao último ponto marcado.
- **Dicas na tela:** aparecem junto de cada novidade, com a tecla a usar.

### Fases

1. **Praça das Nuvens:** ensina andar, pular, cordas e vento.
2. **Bosque do Outono:** galhos secos quebram debaixo dos pés (e voltam depois), plantas carnívoras e escadas de corda.
3. **Noite de Tempestade:** chuva, raios que avisam com faíscas no chão, rajadas de vento e balsas.

## Prints

![Praça das Nuvens](prints/fase1_praca.png)
![Bosque do Outono](prints/fase2_bosque.png)
![Noite de Tempestade](prints/fase3_noite.png)
![Raio](prints/fase3_raio.png)

## Estrutura

- `correio-das-nuvens/`: projeto Unity. Os scripts C# ficam em `Assets/Scripts`, as fases em texto em `Assets/Resources/Levels`, a arte em `Assets/Resources/Art` e o áudio em `Assets/Resources/Audio`.
- `tools/correio/`: scripts Python que geram a arte e o áudio em pixel art e montam os mapas das fases.
- `assets-terceiros/`: pacotes de arte de terceiros e suas licenças (`LICENCAS.md`).

## Créditos

- Arte de cenário: Sunny Land e Sunny Land Forest, de ansimuz (CC0), e Treasure Hunters, de Pixel Frog (CC0). A raposa, os acessórios, os efeitos e as demais peças foram desenhados para o jogo.
- Fonte: Comfortaa (SIL Open Font License).
- Efeitos sonoros e músicas: geradas por código em `tools/correio/gen_audio.py`.
