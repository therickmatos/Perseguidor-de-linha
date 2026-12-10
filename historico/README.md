# Histórico

O perseguidor não tem material antigo guardado aqui: a placa encomendada (v4) está em `hardware/placa_base/`, e a v3 ficou no estudo de caso do repositório do seguidor. Esta pasta lista só os branches.

## Branches no GitHub (conferido em 10/12/2026)
O branch principal é o `main`. Até 17/11 ele estava parado em 15/11 (`7c6843f`, placa encomendada), e o trabalho seguia em `claude/eager-fermi-x961wa`. Em 17/11 o `main` avançou, só por fast-forward, até incluir os dois branches abaixo.

Apagar um branch no GitHub tem volta: a página "Branches" mostra "Restore" logo depois.

Já estão inteiros no `main`, então dá para apagar sem perder nada:
- `claude/eager-fermi-x961wa`: firmware (`firmware/perseguidor/`, simulador e teste do IR), primeira versão de `mecânica/` e das ferramentas 3D, barra V1 de 1,6 mm, regulamento do TRIF 2026 e controle NEC (17/11).
- `claude/elegant-carson-hgloag`: mecânica para imprimir só em PLA e PETG (presilha com assento, placa de sucção com rebaixo, `mecânica/stl/PETG/` e `mecânica/stl/PLA/`) e a reorganização de 17/11.

Em 10/12/2026 os dois ainda existem no GitHub e continuam sem nada que falte no `main` (último commit: `a963af6` e `74b8a2b`, os dois no `main`). O Erick aprovou apagar os dois nessa data. A sessão do Claude não tem permissão para apagar branches no GitHub, então o Erick vai apagá-los pela página "Branches". Depois disso, tirar os dois desta lista.

Em andamento:
- `claude/confident-darwin-pcd6is` (10/12): organização do repositório (dependência das ferramentas 3D fixada, licença no `perseguidor.ino`, índices) e início do documento de confecção (`documentacao/`), com as figuras da placa, da barra e o diagrama de blocos (`ferramentas/figuras_documentacao.py`). Enquanto não entrar no `main`, é o único branch com algo que falta nele.

No repositório do seguidor há mais dois branches com versões antigas do perseguidor (`ccr-0f7dfdf7-6w0a8n`, de 11/11, e `claude/bold-carson-hbu2ra`, de 15/11). Os dois foram superados por este repositório e estão listados no [`historico/README.md` do seguidor](https://github.com/therickmatos/Seguidor-de-linha/blob/main/historico/README.md).
