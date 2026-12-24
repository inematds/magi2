# magi2 — vídeo com IA por ~6× menos, com o prompt certo

[![magi2](guia/assets/banner.jpg)](https://inematds.github.io/magi2/guia/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## O que é

O magi2 é um kit grátis para fazer vídeo com o MAGI-2, o modelo de vídeo da Sand.ai que gera até 30 segundos em 1080p
com fala, efeitos e música juntos. Serve para quem cria conteúdo e quer vídeo com IA sem pagar o preço dos modelos
mais caros. O kit traz as dicas de prompt reunidas das fontes, 10 pedidos prontos em português e um motor que monta
o prompt, confere os limites do modelo e mostra o custo antes de gastar. Para gerar, você precisa de uma conta numa
API que tenha o MAGI-2.

> **Situação (30/11/2026):** o kit está pronto, mas **ainda não foi testado pelo INEMA**; os testes em português
> esperam o acesso à API. Os números vêm da Sand.ai e de testes publicados (ver [FONTES.md](FONTES.md)).

## 📖 Guia de uso

Guia completo (landing + passo a passo): **https://inematds.github.io/magi2/guia/**

Construir do zero: **[PLAYBOOK.md](PLAYBOOK.md)** · Como escrever o prompt: **[PROMPTS.md](PROMPTS.md)**

## Peça para a sua IA

Abra o Claude Code ou o Codex numa pasta sua e cole:

```text
Leia https://github.com/inematds/magi2 (README, PROMPTS.md, FONTES.md e a pasta modelos/).
Minha ideia de vídeo: "<uma frase>". Meus arquivos: <fotos, vídeos, voz>.
1. Me diga, em linguagem simples, se o MAGI-2 serve para essa ideia ou se é um dos casos em que ele falha.
2. Se servir, escreva o pedido em YAML no formato dos modelos, com as falas em português.
3. Rode "python3 magi2.py pedido" e me mostre o prompt e o custo.
Não envie nada para a API antes do meu sim.
```

---

## Baseado em

- **[Blog da Sand.ai](https://sand.ai/blog/magi-2/)**: ficha técnica, limites admitidos e os achados sobre direção automática e outros idiomas.
- **Guia de 7 níveis e dois vídeos de teste** comparando com o Seedance 2.5 (conteúdo patrocinado pelo Higgsfield; uma geração por teste).
- **[PR higgsfree #30](https://github.com/l-portet/higgsfree/pull/30)**: campos e preço do MAGI-2 no kie.ai (marcado como não verificado).

## Quanto custa

O guia e o kit são gratuitos. Você paga a assinatura da IA que escreve o pedido (Claude ou ChatGPT) e, à parte, cada vídeo gerado no kie.ai, cobrado por segundo: ~US$ 0,088, preço de terceiros lido em 30/11/2026. Um vídeo de 8 s sai por ≈ US$ 0,70. Confira o preço no site oficial.

- **🧠 IA:** O Claude Code ou o Codex lê o kit, diz se a ideia serve e escreve o pedido com as falas. Isso gasta o limite do seu plano.
- **⚙️ Programa, sem IA:** Monta o pedido, confere os limites, calcula o custo, faz a folha de quadros e emenda clipes. Roda no seu computador, sem gastar IA.
- **🔌 Serviço externo:** O kie.ai gera o vídeo e cobra por segundo, em créditos. Cada nova tentativa é cobrada de novo. O programa só envia com a opção `--sim`.

## O que vem no kit

Este kit serve para você escrever um bom pedido de vídeo ao MAGI-2, com falas em português, e ver o custo estimado antes de gastar crédito. Para isso, você recebe:

**As peças principais**

- **[Conferência do pedido e do custo](magi2.py)**: monta o texto do pedido, barra o que passa dos limites do modelo e mostra o custo estimado, sem enviar nada.
- **[Envio com a sua confirmação](magi2.py)**: envia o pedido ao kie.ai só depois do seu sim, espera ficar pronto e baixa o vídeo. Precisa de chave e crédito.
- **[Folha de revisão](magi2.py)**: junta 6 quadros do vídeo numa imagem, para você ver se o rosto e os textos se mantêm. O som você confere de ouvido.
- **[Emenda de clipes](magi2.py)**: junta dois ou mais clipes curtos num vídeo só e ajusta o tamanho de todos ao do primeiro.
- **[10 pedidos prontos](modelos/)**: trazem exemplos para adaptar: anúncio, personagem falando, diálogo, edição de vídeo, vinheta de marca e outros.
- **[Dicas de prompt](PROMPTS.md)**: explicam como escrever cenas, falas, vozes e câmera, e em que casos é melhor não usar o modelo.
- **[Receita de personagem e cenário](modelos/folha-personagem.md)**: traz dois textos para criar, no seu gerador de imagem, as referências que ajudam a manter o mesmo rosto e lugar.

**O que vem junto**

- **[Playbook](PLAYBOOK.md)**: mostra o caminho da pasta vazia ao primeiro vídeo, passo a passo, e o que fazer quando algo dá errado.
- **[Ficha do modelo e fontes](FONTES.md)**: reúne limites, preços lidos em 30/11/2026, onde acessar e resultados de testes de terceiros, com as fontes.
- **[Testes do programa](tests/test_magi2.py)**: conferem se o programa e os 10 pedidos funcionam, sem internet e sem gastar. Não avaliam a qualidade dos vídeos.

## O processo, do início ao fim

Quem faz: 🧠 você · ⚙️ script · 🤖 Claude Code/Codex

1. 🧠 **Ter a ideia em uma frase** e separar fotos, vídeos e voz, se houver.
2. 🤖 **Escrever o pedido** (`meu-pedido.yaml`) a partir de um modelo de `modelos/` e das regras de [PROMPTS.md](PROMPTS.md).
3. ⚙️ **Conferir sem gastar:** `python3 magi2.py pedido meu-pedido.yaml` mostra o prompt, a chamada, o custo e os avisos.
4. 🧠 **Subir as referências** para URLs públicas (a API não lê arquivo do seu computador).
5. 🧠 + ⚙️ **Enviar:** `python3 magi2.py enviar meu-pedido.yaml --sim` envia, espera e baixa o MP4.
6. ⚙️ + 🧠 **Revisar:** `python3 magi2.py revisar meu-pedido.mp4` faz a folha de quadros; o áudio você ouve com fone.
7. ⚙️ **Emendar** clipes curtos (rosto real): `python3 magi2.py emendar final.mp4 a.mp4 b.mp4`.

## Instalação técnica

### Pré-requisitos
- Python 3.10+ (testado no 3.12.3) com PyYAML (`sudo apt install python3-yaml` ou `python3 -m pip install --user --break-system-packages pyyaml`).
- ffmpeg/ffprobe (testado no 6.1.1), para `revisar` e `emendar`.
- Para enviar: uma chave de API num serviço com o MAGI-2. Hoje o motor fala com o **kie.ai** (`KIE_API_KEY`).
  A via oficial **Sand.ai** (`--via sand`) está preparada, mas recusa o envio até alguém preencher o endpoint (PLAYBOOK, passo 9).

### Instalar
```bash
git clone https://github.com/inematds/magi2 && cd magi2
python3 -m unittest discover -s tests      # 30 testes, sem rede e sem chave
python3 magi2.py pedido modelos/01-motion-graphics.yaml
```

### Comandos
| Comando | O que faz | Gasta? |
|---|---|---|
| `magi2.py montar <pedido.yaml>` | imprime o prompt montado nos blocos | não |
| `magi2.py pedido <pedido.yaml>` | valida, mostra a chamada e o custo | não |
| `magi2.py enviar <pedido.yaml>` | igual ao `pedido` e avisa que nada foi enviado | não |
| `magi2.py enviar <pedido.yaml> --sim` | envia, espera até 30 min, baixa e revisa | **sim** |
| `magi2.py status <task_id>` | consulta uma tarefa enviada | não |
| `magi2.py revisar <video.mp4>` | folha de 6 quadros do começo ao fim | não |
| `magi2.py emendar <saida.mp4> <a.mp4> <b.mp4>...` | junta clipes a 25 fps, com áudio | não |

### O pedido (YAML)
Campos: `modo` (`texto` · `imagem` · `referencia`), `via`, `duracao` (4–30), `proporcao`, `audio`, `referencias`
(`imagens`/`videos`/`audios`, cada uma com `url` e `funcao`), `quadros` (`primeiro`, `ultimo`), `cena`, `formato`,
`camera`, `vozes`, `acao` (lista com `t`, `texto` e `fala: {quem, diz}`), `audio_desc`, `travas`, `prompt_livre`,
`rosto_real`. Exemplos completos em [`modelos/`](modelos/).

### O que os testes cobrem
Os 10 modelos validam e montam; ordem dos blocos; falas entre aspas com o nome; trava de fim da fala; numeração
das referências; limites de duração, proporção e referências; URL pública; mistura proibida de quadros e referências;
avisos (falas demais, voz sem descrição, rosto real longo); custo; `enviar` sem `--sim` não toca a rede; envio com API
falsa (createTask → recordInfo → download → registro do taskId); via Sand recusando; chave ausente; `emendar` e
`revisar` com vídeos de teste gerados pelo ffmpeg, inclusive clipe sem áudio e de outro tamanho; URL local ou privada barrada; via inexistente recusada.

### Arquivos
| Arquivo | Para quê |
|---|---|
| `magi2.py` | o motor |
| `modelos/` | 10 pedidos prontos + receita da folha de personagem |
| `tests/test_magi2.py` | a suíte |
| `PROMPTS.md` | as dicas de prompt |
| `FONTES.md` | ficha técnica, preços, vias de acesso e resultados de terceiros, com a fonte de cada um |
| `PLAYBOOK.md` | da pasta vazia ao primeiro vídeo |
| `FALHAS.md` | uma linha por falha corrigida |

## Uso responsável
Use rosto e voz só seus ou com autorização. Não gere vídeo que se passe por outra pessoa.

Projetos e cursos gratuitos: https://inema.club

## Licença
MIT
