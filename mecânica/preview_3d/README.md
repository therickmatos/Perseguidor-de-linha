# Preview 3D do RUSH - Dreamcast v4

Modelo 3D do perseguidor montado, para mostrar o projeto (professor, divulgação). É o mesmo preview do seguidor RUSH - SATURN ([`therickmatos/Seguidor-de-linha`](https://github.com/therickmatos/Seguidor-de-linha)), refeito com a placa e as peças do Dreamcast. **Não substitui a conferência de `mecânica/conferencia/`**: as medidas e folgas continuam valendo de lá.

![As 4 vistas](rush_dreamcast_4_vistas.jpg)

| Arquivo | O que é |
|---|---|
| `rush_dreamcast_v4.glb` | modelo completo (glTF binário, em metros, +y para cima). Abre no Visualizador 3D do Windows, no Blender ou em qualquer visualizador de glTF |
| `index.html` + `pecas.json` | visualizador interativo: girar, vistas, lista de peças, vista explodida e cores por material. Precisa de um servidor local (`python3 -m http.server` dentro desta pasta e abrir `http://localhost:8000`); aberto direto do disco, o navegador bloqueia a leitura do `.glb` |
| `vista_*.jpg` | figuras tiradas do visualizador (`figuras_3d.py`) |
| `rush_dreamcast_4_vistas.jpg` | as 4 vistas numa imagem só, sem textos (perspectiva, explodida por material, cima e baixo) |

## O que entra
- Base v4 e barra V1 com a textura tirada do Gerber (cobre, máscara verde, serigrafia, furos). A cor da máscara é a padrão da JLC (o pedido não especifica outra).
- Peças impressas e ferragens nas posições do `conferir_montagem.py` (barra a 63,14 mm entre furos, L = 107,1 mm), pista 4,0 mm abaixo da face de cima da base:
  - as 4 presilhas iguais, o bloco da transversal (`barilla_connection` do EVA-RT, como está), os patins e a placa de sucção com rebaixo;
  - parafusos e porcas como em "Ferragens" do `mecânica/README.md`: M2 × 6 nas presilhas e nos pés da carcaça, M2 × 8 com porca nos patins. Nas caixas de redução aparece só a cabeça, por baixo da base, como na conferência.
- Caixas de redução, motores 1020, pinhões 11T, rodas, carcaça, suporte e hélice da ventoinha, vareta traseira com os apoios da bateria e o XT30 macho da placa (J1).
- Receptor IR KY-022 em pé na fêmea da J6, com as medidas típicas do módulo usadas na conferência (não medidas): placa de 15 × 18,5 mm a 1,5 mm acima da fêmea e o receptor saindo ~6 mm de uma das faces. Fica dentro do envelope que a conferência usa para ele.
- Componentes das duas placas com os modelos 3D da biblioteca oficial do KiCad (STEP). QRE1113GR, botões, XT30 e o KY-022 não existem lá e foram desenhados no script. Cada componente é encaixado nos pads pelo próprio script (giro e deslocamento que põem os terminais nas aberturas da máscara).
- Fios dos motores, desenhados à mão. O fundo é preto liso (sem a linha da pista), na altura da pista.

## Ilustrativo (não decidido no projeto)
- **Rodas:** o perseguidor ainda não definiu eixo, engrenagem e pneu (`mecânica/README.md`, "Não conferido"). Entram as do seguidor: pneu StickyMAX Ø22 × 15 da RoboCore no aro do EVA-RT, engrenagem de 64 dentes (módulo 0,3) de resina, eixo M2 × 30 e 2 buchas (`bead.stl`) por roda.
- **Receptor IR:** desenhado com a lente para fora do robô (−x). O lado real depende de como o módulo encaixa na J6; para virar para a ventoinha, `KY022_PARA_FORA = False` em `modelo_3d.py`.
- **Bateria:** fica fora do preview, porque a posição dela ainda está em aberto. Para mostrar, `MOSTRAR_BATERIA = True` em `modelo_3d.py` (com as medidas da GNB 350 mAh do seguidor, apoiada nos dois `battery_holder` sobre a vareta traseira, com o XT30 fêmea encaixado na J1 e os fios até ela).
- Cores das peças impressas, cabo da J2 até a barra (não modelado) e módulo Bluetooth na J4 (não modelado).

## Refazer
Na raiz do repositório, com `pip install -r ferramentas/pecas_3d/requisitos.txt`:
```bash
python3 ferramentas/pecas_3d/modelo_3d.py
```
Na primeira vez ele baixa os STEP do KiCad (gitlab.com/kicad/libraries/kicad-packages3D) para a pasta modelos_kicad, ao lado do script (fora do git, criada na primeira vez).

As figuras (`vista_*.jpg` e `rush_dreamcast_4_vistas.jpg`) saem do visualizador, num Chromium sem janela. Depois do `modelo_3d.py`, com `playwright install chromium` feito uma vez:
```bash
python3 ferramentas/pecas_3d/figuras_3d.py
```
Cada vista leva de 30 s a alguns minutos, porque o WebGL roda por software. Para mudar enquadramento ou vistas, editar a lista `VISTAS` no script (os comandos são as funções `vista()`, `setExplode()` e `setMaterial()` do `index.html`). `--so-montar` refaz só a imagem 2×2 com as `vista_*.jpg` que já existem; `--three` e `--chromium` servem para rodar sem acesso ao CDN do three.js ou com outro Chromium.

Nova versão da placa: trocar `GERBER_BASE`, `BOM_BASE` e `GLB` no `modelo_3d.py` (e o nome do `.glb` no `index.html` e no `figuras_3d.py`).

Créditos: STL do EVA-RT © EXOTIC TEAM MX (AGPL-3.0); modelos 3D do KiCad sob CC-BY-SA 4.0 com a exceção de uso em projetos.
