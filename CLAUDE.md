# CLAUDE.md — magi2

Kit para gerar vídeo com o MAGI-2 (Sand.ai). Leia `PROMPTS.md` (como escrever) e `FONTES.md` (o que se sabe) antes de montar um pedido.

- **Nenhuma chamada de API sem autorização explícita do Nei** para aquele serviço e finalidade (regra dura do `~/.claude/CLAUDE.md`). `magi2.py pedido` e `enviar` sem `--sim` não gastam nada; `enviar --sim` só com o OK dele.
- Chave do kie: `~/projetos/wifi/.env` (`KIE_API_KEY`), carregada em runtime, nunca impressa nem copiada.
- Testes: `python3 -m unittest discover -s tests` (sem rede). Mudou o motor → teste junto.
- Commits: autor `inematds <inematds@gmail.com>`. MP4/PNG de produção ficam em `~/projetos/output/magi2/`, nunca no repo.
- Mudou o fluxo → atualizar `README.md` (seção do processo), `PLAYBOOK.md` e o guia no mesmo commit.
- Falha corrigida → uma linha no `FALHAS.md`.

## Lessons
