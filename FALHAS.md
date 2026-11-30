# FALHAS — magi2

| data | o que quebrou | menor correção | prompt \| infra |
| 2026-11-30 | conferência do vigia `continua` dava "pronto" falso: o regex `youtu\.?be` casava com "YouTube" em "sem entrega no YouTube" | exigir `https://(www.)?(youtube.com/watch\|youtu.be/)` e checar "sem entrega" antes; testar o --confere antes de registrar | prompt |
|---|---|---|---|
| 2026-11-30 | `prompt_livre` saía depois das travas (LOCKS) no prompt montado | mover o bloco para logo após FORMAT + teste `test_prompt_livre_antes_das_travas` | prompt |
| 2026-11-30 | `emendar` quebrava com clipe sem áudio (traceback do ffmpeg) e com tamanhos diferentes | silêncio `anullsrc` no clipe mudo, `scale+pad` ao tamanho do 1º, erro do ffmpeg vira mensagem | prompt |
| 2026-11-30 | PLAYBOOK: `pip install --user` bloqueado no Ubuntu 24.04; arquivos sem comando para baixar | `apt`/`venv` e laço de `curl` no passo 1 (achado do revisor independente) | prompt |
| 2026-11-30 | PLAYBOOK: venv exige python3-venv (sudo); faltava link da conta/doc do kie | `--break-system-packages` como via sem sudo; links kie.ai e docs.kie.ai; limite de 15.000 no prompt | prompt |
| 2026-11-30 | PLAYBOOK: alias do .venv não chegava ao lote; quadros.ultimo sem checagem de URL | `source .venv/bin/activate` + `$PY` no lote; validar `ultimo` | prompt |
