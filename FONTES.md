# MAGI-2 — o que se sabe e de onde veio

Lido em 30/11/2026. **Nada aqui foi testado pelo INEMA ainda**: os testes ficam para quando houver acesso à API.
Cada linha diz a fonte e o grau de confiança.

## Ficha técnica (fonte oficial: [blog da Sand.ai](https://sand.ai/blog/magi-2/))

| Item | Valor |
|---|---|
| Quem faz | Sand.ai (Sand AI) |
| Lançamento | novembro de 2026 (o MAGI-2 Preview, de pesquisa, saiu em agosto) |
| Tamanho | 480B parâmetros no total, ~28B ativos (Multi-Head Latent MoE) |
| Dados de treino | 4T tokens, ~1 bilhão de amostras |
| Saída | até 30 s, 1080p, 25 fps, vídeo e áudio gerados juntos |
| Áudio | fala com sincronia labial, foley, ambiente e música, no mesmo modelo |
| Proporções | 6 (21:9, 16:9, 4:3, 1:1, 3:4, 9:16) |
| Referências | até 20 por pedido: 10 imagens, 5 vídeos, 5 áudios |
| Controle | linha do tempo e cortes de plano com precisão; edição de vídeo existente |
| Ranking | Elo 1150,3 na média de 4 tarefas do Artificial Analysis Video Arena v2.1 (+151,8 sobre o Preview) |
| Pesos abertos | **prometidos** ("vamos abrir o MAGI-2 e publicar um relatório técnico"); ainda não saíram |

### Limites que a própria Sand.ai admite
- Movimento extremamente rápido pode gerar falhas de trajetória ou de continuidade.
- Animação 2D em plano médio ou aberto pode sair lisa demais no movimento fino.
- Paisagem sonora complexa ainda tem pouca camada e pouco realismo físico.

### Dois achados do blog que mudam o jeito de usar
- **Direção automática.** Com só referências de personagem e cenário e três momentos da história, sem dizer enquadramento, câmera nem cortes, o modelo base escolheu sozinho a composição, a troca de ponto de vista e os closes. Dá para trabalhar com um prompt curto (só os momentos) ou com um detalhado (planos e tempos).
- **Outros idiomas pioram depois do ajuste fino.** O modelo base traduzia e falava em outra língua sem ajuda; depois do ajuste fino a Sand.ai diz que isso ficou "visivelmente mais difícil de obter". **Consequência para nós: escrever as falas já em português, nunca pedir para o modelo traduzir.** O PT-BR é o primeiro teste a fazer.

## Onde acessar

| Via | Tipo | Preço de referência | Situação |
|---|---|---|---|
| [Sand.ai API Platform](https://platform.sand.ai/) | API oficial | ~US$ 0,08/s (sites de terceiros) | um site dizia em 25/11 que a recarga ainda não estava aberta |
| kie.ai | API | 17,6 créditos = US$ 0,088/s, igual nos 3 modos, com ou sem som | fonte: [PR higgsfree #30](https://github.com/l-portet/higgsfree/pull/30), marcado `verified: false`; a página do kie deu 404 em 30/11 |
| Higgsfield | app + API | 2,5 créditos/s (75 créditos por 30 s) | é o que os vídeos de divulgação usam (patrocinados) |
| OpenArt | app + API | a confirmar | citado em divulgação |
| VidMuse, Picsart | só app | a confirmar | citados em divulgação |

**30 s de vídeo ≈ US$ 2,40 a 2,64** pela API. Só existe 1080p: não há rascunho barato.

### Campos do kie (segundo o PR, ainda não conferidos na documentação)
`POST https://api.kie.ai/api/v1/jobs/createTask` com `{"model": ..., "input": {...}}`; resultado por `GET /api/v1/jobs/recordInfo?taskId=`.

| `model` | campos de `input` |
|---|---|
| `magi-2/text-to-video` | `prompt` (até 15.000 caracteres), `aspect_ratio` |
| `magi-2/image-to-video` | `first_frame_url`, `last_frame_url` (opcional), `prompt` (opcional); a proporção segue a imagem |
| `magi-2/reference-to-video` | `prompt`, `reference_image_urls` (≤10), `reference_video_urls` (≤5), `reference_audio_urls` (≤5); não mistura com quadros |
| todos | `duration` 4–30 (inteiro), `resolution` `1080p`, `generate_audio` (ligado por padrão) |

## O que os testes de terceiros mostraram (vídeos patrocinados, uma geração por teste)

**Guia "MAGI-2: AI video for 84% less" (Jack Roberts, Higgsfield)**: 7 níveis com prompts. Conta total: MAGI-2 US$ 12,20 contra Seedance 2.5 US$ 67,99.

**Vídeo do Jack ([YouTube](https://www.youtube.com/watch?v=vcrudqu67e8))**, comparação às cegas:
- Ganhou nos níveis 1 a 6 (motion graphics, anúncio, personagem falando, edição de vídeo, cópia de gestos, anime).
- No anúncio, o Seedance teve rosto e áudio melhores; o MAGI acertou o produto e o enquadramento.
- No vídeo dele com o dragão, uma das versões pôs eco na voz.
- **Perdeu feio no nível 7** (o rosto dele em 30 s a partir de fotos e voz): o rosto vai ficando menos parecido, efeitos sonoros ruins. Conselho dele: clipes de 5 a 10 s emendados.

**Vídeo "MAGI-2 Just Became the NEW Best" ([YouTube](https://www.youtube.com/watch?v=WNUfCMaKJuc))**, 11 testes:
- Perseguição a cavalo e nave fugindo de estrela: limpas, sem deformar, com regra de direção na tela.
- Comédia e drama com duas vozes: sincronia labial certa quando cada voz é descrita antes.
- 30 s com 12 planos e personagem descrito no texto: o elefante continuou o mesmo.
- Personagem vindo de folha de personagem + cenário de referência: fiel em todos os planos.
- Contra o Seedance: diálogo para o MAGI, vinheta com logo empate, recorte de papel empate, massinha e velocidade para o Seedance, áudio mais limpo no Seedance.
- **Refações:** o Seedance precisou de mais que o dobro de tentativas; contando tudo, o MAGI saiu ~15× mais barato nas contas dele.

## Resumo para decidir
- Use para: vinhetas com texto, diálogo curto, personagens e séries, editar vídeo real, cenas de ação em planos.
- Evite: o seu rosto real em 30 s seguidos, ação extremamente rápida, 2D aberto, som em muitas camadas, explicativos longos (motores determinísticos saem mais baratos).
