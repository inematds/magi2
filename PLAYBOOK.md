# PLAYBOOK — motor magi2, da pasta vazia ao primeiro vídeo

## 1. O que você vai construir

Um motor de linha de comando que transforma um pedido escrito em YAML num vídeo do MAGI-2.
Ele monta o prompt na ordem certa, confere os limites do modelo, mostra o custo antes de gastar,
envia, espera, baixa e entrega uma folha de quadros para você conferir.

```
 ideia (1 frase)
      │  🤖 Claude Code/Codex escreve o pedido seguindo PROMPTS.md
      ▼
 pedido.yaml ──► magi2.py pedido  ──► prompt + corpo da chamada + custo   (não gasta nada)
      │
      ▼  🧠 você confirma
 magi2.py enviar --sim ──► API (kie hoje; Sand.ai oficial depois) ──► espera ──► baixa .mp4
      │
      ▼
 magi2.py revisar ──► folha de quadros (rosto, texto)   🧠 você ouve o áudio
      │
      ▼  (rosto real: vários clipes de 5–10 s)
 magi2.py emendar ──► vídeo final
```

### Palavras que aparecem aqui
- **Pedido:** o arquivo YAML que descreve o vídeo (cena, falas, referências, duração).
- **Modo:** o tipo de geração do MAGI-2. São três:

  | `modo:` no pedido | `model` enviado | O que você dá |
  |---|---|---|
  | `texto` | `magi-2/text-to-video` | só o texto |
  | `imagem` | `magi-2/image-to-video` | um quadro inicial (e, se quiser, o final) |
  | `referencia` | `magi-2/reference-to-video` | até 10 imagens, 5 vídeos e 5 áudios (rosto, cenário, voz, seu vídeo) |
- **Via:** o serviço que recebe a chamada. Hoje `kie` (kie.ai) e `sand` (API oficial, a preencher no passo 9).
- **Folha de personagem:** uma imagem com o personagem de frente, de costas e em close, usada como referência para o rosto não mudar.
- **taskId:** o número da tarefa que a API devolve; com ele você consulta e baixa o vídeo depois.
- **fps:** quadros por segundo (o MAGI-2 gera a 25).
- **Sincronia labial:** a boca do personagem acompanhando a fala.
- **UGC:** vídeo com cara de feito por usuário comum no celular (modelo 02).
- **Refação:** gerar de novo porque a primeira saiu ruim; por isso o orçamento conta o dobro.
- **Bucket:** pasta de arquivos na nuvem com link público (S3, R2, GCS…).

## 2. Antes de começar

- Linux ou macOS com **Python 3.10+** (testado no 3.12.3, Ubuntu 24.04), **PyYAML** e **ffmpeg/ffprobe** (testado no 6.1.1).
- Uma conta numa API que tenha o MAGI-2. O motor já fala com o **kie.ai**: crie a conta em https://kie.ai, gere a chave na página de API Key do painel e consulte a documentação em https://docs.kie.ai (em 30/11/2026 a página específica do MAGI-2 ainda não abria). A via oficial (**Sand.ai**, https://platform.sand.ai) fica pronta para você preencher.
- Custo (30/11/2026): **~US$ 0,088 × segundos** no kie (8 s ≈ US$ 0,70; 30 s ≈ US$ 2,64), ~US$ 0,08/s na Sand.ai. Só existe 1080p.
- Os campos da API do kie vêm de uma fonte de terceiros marcada como não verificada (ver [FONTES.md](FONTES.md)). **Confira na documentação do kie antes do primeiro envio.**

## 3. A árvore final

```
magi2/
├── magi2.py              o motor (montar, pedido, enviar, status, revisar, emendar)
├── modelos/              10 pedidos prontos em YAML + a receita da folha de personagem
│   ├── 01-motion-graphics.yaml     texto na tela, sem referência
│   ├── 02-anuncio-ugc.yaml         3 fotos: produto, rosto, ambiente
│   ├── 03-personagem-falando.yaml  1 imagem + fala com sincronia labial
│   ├── 04-editar-video.yaml        seu vídeo + algo acrescentado
│   ├── 05-copiar-gestos.yaml       seus gestos num personagem
│   ├── 06-cena-elenco.yaml         6 imagens, 6 planos
│   ├── 07-voce-em-clipes.yaml      seu rosto e sua voz, em clipes de 8 s
│   ├── 08-dialogo-duas-vozes.yaml  duas vozes descritas
│   ├── 09-vinheta-marca.yaml       logo + texto digitado
│   ├── 10-prompt-curto.yaml        só referências e 3 momentos
│   └── folha-personagem.md         como gerar a folha e o cenário de referência
├── tests/test_magi2.py   30 testes, sem rede e sem chave
├── PROMPTS.md            como escrever o prompt (as dicas)
├── FONTES.md             o que se sabe do modelo e de onde veio
├── PLAYBOOK.md           este arquivo
├── README.md             apresentação + instalação técnica   (opcional para rodar)
├── FALHAS.md             uma linha por falha corrigida         (opcional)
├── CLAUDE.md             regras para o agente neste repo       (opcional)
└── VERSION, LICENSE                                            (opcional)
```

## 4. Passos

### Passo 1 — Pasta, arquivos e ferramentas · 🧠 você
Objetivo: ter a pasta com os arquivos e o que o motor precisa.

Caminho curto (recomendado): `git clone https://github.com/inematds/magi2 ~/projetos/magi2 && cd ~/projetos/magi2`

Do zero, numa pasta vazia, baixando cada arquivo:
```bash
mkdir -p ~/projetos/magi2 && cd ~/projetos/magi2
B=https://raw.githubusercontent.com/inematds/magi2/main
for f in magi2.py PROMPTS.md FONTES.md PLAYBOOK.md tests/test_magi2.py modelos/folha-personagem.md \
         modelos/01-motion-graphics.yaml modelos/02-anuncio-ugc.yaml modelos/03-personagem-falando.yaml \
         modelos/04-editar-video.yaml modelos/05-copiar-gestos.yaml modelos/06-cena-elenco.yaml \
         modelos/07-voce-em-clipes.yaml modelos/08-dialogo-duas-vozes.yaml modelos/09-vinheta-marca.yaml \
         modelos/10-prompt-curto.yaml; do
  mkdir -p "$(dirname "$f")" && curl -fsSL "$B/$f" -o "$f" || echo "falhou: $f"
done
```

ffmpeg: `sudo apt install ffmpeg` (Ubuntu/Debian) ou `brew install ffmpeg` (macOS).

PyYAML (escolha um; no Ubuntu 24.04 o `pip install --user` é bloqueado pelo sistema):
```bash
sudo apt install python3-yaml                                   # Ubuntu/Debian
# sem sudo (instala só para o seu usuário; o aviso do sistema é sobre misturar pacotes, e o PyYAML é inofensivo):
python3 -m pip install --user --break-system-packages pyyaml
# ou num ambiente só do projeto — exige o pacote python3-venv (no Ubuntu: sudo apt install python3-venv);
# repita o "source" a cada terminal novo:
python3 -m venv .venv && .venv/bin/pip install pyyaml && source .venv/bin/activate
# macOS com Homebrew: python3 -m pip install pyyaml
```
Conferência:
```bash
python3 -c "import yaml; print('yaml ok')" && ffmpeg -version | head -1 && ffmpeg -hide_banner -filters | grep -c drawtext
```
→ `yaml ok`, uma linha `ffmpeg version ...` e `1`. O `drawtext` é o filtro do ffmpeg que escreve texto no quadro; se o último número for `0`, o `revisar` funciona, só sem o tempo escrito em cada quadro.

### Passo 2 — O motor · 🤖 ou já baixado no passo 1
Objetivo: entender o `magi2.py` (~480 linhas, só biblioteca padrão + PyYAML).

O que importa dentro dele:
- `validar()` barra o que o modelo não aceita: duração inteira de 4 a 30 s, prompt acima de 15.000 caracteres, as 6 proporções, até 10 imagens, 5 vídeos e 5 áudios, referência sem URL pública (precisa ser `http`/`https` e fora de `localhost` e de rede privada), modo `referencia` com quadro inicial. Também avisa do que é arriscado: mais de uma fala a cada 4 s, voz sem descrição, rosto real com mais de 10 s.
- `montar()` escreve o prompt na ordem SCENE CONTEXT → ACTIVE REFERENCES → FORMAT → (prompt livre) → CAMERA → VOICES → ACTION TIMING → AUDIO → LOCKS. Numera as referências na ordem em que você listou. Quando há fala, acrescenta sozinho a trava "Toda fala termina antes do último segundo".
- `corpo()` monta a chamada `createTask` do kie:

```python
{"model": "magi-2/reference-to-video",
 "input": {"duration": 8, "resolution": "1080p", "generate_audio": True,
           "prompt": "...", "aspect_ratio": "9:16",
           "reference_image_urls": ["https://..."], "reference_audio_urls": ["https://..."]}}
```

Prompt para construir com agente, se preferir escrever do zero (com `PROMPTS.md`, `FONTES.md` e `tests/` já na pasta, passo 1):
> Leia `tests/test_magi2.py` antes: ele define os nomes das funções e as mensagens que o motor precisa ter. Crie `magi2.py` em Python só com biblioteca padrão + PyYAML. Subcomandos `montar`, `pedido`, `enviar --sim`, `status`, `revisar`, `emendar`. Leia um pedido YAML com os campos da tabela do passo 3 do PLAYBOOK.md (exemplos em `modelos/`). Valide os limites do MAGI-2 listados em `FONTES.md`. Monte o prompt na ordem de blocos de `PROMPTS.md`. Nunca envie nada sem `--sim`. Chave só do ambiente (`KIE_API_KEY`), nunca impressa. `--via` aceita só `kie` e `sand`. Use `createTask` e `recordInfo` do kie. `revisar` faz uma folha de 6 quadros com ffmpeg; `emendar` junta clipes a 25 fps no tamanho do primeiro, pondo silêncio no clipe sem áudio. Versão `1.1.0` em `--versao`. Faça passar `tests/test_magi2.py`.

Conferência: `python3 magi2.py --versao` → `magi2 1.1.0`.

### Passo 3 — Os modelos de pedido · 🧠 você
Objetivo: ter pedidos prontos para trocar o texto e as URLs (baixados no passo 1).

Os campos do pedido (todos opcionais, menos o que o modo exige):

| Campo | O que é | Padrão |
|---|---|---|
| `modo` | `texto`, `imagem` ou `referencia` | `texto` |
| `via` | `kie` ou `sand` | `kie` |
| `duracao` | segundos, inteiro de 4 a 30 | `10` |
| `proporcao` | `21:9`, `16:9`, `4:3`, `1:1`, `3:4`, `9:16` (ignorada no modo imagem) | `16:9` |
| `audio` | gerar som junto | `true` |
| `rosto_real` | `true` quando é o seu rosto: avisa acima de 10 s | — |
| `referencias` | `imagens`, `videos`, `audios`: listas de `{url, funcao}` (só no modo referencia) | — |
| `quadros` | `{primeiro, ultimo}` com URL (só no modo imagem; `primeiro` obrigatório) | — |
| `cena`, `formato`, `camera` | texto dos blocos SCENE CONTEXT, FORMAT e CAMERA | — |
| `prompt_livre` | texto solto, quando você quer deixar o modelo dirigir | — |
| `vozes` | `{Nome: descrição da voz}` | — |
| `acao` | lista de `{t: "0:00-0:04", texto, fala: {quem, diz}}` | — |
| `audio_desc` | texto do bloco AUDIO | — |
| `travas` | lista do que não pode mudar | — |

Cada modelo usa uma parte: `02`, `04`, `05`, `06`, `07`, `09`, `10` mostram `referencias`; `03` mostra `quadros`; `07` mostra `rosto_real`; `05` e `10`, `prompt_livre`; `02`, `03`, `07`, `08`, `vozes` e `fala`.

Conferência: `ls modelos/*.yaml | wc -l` → `10`.

### Passo 4 — Os testes · ⚙️ script
Objetivo: provar que o motor monta e valida certo, sem gastar nada.
```bash
python3 -m unittest discover -s tests
```
Conferência: `Ran 30 tests ... OK`. O teste de envio usa uma API falsa: confirma que a chamada vai para `createTask`, que consulta `recordInfo` com o `taskId` e que guarda o id em `<pedido>.tarefas.txt`. Os testes de `emendar` e `revisar` geram vídeos de 2 s com o próprio ffmpeg.

### Passo 5 — Escrever o seu pedido · 🤖 Claude Code/Codex
Objetivo: sair de uma frase para um pedido completo.
Se o pedido usa fotos, vídeos ou voz, faça o **passo 7 antes** (as URLs precisam existir para o pedido validar). Sem arquivos, comece pelos modos `texto` (modelos `01` e `08`).
Prompt:
> Leia `PROMPTS.md` e `modelos/`. Minha ideia: "<uma frase>". Meus arquivos: <fotos, vídeos, voz, já com URL pública>. Escreva `meu-pedido.yaml` no formato dos modelos, com 8 s de duração. Falas em português, entre aspas, com o nome de quem diz; descreva cada voz; no máximo uma fala a cada 4 s; travas para o que não pode mudar. Se tiver o meu rosto real, faça clipes de até 8 s. Depois rode `python3 magi2.py pedido meu-pedido.yaml` e me mostre o custo.

Conferência: `python3 magi2.py montar meu-pedido.yaml` imprime os blocos, sem `erro no pedido`.

### Passo 6 — Conferir sem gastar · ⚙️ script
```bash
python3 magi2.py pedido meu-pedido.yaml
```
Conferência: aparece o JSON e a linha `via: kie · <N> s · custo ~US$ <0,088 × N> por tentativa (orçamento com refação: ~US$ <o dobro>)`. Com 8 s: `~US$ 0.70` e `~US$ 1.40`. Leia os `aviso:`.

### Passo 7 — Subir os arquivos de referência · 🧠 você
A API não aceita arquivo do seu computador, só **URL pública** (`https://...`). Use o upload da própria plataforma,
um bucket, ou qualquer hospedagem de arquivo. Para folha de personagem e cenário, siga [`modelos/folha-personagem.md`](modelos/folha-personagem.md).
Conferência: `curl -sL -o /dev/null -w '%{http_code}\n' <url>` → `200` (o `-L` segue redirecionamentos de Drive, S3 e CDN).

### Passo 8 — Enviar · 🧠 você confirma, ⚙️ o motor faz
```bash
export KIE_API_KEY=<SUA_CHAVE>
python3 magi2.py enviar meu-pedido.yaml          # mostra o custo e NÃO envia
python3 magi2.py enviar meu-pedido.yaml --sim    # envia, espera até 30 min e baixa
```
Conferência: primeiro o JSON e a linha de custo, depois `enviado: task ...`, uma linha de estado a cada 15 s (`   15s  generating`), depois `baixado: meu-pedido.mp4` e `folha de revisão: meu-pedido.revisao.png`.

Se a espera passar de 30 min: `python3 magi2.py status <task_id>` → `estado: <nome>` e, quando pronto, `vídeo: <url>` com o comando para baixar e revisar.
Os nomes de estado vêm do kie (fonte não verificada): o motor trata `success`/`succeeded`/`completed`/`done` como pronto e `fail`/`failed`/`error` como falha; qualquer outro (ex.: `waiting`, `generating`) é "ainda gerando".

### Passo 9 — Via oficial da Sand.ai (opcional) · 🤖
A classe `ViaSand` existe e hoje recusa o envio de propósito. Prompt:
> Leia a documentação da API em https://platform.sand.ai/ . Preencha `ViaSand.enviar` e `ViaSand.status` em `magi2.py` com o endpoint, o cabeçalho de autenticação (`SAND_API_KEY` do ambiente) e o formato real da resposta, mapeando os mesmos campos de `corpo()`. Acrescente um teste com API falsa como o `test_enviar_kie_monta_chamada_e_baixa`.

Conferência: o teste novo de `ViaSand` passa (`python3 -m unittest discover -s tests`), e `python3 magi2.py enviar meu-pedido.yaml --via sand` (sem `--sim`, não gasta) mostra `via: sand`. Depois de preenchida, `--sim` é um envio real e pago (~US$ 0,08 × segundos): faça o primeiro com um pedido de 4 s. Antes de preencher, essa mensagem é o comportamento esperado.

### Passo 10 — Revisar e emendar · 🧠 você + ⚙️
```bash
python3 magi2.py revisar meu-pedido.mp4                     # folha de 6 quadros do começo ao fim
python3 magi2.py emendar final.mp4 clipe1.mp4 clipe2.mp4 clipe3.mp4
```
Na folha: o rosto e os detalhes travados se mantêm? O texto saiu escrito certo?
**O áudio você ouve com fone**: eco, voz mudando, fala cortada no fim. Se o som falhar, gere de novo com `audio: false` no pedido e ponha a voz por cima. O `emendar` aceita clipe sem áudio (põe silêncio) e clipe de outro tamanho (ajusta ao primeiro, com faixas pretas).
Conferência: `folha de revisão: meu-pedido.revisao.png (6 quadros, 2 linhas)` e `emendado: final.mp4 (3 clipes, 1920x1080)`. O tamanho é o do 1º clipe: `1080x1920` se ele for 9:16.

## 5. Agendamento e monitoramento

Não há timer: cada vídeo é uma decisão de gasto. Para um lote, um envio por vez. Cada `enviar --sim` espera até 30 min,
então 10 pedidos podem levar horas: rode em segundo plano.
A pasta `lote/` precisa existir com os pedidos dentro, e a chave precisa estar exportada antes (`export KIE_API_KEY=...`). `PY` aponta o Python que tem o PyYAML (o do `.venv`, se você usou o venv). O laço pula o pedido que já tem `.mp4`, para não pagar de novo:
```bash
mkdir -p lote && cp meu-pedido.yaml lote/          # ponha aqui os pedidos do lote
PY=$(command -v python3)                            # com o venv ativo, já é o .venv/bin/python3
nohup sh -c "for p in lote/*.yaml; do [ -f \"\${p%.yaml}.mp4\" ] && continue; $PY magi2.py enviar \"\$p\" --sim || echo \"falhou: \$p\" >> lote/falhas.txt; done" \
  > lote/lote.log 2>&1 &
tail -f lote/lote.log        # acompanhar; Ctrl+C só para de olhar
```
Todo envio grava `data via task_id` em `<pedido>.tarefas.txt`. Esse arquivo é o seu registro do que foi gasto.
Para parar o lote: `pkill -f "magi2.py enviar"`. Isso corta também a espera do envio em curso: a tarefa continua (e é paga) na API, mas o `.mp4` não é baixado. Busque depois com `status <task_id>`, pegando o id no `.tarefas.txt`.

## 6. Quando der errado

| Sintoma | O que fazer |
|---|---|
| `erro no pedido: ...` | O motor barrou antes de gastar. Leia a mensagem: duração, proporção, limite de referências, URL não pública, via inexistente. |
| `externally-managed-environment` no pip | Use `--break-system-packages`, `sudo apt install python3-yaml` ou o `.venv` do passo 1. |
| `ensurepip is not available` no venv | Falta o pacote `python3-venv`; use o caminho `--break-system-packages`. |
| `No module named 'yaml'` | O terminal não está com o venv ativo: `source .venv/bin/activate` (ou instale com `apt`). |
| `falta KIE_API_KEY no ambiente` | `export KIE_API_KEY=<SUA_CHAVE>` no mesmo terminal. |
| `kie não devolveu taskId` | O corpo da chamada não bate com a documentação atual. Compare `magi2.py pedido` com a doc do kie e ajuste `corpo()`. |
| `ffmpeg não conseguiu emendar: ...` | A mensagem traz o fim do erro do ffmpeg; confira se os arquivos abrem (`ffprobe arquivo.mp4`). |
| Rosto muda ao longo do clipe | Clipes de 5–10 s e `emendar`; mais fotos de ângulos diferentes; trava "rosto 100% como nas referências". |
| Fala cortada no fim | A trava de fim já entra sozinha; tire uma fala ou aumente a duração. |
| Duas pessoas com a mesma voz | Descreva cada voz no bloco `vozes`. |
| Texto da tela errado | Ponha a palavra entre aspas e repita nas travas; para rótulo, mande a foto. |

## 7. Próximos passos

- Trocar a via: preencher `ViaSand` (passo 9) quando a API oficial abrir para você.
- Ligar o motor a outro sistema: importe `magi2` e use `carregar()`, `validar()`, `corpo()` e `ViaKie().enviar()`.
- Quando a Sand.ai abrir os pesos, avaliar se roda local. Com 480B parâmetros, precisa de muitas GPUs; não roda num computador comum.
