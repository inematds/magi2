# Folha de personagem e cenário (para usar como referência no MAGI-2)

Gere com o seu gerador de imagem (no INEMA: Codex `image_gen`). Depois suba a imagem para uma URL pública
e ponha como `Image 1` no pedido. **A ordem em que você lista as imagens é a numeração.**

## Folha de personagem (16:9, alta qualidade)

```
Folha de referência de personagem em 3 painéis lado a lado, fundo cinza liso e uniforme, sem sombras,
luz neutra e difusa, sem cenário.
Painel 1: corpo inteiro de frente, SEM a cabeça (cortado no pescoço), mostrando roupa e acessórios.
Painel 2: corpo inteiro de costas, com a cabeça.
Painel 3: close do rosto de frente, olhando para a câmera, expressão neutra.
Personagem: <descrição — idade, cabelo, rosto, marcas (sardas, cicatriz), roupa com cores exatas, acessórios>.
Mesma pessoa, mesma roupa e mesmas cores nos 3 painéis. Sem texto, sem legenda, sem logotipo.
```

Por quê:
- **Frente sem cabeça**: o modelo tira o rosto só do close, e o rosto fica igual em todos os planos.
- **Fundo cinza e sem sombra**: a luz da referência vaza para todas as cenas geradas.

## Cenário (16:9)

```
<lugar com os elementos que precisam aparecer e onde ficam — ex.: caverna enorme, um feixe de luz do dia
entrando por um buraco no teto, um esqueleto fóssil gigante meio enterrado na parede da DIREITA>.
Completamente vazio, sem pessoas, sem animais. Sem texto.
```

Por quê: cenário vazio evita que apareça gente a mais; dizer o lado (direita/esquerda) faz o elemento aparecer no mesmo lugar.

## No pedido

```yaml
referencias:
  imagens:
    - {url: https://.../folha.png,   funcao: "a personagem, rosto do painel 3, roupa dos painéis 1 e 2, exatamente como na folha."}
    - {url: https://.../cenario.png, funcao: "o cenário, exatamente como na imagem, com o fóssil na parede da direita."}
travas:
  - Mantenha a personagem e o cenário exatamente como nas referências.
```
