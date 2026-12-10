---
title: "Perseguidor de linha RUSH - Dreamcast"
subtitle: "Processo de confecção"
author: "Erick Matos (IFSP, câmpus São Paulo)"
date: "Rascunho de 10/12/2026"
lang: pt-BR
---

Este documento registra como o robô perseguidor de linha RUSH - Dreamcast foi projetado e construído, etapa por etapa, para a categoria Perseguidor de Linha do 7º Torneio de Robótica do IFSP (TRIF 2026).

É um documento em andamento. As etapas já feitas estão descritas; as que faltam estão marcadas como **Pendente**, com o que deve ser registrado quando forem feitas. Os arquivos citados estão no repositório do projeto, <https://github.com/therickmatos/Perseguidor-de-linha>, com os caminhos a partir da raiz.

Medidas em milímetros. A origem das coordenadas é o centro da ventoinha, com x para a direita e y para a frente do robô.

# Introdução

## A categoria

No Perseguidor de Linha, dois robôs autônomos correm ao mesmo tempo numa pista simétrica, marcada por uma linha branca, largando de pontos opostos. Vence quem alcançar o outro ou quem permanecer mais tempo na pista (regras 2.1 e 6.2). Cada disputa é uma melhor de três, com partidas de 2 minutos, em chave de dupla eliminação (regras 5.2, 5.5 e 6.3).

O regulamento técnico do TRIF 2026 anexa na íntegra as regras do Perseguidor de Linha da RoboCore (revisão de 12/12/2023), na classe Pro. Cada robô só pode competir em uma categoria do torneio. O regulamento está em `referencias/TRIF 2026 - Perseguidor de Linha.pdf`.

## O robô

A placa do RUSH - Dreamcast é irmã da do seguidor de linha RUSH - SATURN: as duas usam o mesmo circuito e foram encomendadas juntas, em 15/11/2026. Em relação ao Saturn, a placa do Dreamcast não tem as abas dos sensores de marca, que o perseguidor não usa, e ganhou um receptor infravermelho para o módulo de partida.

## Origem do projeto: EVA-RT

O circuito, as peças impressas e o firmware partem do EVA-RT, robô seguidor de linha de código aberto da EXOTIC TEAM MX, publicado sob a licença GNU AGPL-3.0. Do EVA-RT vêm:

- o circuito da placa (pelo Saturn) e o mapa de pinos do microcontrolador;
- o firmware 1.2.2, que serviu de base para o do seguidor e, depois, para o do perseguidor;
- as peças impressas: carcaça e hélice da ventoinha, caixas de redução, aros, presilhas das varetas, bloco da vareta transversal e apoio da bateria.

A licença exige manter o crédito e a mesma licença em tudo o que for derivado. Por isso o repositório inteiro é AGPL-3.0, e cada arquivo derivado cita o EVA-RT.

# Requisitos do regulamento

Antes do projeto, as regras foram lidas para saber o que pesa no robô. A tabela resume as que mudaram alguma decisão.

| Regra | O que exige | Como o projeto atende |
|------|---------------------------|---------------------------|
| 3.2 | até 200 mm de largura, 300 mm de comprimento e 200 mm de altura | base de cerca de 100 mm de largura e barra a 107 mm do eixo das rodas: bem dentro do limite (medir no robô montado) |
| 3.3 | sucção permitida, dentro das dimensões | ventoinha sobre a base, com placa de sucção por baixo |
| 3.1.1 e 6.4 | partida e parada pelo módulo de partida, sem contato físico e sem tempo de segurança | receptor IR na placa; o robô sai no primeiro ciclo depois do comando |
| 6.5 | robô que não para com o comando de parada é eliminado | parada com freio curto, a testar antes de competir |
| 8.2.3 e 8.3 | receptor próprio só se seguir o padrão dos módulos recomendados; Bluetooth só se não for possível usar o IR | receptor KY-022, decodificado pelo firmware |
| 4.4 a 4.7 | linha branca de 19 ± 1 mm em manta preta, raio mínimo de 100 mm, até 60 m de linha, inclinação de até 5° | barra de 12 sensores, a cada 7,8 mm |
| 4.2 | o robô deve superar desníveis de até ± 3 mm nas emendas da manta | fora o esqui dos patins, que desliza na pista, as peças mais baixas ficam a 0,6 a 0,8 mm dela: conferir na pista se raspam |
| 4.8 a 4.11 | sem marcas de curva nem cruzamentos; só as duas linhas de partida, de 200 mm, em trechos retos | sem sensores de marca; ao cruzar a linha de partida, o firmware só segura o erro |
| 6.3 e 6.13 | partida de 2 minutos; sem manutenção entre rounds (troca de bateria em até 10 s) | desliga sozinho em 180 s; depois da parada, volta sozinho para "pronto" |

O regulamento não diz qual controle aciona o módulo de partida. No TRIF o controle fica com o participante, e o controle NEC que vem no kit do KY-022 foi aceito nas edições de 2024 e 2025. A seção de firmware descreve como isso foi tratado.

# Visão geral do robô

O robô tem tração diferencial, com as rodas atrás, e uma ventoinha no centro da base que suga o robô contra a pista. A barra de sensores fica à frente, presa por duas varetas de carbono longitudinais, a 107,1 mm do eixo das rodas.

| Subsistema | Componentes |
|---|---------|
| Controle | ATmega328P-AU, cristal de 16 MHz |
| Tração | 2 motores coreless 1020 com caixa de redução impressa; 2 drivers DRV8874 |
| Sucção | motor 1020 com hélice impressa, acionado pelo MOSFET AO3400A |
| Sensores | barra V1: 12 sensores QRE1113 e multiplexador 74HC4067 |
| Partida | receptor IR KY-022 (J6) |
| Alimentação | bateria LiPo 2S pelo conector XT30; regulador 78M05 |
| Interface | 2 botões, 3 LEDs de estado, console serial (J3) ou Bluetooth HC-05 (J4) |
| Estrutura | base de FR-4 de 1,6 mm; varetas de carbono de 3 mm; peças impressas em PETG e PLA |

![Diagrama de blocos da eletrônica, com os pinos do ATmega328P usados em cada ligação, conferidos na lista de ligações (netlist) do projeto da placa. Barra, receptor IR e HC-05 são alimentados em +5 V.](figuras/diagrama_blocos.png)

![Vista de cima da montagem, desenhada pela conferência 3D: base, varetas, presilhas, blocos da transversal, carcaça da ventoinha, patins e barra V1.](figuras/montagem_vista_de_cima.png)

# Projeto da placa base

## Circuito

O circuito é o do Saturn, que segue o do EVA-RT. Os blocos principais:

- **Microcontrolador:** ATmega328P-AU com cristal de 16 MHz.
- **Motores:** 2 drivers DRV8874PWPR em modo PH/EN. O resistor do IPROPI, de 910 ohms, com VREF de 2,0 V, limita a corrente de cada motor (ITRIP) em cerca de 4,9 A.
- **Ventoinha:** MOSFET AO3400A, com um diodo 1N5819 em paralelo com o motor.
- **Alimentação:** LiPo 2S pelo XT30, regulador 78M05 e dois eletrolíticos SMD de 220 µF/16 V.

| Conector | Função |
|---|---------------|
| J1 | bateria (XT30) |
| J2 | barra de sensores, 1 × 8 de 2,54 mm |
| J3 | gravação: 5 pads SMD embaixo (+5V, GND, RX, TX e DTR) |
| J4 | Bluetooth: barra fêmea 1 × 6 na ordem do HC-05 |
| J5 | ICSP: 6 pads SMD embaixo |
| J6 | receptor IR KY-022: fêmea 1 × 3, com o sinal no A5 |

Em relação ao Saturn, saem as abas dos 4 sensores de marca. O A5, que no Saturn é entrada de sensor de marca, recebe o sinal do receptor IR, e o A6 fica sem uso. Motores, ventoinha, J1 a J5 e R20 ficaram nas mesmas posições do Saturn.

## Layout

O esquemático e a placa foram feitos no EasyEDA Pro: 2 camadas, 99,8 × 58,4 mm. As duas últimas versões:

| Versão | Data | O que mudou |
|---|------|---------------------|
| v3 | 15/11/2026 | sinais de + e - e nomes do J5 na serigrafia (copiados depois para o Saturn) |
| v4 | 15/11/2026 | J6 girado para a pinagem do KY-022 e sinal rerroteado até o A5; versão encomendada |

O projeto da v4 está em `hardware/placa_base/ProPrj_RUSH - Dreamcast - v4_2026-11-15.epro`.

![Placa base v4, desenhada a partir do Gerber enviado à JLC (cores ilustrativas). A face de baixo aparece como vista por baixo: J3 deitado na borda de trás, J5 (ICSP), D1 e os resistores R20 a R22 do Bluetooth.](figuras/placa_base_v4.png)

> **A ser verificada:** a medida da placa. O registro do pedido diz 99,8 × 58,4 mm, mas o contorno do projeto e do Gerber vai de x = -50 a 50 e de y = -33 a 25,6, ou seja, 100,0 × 58,6 mm. A placa já chegou; falta medir.

## Conferência e pedido

Antes do pedido, as 156 vias do projeto foram comparadas com o arquivo de furação do Gerber, e o Gerber final foi comparado com o que tinha sido conferido. As duas comparações bateram.

A placa foi encomendada na JLC em 15/11/2026, junto com a do Saturn, com estas opções:

- FR-4, 2 camadas, 1,6 mm de espessura;
- acabamento HASL com chumbo, cobre de 1 oz;
- vias cobertas pela máscara (tented), via mínima de 0,3/0,45 mm;
- sem o número de pedido na placa (Remove Mark) e com teste elétrico.

O Gerber enviado está na pasta `hardware/placa_base/gerber/`.

A barra de sensores V1 é a mesma do seguidor, já existente. A espessura dela, que o Gerber não informa, foi medida: 1,6 mm. O Gerber está em `hardware/barra_v1/`.

![Barra de sensores V1, desenhada a partir do Gerber (cores ilustrativas). O multiplexador fica em cima; os 12 sensores (S0 a S11), embaixo, voltados para a pista.](figuras/barra_v1.png)

A placa já foi recebida (antes de 10/12/2026).

> **Pendente:** data de chegada, inspeção visual e fotos da placa (cima e baixo).

# Componentes e compras

A lista de componentes da placa é tirada do próprio projeto, pelo script `ferramentas/bom_epro.py`, que lê os componentes colocados na PCB. O resultado, `hardware/placa_base/BOM_v4.csv`, tem 60 componentes em 41 linhas, com o código LCSC quando há.

Fora da placa, o robô precisa de:

| Item | Quantidade | Observação |
|------------|---------|------------|
| Motor coreless 1020 | 3 | 2 nas rodas, 1 na ventoinha |
| Barra de sensores V1, montada | 1 | a mesma do seguidor |
| Receptor IR KY-022 e controle NEC do kit | 1 | ver a seção de firmware sobre o controle |
| Bateria LiPo 2S com XT30 | 1 ou mais | |
| Módulo Bluetooth HC-05 | opcional | console sem fio, na J4 |
| Vareta de carbono de 3 mm | 3 de 94 mm e 1 de cerca de 80 mm | longitudinais, transversal e traseira |
| Parafuso M2 × 6 | 12 | presilhas, caixas de redução e pés da carcaça |
| Parafuso M2 × 8 | 2 | patins |
| Porca M2 | 10 | |
| Rolamento 692ZZ | 4 | dois por aro |
| Eixos, engrenagens e pneus | 2 conjuntos | ainda não definidos |
| Filamento PETG e PLA | | |
| Cola de cianoacrilato (ou epóxi) | | travar patins e presilhas nas varetas |

Os parafusos devem ter cabeça cilíndrica ou abaulada de até 3,8 mm de diâmetro e 1,6 mm de altura, sem arruela: cabeça mais alta encosta na pista. A lista completa de ferragens, com o motivo de cada comprimento, está em `mecânica/README.md`.

> **Pendente:** registrar fornecedores, preços e o que já foi comprado.

# Peças impressas

## De onde vêm

A mecânica é a do EVA-RT. Três diferenças obrigaram a adaptar algumas peças:

1. **Base de 1,6 mm.** O EVA-RT foi feito para base de 1,0 mm.
2. **Barra V1 em vez da barra VISION do EVA-RT.** Os furos e a borda são outros, e o patim teve de ser refeito.
3. **Só PLA e PETG.** Não há filamento com fibra de carbono disponível, e as peças ficam menos rígidas.

O patim e a placa de sucção são os mesmos do seguidor, e a presilha é a mesma que o seguidor usa atrás:

- **Presilha da vareta:** sem o braço de baixo. Com o rasgo aumentado para a base de 1,6 mm, a cabeça do parafuso ficaria 0,3 mm abaixo da pista. A parede externa desce até a face de baixo da placa e encosta na borda, o que impede a peça de girar. O furo da vareta é fechado embaixo (assento), para a vareta ficar presa para cima e para baixo sem depender do aperto do plástico. É a mesma peça nas 4 posições.
- **Placa de sucção:** com um rebaixo de 4,4 mm de diâmetro em cada pé da carcaça, para a cabeça do parafuso. Sem ele, a cabeça ficaria a 0,2 mm da pista. O fundo do rebaixo, de 0,2 mm, isola a cabeça de aço das vias que ficam embaixo dela.
- **Patim da barra V1:** para barra de 1,6 mm, com o esqui que desliza na pista.
- **Caixa de redução esquerda:** espelhada da direita, porque o EVA-RT publica só um lado.

O bloco da vareta transversal ficou como no EVA-RT: no Dreamcast não há placa embaixo dele. No Saturn ele precisou de um rebaixo.

![Corte pela presilha. À esquerda, a presilha original com o rasgo aumentado para 1,6 mm: a cabeça do parafuso fica abaixo da pista. À direita, a presilha usada, sem o braço de baixo e com assento sob a vareta.](figuras/corte_presilha.png)

## Geração dos modelos

As peças adaptadas são geradas por um script em Python (`ferramentas/pecas_3d/gerar_pecas.py`, com as bibliotecas manifold3d e trimesh). A espessura da placa, as folgas e as cotas são parâmetros.

Para garantir que as medidas lidas do EVA-RT estão certas, o script reconstrói duas peças originais (o patim da barra VISION e a presilha) com os mesmos parâmetros e compara com os modelos publicados. A diferença ficou abaixo de 0,1 mm³, em peças de 224 e 112 mm³. Só então ele grava os modelos adaptados.

Os modelos para imprimir ficam em `mecânica/stl/`, separados por filamento em `mecânica/stl/PETG/` e `mecânica/stl/PLA/`.

## Material

| Peças | Material | Motivo |
|------------|------|---------------------|
| presilhas, patins, bloco da transversal | PETG | braço de 1 mm apertado por parafuso e pancadas: o PLA racha |
| caixas de redução, carcaça e hélice da ventoinha | PETG | ficam encostadas em motor, que esquenta; o PLA amolece por volta de 55 a 60 °C, o PETG por volta de 80 °C |
| placa de sucção | PETG | o fundo do rebaixo tem 0,2 mm, e a cabeça do parafuso gira sobre ele no aperto: o PLA trinca |
| aros das rodas | PLA | o alojamento do rolamento precisa de medida precisa, e o PLA acerta melhor |
| apoio da bateria, bucha | PLA ou PETG | sem esforço |

## Impressão

Configuração recomendada:

- bico de 0,4 mm, camada de 0,12 a 0,16 mm, 3 perímetros ou mais, preenchimento de 100%;
- PETG seco e com retração bem ajustada: fio solto desbalanceia a hélice e impede a vareta de entrar no furo;
- presilhas, patins e bloco já estão na posição de impressão e não precisam de suporte;
- a placa de sucção vem na posição de montagem e deve ser virada no fatiador, com os rebaixos para cima, para o fundo de 0,2 mm sair na primeira camada;
- os furos das varetas saem justos de propósito; se a vareta não entrar, passar broca de 2 ou 3 mm à mão;
- imprimir primeiro uma presilha e um patim e testar na placa antes do resto; imprimir um par de patins de reserva, porque o esqui desgasta.

> **Pendente:** impressora e fatiador usados, tempo e massa de cada peça, ajustes que foram necessários e fotos das peças.

# Conferência 3D da montagem

Como nada tinha sido impresso ainda, a montagem inteira foi conferida em 3D antes, pelo script `ferramentas/pecas_3d/conferir_montagem.py`. Ele lê a base do projeto da placa (`.epro`), com furos, vias e componentes, e a barra V1 do Gerber. Depois posiciona as varetas, as peças impressas, os parafusos, as porcas, o receptor IR e os componentes da face de baixo, e calcula interferências, folgas, vias embaixo das cabeças de parafuso e a altura de cada peça até a pista.

Resultados (a saída completa está em `mecânica/conferencia/relatorio.txt`):

- a única interferência é a parede das presilhas, que entra 0,05 mm na borda da base, como a peça original no próprio EVA-RT;
- a vareta transversal passa a 0,23 mm do conector da barra (J2), e a fêmea do receptor IR (J6) fica a 0,4 mm de uma presilha: os dois conectores têm de ser soldados bem retos;
- as cabeças dos parafusos dos pés de trás da carcaça ficam sobre vias de sinal dos motores e de GND, isoladas pelo fundo do rebaixo da placa de sucção;
- a barra fica a 3,4 mm da pista e a 107,1 mm do eixo das rodas, com 63,14 mm entre o furo da frente da base e o furo da barra.

| Peça | Altura até a pista (mm) |
|---|---|
| face de baixo da base | 2,4 |
| placa de sucção | 1,8 |
| cabeça do parafuso das presilhas e das caixas | 0,8 |
| cabeça do parafuso dos pés da carcaça | 0,6 |
| cabeça do parafuso dos patins | 0,7 |
| conector de gravação (J3) deitado | 0,8 |
| face de baixo da barra V1 | 3,4 |

As alturas supõem pneu de cerca de 22 mm de diâmetro, que ainda não foi medido. Um pneu maior levanta a traseira.

![Corte longitudinal pela vareta direita: presilhas, bloco da transversal, vareta e patim com a barra V1, em relação à pista.](figuras/corte_longitudinal.png)

# Montagem

## Soldagem

Toda a soldagem, da base e da barra, vem antes da montagem mecânica. Cuidados que a conferência 3D apontou:

- cortar rente, embaixo, os terminais de J1, J2, J4 e J6 e as pontas dos fios dos motores: entre a placa e a pista sobram só 2,4 mm;
- soldar bem retos o J2 e a fêmea do J6;
- o J3 (gravação) é uma barra de pinos reta deitada, com a parte preta encostada na borda de trás da placa (y = -30); ela fica a 0,8 mm da pista, menos a solda.

> **Pendente:** ordem de soldagem, ferramentas e materiais usados, problemas e retrabalhos, fotos.

## Montagem mecânica

Ordem prevista (o passo a passo completo está em `mecânica/README.md`):

1. Passar cada vareta longitudinal pelas duas presilhas e pelo bloco da transversal.
2. Prender as presilhas na base, com a parede encostada na borda (x = ±50), por parafusos M2 × 6 de baixo para cima e a porca em cima.
3. Encaixar a vareta transversal nos dois blocos, logo atrás do J2.
4. Montar a carcaça da ventoinha com os pés de orelha para a frente, por cima da transversal, e a placa de sucção por baixo da base, com os rebaixos para a pista. Os 4 parafusos fazem rosca direto nos pés da carcaça.
5. Prender os patins nas pontas da barra e passar as varetas pelos canais.
6. Deslizar a barra até 63,14 mm entre o furo da frente da base e o furo da barra, igual dos dois lados, e apertar.
7. Depois de aprovar a distância na pista, travar patins e presilhas na vareta com cola.

Resultado esperado: varetas paralelas em x = ±48,45, barra a 3,4 mm da pista e a 107,1 mm do eixo das rodas. A distância da barra se ajusta deslizando o patim na vareta.

![Montagem do EVA-RT, usada como referência: presilhas, bloco e vareta transversal (A), orelhas da carcaça sobre a transversal (B) e patim na ponta da barra (C e D). Fotos da EXOTIC TEAM MX (EVA-RT, AGPL-3.0).](figuras/eva-rt_fotos_montagem.jpg)

> **Pendente:** fotos de cada passo; medidas reais da distância da barra, da altura da barra e do diâmetro do pneu; massa e dimensões finais do robô.

# Firmware

## Estrutura

O firmware (`firmware/perseguidor/`) é escrito para a IDE do Arduino e roda no ATmega328P a 16 MHz. É uma adaptação do firmware do seguidor, que por sua vez parte do EVA-RT 1.2.2. O mapa de pinos é o do EVA-RT, conferido na lista de ligações (netlist) do projeto da placa.

| Arquivo | Função |
|------|---------|
| `perseguidor.ino` | programa principal: espera, calibração, corrida, fim e modo de teste |
| `config.h` | pinos, barra, IR e limiares (fixos na gravação) |
| `params.h` | ganhos e velocidades (ajustáveis pelo console e gravados na EEPROM) |
| `linha.cpp` | calibração e posição da linha |
| `corrida.cpp` | largada, controle PD, reta e curva, parada |
| `ir.cpp` | decodificação do controle IR |
| `hw.cpp` | conversor A/D, multiplexador, motores, ventoinha, LEDs, botões e bateria |
| `memoria.cpp`, `console.cpp`, `estado.h` | EEPROM, comandos pela serial e variáveis compartilhadas entre eles |

A gravação é pelo J3, com a placa "Arduino Nano" ou "Arduino Uno" na IDE, conforme o bootloader do chip. Na última compilação, o programa ocupou 20,8 kB de memória de programa e 1015 bytes de RAM.

## Controle

O controle é o mesmo do seguidor:

- ciclo fixo de 1 ms, todo em ponto fixo (sem `float`), para caber no tempo;
- leitura dos 12 sensores pelo multiplexador e posição da linha pelo grupo de sensores que está sobre ela;
- controle PD sobre a posição da linha, que define a diferença de velocidade entre as rodas;
- duas velocidades: uma de curva e uma maior nas retas, com freada na entrada da curva;
- compensação do PWM pela tensão da bateria;
- se perder a linha, continua virando para o lado em que ela saiu.

Medido no simulador de AVR (simavr), o ciclo gasta em média 590 µs e no pior caso 640 µs, dentro do 1 ms.

## Partida e parada pelo controle IR

O KY-022 só demodula o infravermelho (38 kHz). Quem decodifica o comando é o firmware, por interrupção no pino do receptor.

- **Controle NEC do kit do KY-022.** É o controle aceito no TRIF em 2024 e 2025 e vem ligado de fábrica: as duas primeiras teclas da linha de cima são partida e parada. O endereço e as teclas podem ser trocados pelo console.
- **Padrão startmodule.com (protocolo RC5).** É o módulo de partida usado na RobotChallenge. Fica ligado junto com o NEC, caso o controle seja de um juiz com esse módulo.
- O JSumo MicroStart, citado no regulamento, usa protocolo Sony, que o firmware não decodifica.

Com o comando de partida, o robô sai no primeiro ciclo depois do comando, sem tempo de segurança. Com o de parada, faz uma ré curta para frear e volta sozinho para "pronto", com a mesma calibração: os rounds seguintes não precisam de nenhum botão.

Há um risco: no TRIF 2024 e 2025, a maioria das equipes usava esse mesmo controle, e todos mandam o mesmo endereço. Um aperto do controle de outra equipe pode largar ou parar o robô. O mais seguro é usar outro controle NEC, com outro endereço; a alternativa é escolher teclas menos óbvias. Os dois casos só pedem configuração no console.

## Diferenças em relação ao seguidor

| Seguidor RUSH - SATURN | Perseguidor RUSH - Dreamcast |
|---|---|
| barra e sensores de marca | só a barra |
| larga pelo botão, depois de 1 s | larga pelo controle, na hora |
| para na marca de chegada | para pelo comando de parada |
| ventoinha sobe antes de sair | rodas e ventoinha saem juntas |
| no fim, espera um botão | depois da parada, volta sozinho para "pronto" |

## Verificação no PC

Como a placa ainda não tinha chegado, o firmware foi conferido no computador. Os arquivos de controle (`linha.cpp`, `corrida.cpp` e `ir.cpp`) não dependem do Arduino e são os mesmos no robô e nos testes.

- **Simulador** (`firmware/testes/sim.cpp`): roda o controle com um robô simulado, com a barra a 107,1 mm do eixo. Testa largada, parada, curvas de raio 100 a 300 mm, linhas de partida, vários níveis de velocidade e largadas fora da linha, num circuito de perseguidor inventado dentro do regulamento e nas pistas do seguidor do TRIF 2024 e 2025, sem as marcas. O modelo dos motores é inventado: serve para conferir a lógica, não para escolher ganhos nem prever tempos.
- **Teste do IR** (`firmware/testes/teste_ir.cpp`): gera a saída do receptor com a distorção típica dos pulsos e passa pelos decodificadores, como no robô. Foram 6144 quadros RC5 e 4608 quadros NEC, todos decodificados certos. Em 20 minutos de ruído aleatório, nenhum comando de partida, parada ou programação foi gerado.

Os dois testes terminam com "tudo certo" (última execução em 10/12/2026).

> **Pendente:** gravar o firmware na placa e registrar o resultado dos testes de bancada.

# Testes e ajuste

## Bancada

Testes previstos, nesta ordem (o procedimento de cada um está em `firmware/README.md`):

| Teste | Como | Resultado |
|---------|------------------|------|
| canais da barra | console `r`: 12 canais devem variar ao passar a mão | pendente |
| sentido das rodas | ligar com um botão apertado e usar o botão 1 | pendente |
| lado da barra | console `s`: linha à esquerda dá erro negativo | pendente |
| receptor IR | console `ir`: cada tecla mostra protocolo, endereço e comando | pendente |
| parada | partida e parada pelo controle com as rodas no ar, depois no chão | pendente |
| tensão da bateria | console `?`, comparando com o multímetro | pendente |
| ventoinha | deve sugar, não soprar | pendente |
| primeira partida | no nível de velocidade 0, com a mão perto do robô | pendente |

## Pista

Ajuste previsto:

1. Só com a velocidade de curva, acertar os ganhos do PD até o robô seguir sem balançar.
2. Acertar a ré da parada: se o robô voltar para trás, diminuir; se demorar a parar, aumentar. No perseguidor isso pesa mais, porque o adversário pode vir logo atrás.
3. Subir o nível de velocidade até o limite das curvas fechadas.
4. Subir aos poucos a velocidade das retas.
5. Gravar os parâmetros na EEPROM.

> **Pendente:** valores finais dos parâmetros, tempos de volta, problemas encontrados e vídeos.

# Registro das etapas

| Data | Etapa |
|---|------------|
| até 15/11/2026 | esquemático e layout no EasyEDA Pro, versões v3 e v4 |
| 15/11/2026 | Gerber conferido; placa encomendada na JLC, junto com a do Saturn |
| até 10/12/2026 | placa recebida (data exata a registrar) |
| 17/11/2026 | firmware adaptado do seguidor e conferido no simulador; peças impressas adaptadas para base de 1,6 mm e para PLA e PETG; conferência 3D da montagem; controle NEC adotado para a partida |
| 10/12/2026 | repositório organizado; início deste documento, com as figuras da placa, da barra e o diagrama de blocos |

# Pendências

**Placa e montagem**

- data de chegada e inspeção da placa (ela já chegou);
- medida da placa, a ser verificada: 99,8 × 58,4 mm no registro do pedido, 100,0 × 58,6 mm no contorno do projeto;
- soldagem e montagem;
- sentido dos motores e da ventoinha.

**Mecânica**

- nada foi impresso ainda: toda a conferência foi em 3D;
- eixo das rodas, engrenagem de 64 dentes e pneu ainda não foram definidos;
- encaixe dos motores 1020 nas caixas de redução e na carcaça;
- comprimento da vareta traseira e posição do apoio da bateria;
- onde vai a bucha do EVA-RT (`mecânica/stl/PLA/bead.stl`) e quantas são;
- medidas reais do KY-022; o HC-05 na J4 não entrou na conferência 3D.

**Firmware**

- confirmar no robô o mapa do multiplexador, o sentido das rodas, o lado da barra, o IR, os ganhos e a freada;
- escolher o controle NEC (o do kit ou outro, com outro endereço);
- partida por Bluetooth (regra 8.3) não implementada.

# Ferramentas usadas

| Etapa | Ferramenta |
|---|------|
| esquemático e placa | EasyEDA Pro |
| fabricação da placa | JLC (JLCPCB) |
| lista de componentes | Python 3 (`ferramentas/bom_epro.py`) |
| peças impressas e conferência 3D | Python 3 com numpy, manifold3d, trimesh, shapely e matplotlib (`ferramentas/pecas_3d/`) |
| firmware | IDE do Arduino; g++ para o simulador e o teste do IR; simavr para o tempo de ciclo |
| figuras deste documento | Python 3 com shapely e matplotlib (`ferramentas/figuras_documentacao.py`) |
| este documento | Markdown, convertido para LaTeX com pandoc |

# Créditos e licença

- **EVA-RT**, da EXOTIC TEAM MX: circuito, peças impressas e firmware 1.2.2, sob a licença GNU AGPL-3.0.
- **RUSH - SATURN**, o seguidor de linha irmão: firmware e peças adaptadas que vieram para o perseguidor.
- **Regras:** RoboCore (baseadas nas da Red Universitaria RUNIBOT), aplicadas pelo TRIF 2026.
- **Módulo de partida:** padrão startmodule.com, conferido no código do módulo oficial.

Este documento e o repositório do projeto são distribuídos sob a mesma licença, GNU AGPL-3.0.

# Referências

1. EXOTIC TEAM MX. *EVA-RT*. Repositório do projeto, commit d630829. Disponível em: <https://github.com/EXOTIC-TEAM-MX/EVA-RT>.
2. ROBOCORE. *Perseguidor de Linha: regras*. Revisão de 12/12/2023. Anexado ao regulamento do TRIF 2026.
3. TRIF 2026. *Regulamento técnico: Perseguidor de Linha*. 7º Torneio de Robótica do IFSP, 2026.
4. RUSH - SATURN. *Seguidor de linha*. Repositório do projeto. Disponível em: <https://github.com/therickmatos/Seguidor-de-linha>.
5. P1RSE. *Robot sumo start module*. Repositório do projeto. Disponível em: <https://github.com/p1rse/robot-sumo-start-module>.
