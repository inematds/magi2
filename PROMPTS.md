# MAGI-2 — como escrever o prompt

Dicas reunidas do guia de 7 níveis, de dois vídeos de teste e do blog da Sand.ai (fontes em [FONTES.md](FONTES.md)).
**Ainda não testadas em português.** Os modelos prontos estão em [`modelos/`](modelos/).

## 1. A ordem dos blocos

```
SCENE CONTEXT      o que é, onde, estilo (live action, anime, massinha, recorte de papel)
ACTIVE REFERENCES  Image 1 – função · Image 2 – função · Video 1 · Audio 1 – voz
FORMAT             proporção, número de planos, tempos dos cortes
CAMERA             movimento, distância, lente
VOICES             como soa cada pessoa (só quando há fala)
ACTION TIMING      uma linha a cada poucos segundos; falas entre aspas com o nome de quem diz
AUDIO              voz, efeitos, ambiente, música sim ou não
LOCKS              o que não pode mudar
```

Os nomes dos blocos ficam em inglês (é como o modelo e as fontes usam); o conteúdo vai em português.
O motor `magi2.py` monta isso a partir de um arquivo `.yaml` (`magi2.py montar pedido.yaml`).

**Prompt curto também vale.** O blog da Sand.ai mostra o modelo escolhendo sozinho enquadramento e cortes quando recebe só
as referências e três momentos da história. Comece curto quando não souber a decupagem; detalhe quando precisar de controle.

## 2. Texto na tela
- Toda palavra que deve aparecer vai **entre aspas**; ela sai escrita como está.
- Linhas curtas.
- Trava: `No other text.` / "Nenhum outro texto."
- Rótulo de produto: **mande a foto** (Image 1). Descrever não basta.

## 3. Fala e diálogo
- **Uma fala a cada ~4 s, no máximo.** Mais que isso e a boca escorrega.
- **Descreva cada voz antes das falas** (bloco VOICES): `Sam: cansado, sem fôlego.` Sem isso o modelo sorteia as vozes e duas pessoas podem soar iguais.
- Cada fala com o nome: `0:03-0:06 Sam: "Chegamos. É essa a casa."`
- **Hesitações escritas no texto** ("eu, é... achei as luvas dela") deixam a fala com cara de falada.
- Trava: **"Toda fala termina antes do último segundo."**
- **Escreva as falas já em português.** O blog oficial diz que traduzir sozinho ficou mais difícil depois do ajuste fino.
- Clonar voz: ~20 s, sem música por baixo, como `Audio 1`, mais "fala só as linhas abaixo".

## 4. Personagem e consistência
- **Folha de personagem em 3 painéis:** frente (sem cabeça, de propósito), costas e close do rosto. O rosto vem só do close.
- **Fundo cinza liso, sem sombra.** A luz da referência vaza para todas as cenas.
- **Cenário de referência vazio**, sem pessoas.
- **A ordem de envio é a numeração** (Image 1, Image 2...). Cada imagem tem uma só função.
- Rosto real: 4 fotos (frente, esquerda, direita e mais uma), mesma roupa.
- Detalhe que importa vira regra nas travas: "Boné preto e moletom preto o tempo todo."
- "100% como na referência", "Mesmo rosto em todos os planos".

Modelo pronto para gerar a folha pelo Codex `image_gen`: [`modelos/folha-personagem.md`](modelos/folha-personagem.md).

## 5. Editar vídeo seu
- **Primeiro o que manter, depois o que acrescentar:** "Mantenha o Video 1 exatamente como está: mesma pessoa, mesmas palavras, mesma boca, mesmo enquadramento, quadro a quadro. Só acrescente:"
- Grave 5 a 10 s com a câmera parada.
- Proteja o rosto: "o dragão nunca cobre o rosto dele".

## 6. Copiar seus gestos para um personagem
- "O personagem da Image 1 faz exatamente o movimento do Video 1: cabeça, mãos, balanço do corpo e boca, no mesmo tempo."
- Movimentos **lentos e claros**. Movimento rápido copia mal.

## 7. Planos e ação
- Um plano por linha com o tempo: `SHOT 3 (5.0-7.5) Travelling lateral...`
- **Regra de direção na tela:** "sempre da esquerda para a direita" (perseguidor e perseguido). Segura ação rápida sem deformar.
- Tempo passando: amanhecer → meio-dia → noite → amanhecer ao longo dos planos.
- Escala épica: 21:9 e volta a planos abertos com o personagem pequeno.
- Recorte de papel ou stop motion: "movimento em degraus, ~12 quadros por segundo".

## 8. Câmera
- Descreva **como a cena se move**, não o que há nela.
- Fala para a câmera: "aproximação lenta de plano médio a close em 10 s".
- Caminhada falando: "gimbal andando de costas na frente dele, altura do peito, 2 m, lente 35mm".

## 9. Duração e custo
- Teste com 8 a 10 s; só vá a 30 s quando o visual estiver certo.
- **Rosto real: clipes de 5 a 10 s emendados** (`magi2.py emendar`). Em 30 s seguidos o rosto vai mudando.
- Personagem descrito no texto ou vindo de folha: 30 s com vários planos funcionaram.
- Só 1080p: cada teste custa preço cheio (~US$ 0,088/s no kie).
- Conte as refações no orçamento: o motor mostra o custo × 2.

## 10. Onde não usar
Ação extremamente rápida, 2D em plano aberto, som em muitas camadas, massinha clássica, o seu rosto em 30 s seguidos
e explicativos longos (aí um motor determinístico sai mais barato e previsível).

## 11. Revisão antes de aprovar
- Quadros do começo, do meio e do fim (`magi2.py revisar`): o rosto e os detalhes travados se mantêm?
- Texto na tela escrito certo?
- **Áudio: ouvir com fone.** Eco, voz mudando, efeito ruim, fala cortada no fim. Se o som falhar, gere sem áudio
  (`generate_audio: false`) e ponha a voz por cima depois.
