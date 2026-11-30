# FALHAS — magi2

| data | o que quebrou | menor correção | prompt \| infra |
|---|---|---|---|
| 2026-11-30 | `prompt_livre` saía depois das travas (LOCKS) no prompt montado | mover o bloco para logo após FORMAT + teste `test_prompt_livre_antes_das_travas` | prompt |
