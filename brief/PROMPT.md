# Veículos para um jogo de construção de cidades

Você vai criar os veículos de um jogo de construção de cidades feito em Godot 4.7.2 (Forward+, Direct3D 12, com núcleo em C++). O jogo será vendido. O jogador vê milhares de veículos de longe e também chega perto, abre a porta e olha por dentro. As pessoas do jogo entram, sentam, dirigem e saem.

Você não tem acesso ao projeto. Tudo o que precisa saber dele está aqui e no pacote `kit-veiculos.zip`, se ele veio anexado. Fale comigo em português do Brasil, com frases curtas.

## 1. O que eu quero

Qualidade de GTA 6, no mínimo, com desempenho máximo. Os carros de hoje parecem brinquedo: forma mole, frente lisa, interior vazio. A foto `photos/today.jpg` mostra o que deve ser substituído. Não quero ajuste em cima deles. Quero veículos novos, certos desde a base.

- **Forma real**: proporção, curvas e reflexos de carro de verdade. Linha de cintura, ombro, vincos, caixas de roda, para-choques, vidros rentes à lataria.
- **Exterior completo**: frisos, maçanetas, grade, entradas de ar, retrovisores, limpadores, antena, bocal de combustível, escapamento, placas, borrachas, parte de baixo, rodas, pneus com desenho, discos e pinças de freio.
- **Interior completo**: painel com instrumentos que acendem, central, volante, pedais, câmbio, bancos com costura, cintos, forros de porta, console, tapetes, teto, para-sóis, retrovisor interno e porta-malas.
- **Tudo que abre, abre**: portas, vidros que descem, capô com motor embaixo, porta-malas ou tampa traseira, caçamba, baú e portas de ônibus. Por dentro da abertura há batente, borracha, dobradiça, trinco e a espessura da porta.
- **Luzes que funcionam**: farol baixo e alto, luz diurna, lanterna, freio, terceira luz de freio, setas da frente, de trás e do retrovisor, pisca-alerta, ré, neblina, placa, luz interna e painel. Lente, refletor e guia de luz em profundidade, bonitos também apagados.
- **Movimento**: rodas giram e esterçam, volante acompanha, suspensão trabalha, limpadores andam na chuva, ponteiros se mexem.
- **Pessoas**: entram e saem pela porta certa, com a mão na maçaneta, sem atravessar a lataria. Sentadas, as mãos ficam no volante, os pés no assoalho e a cabeça abaixo do teto.
- **Personalização**: cor, tipo de pintura, rodas, interior, placa, sujeira, chuva e, nos comerciais, faixa e letreiro.
- **Ver na hora**: uma página no navegador onde eu giro o veículo, abro cada parte, acendo cada luz, troco a cor, entro com a câmera e ponho pessoas nos bancos, sem compilar nada.

## 2. Regras

1. Sem Unreal e sem nada pago.
2. Só material com licença que permita vender o jogo fechado: CC0, MIT, BSD, Apache 2.0 ou CC BY. Anote origem, licença e autor de cada coisa. Não use "uso pessoal", "não comercial" nem modelo sem licença clara.
3. **Não copie um carro real.** Nada de marca, logotipo, nome, grade ou desenho que identifique um modelo existente. Crie marcas próprias, com nomes e emblemas inventados. "Forma real" quer dizer crível, não copiada. Viaturas e ambulâncias também usam emblemas inventados.
4. Tudo funciona de verdade. Nada de porta que não abre, luz pintada ou botão sem função.
5. Me mostre imagens grandes a cada etapa, sem eu pedir. Olhe cada imagem antes, com atenção, e corrija o que estiver feio.
6. Se algo não foi testado, diga que não foi. Não invente número de desempenho.
7. Código, nomes de arquivos, nós e materiais em inglês. A página e os textos para mim em português.

## 3. Por onde começar

| Para quê | Fonte | Licença |
|---|---|---|
| Modelar, abrir vãos, assar oclusão e renderizar | Blender, por script e sem janela | Os resultados são seus |
| Couro, tecido, plástico, carpete, borracha, metal, ambientes de luz | Poly Haven e ambientCG | CC0 |
| Estudar construção, materiais e interior | `CarConcept`, em `github.com/KhronosGroup/glTF-Sample-Assets`: carro conceito com interior e portas separadas | CC BY 4.0. Os logotipos da Khronos não podem ser usados |
| Estudar divisão de portas e cabine | `vinish.dev/free-3d-models/city-and-micro-cars`: 12 carros com portas, tampa e volante separados, de 80 a 105 mil triângulos | CC BY 4.0 |
| Pessoas para testar os bancos | `reference/rider_man.glb`, `rider_woman.glb` e `rider_child.glb`, do pacote | MakeHuman CC0, Microsoft Rocketbox MIT |

Li as páginas dessas fontes, mas não abri os modelos. Olhe antes de aproveitar qualquer parte e use só o que tiver a qualidade pedida. Aviso: vários carros "CC0" gerados por IA são uma peça só, sem interior e sem portas. Não servem.

## 4. Como chegar na forma real

- **Uma superfície só.** Modele a carroceria inteira como uma malha de controle lisa (Catmull-Clark) e só depois corte portas, capô e tampas **dela**. Peça feita separada nunca alinha.
- **Vistas primeiro.** Desenhe perfil, frente, traseira e planta na escala certa e ajuste a malha às quatro. Não gere a carroceria por fatias ou por fórmula: é isso que dá cara de brinquedo.
- **Confira pelos reflexos.** Renderize com listras (zebra). Listra quebrada ou ondulada é defeito de forma, mesmo que a peça pareça boa.
- **Vãos** de 3,5 a 4,5 mm, constantes, com borda arredondada de 1,5 a 3 mm, borracha escura no fundo e espessura de chapa.
- **Rodas** ocupam a caixa de roda. Pneu com ombro, desenho e leve achatamento no chão. Aro com profundidade, e o freio aparece atrás.
- **Vidro** rente, curvo, com faixa preta na borda, espessura visível quando desce e tom próprio. Nunca espelho preto.
- **Pintura** em camadas: base, partícula metálica fina e verniz. A forma aparece no reflexo do verniz.
- **Faróis** com lente, moldura, refletor ou projetor e guia de luz. Sem isso o carro fica cego.
- **O que denuncia o falso**: canto vivo, chapa sem espessura, tudo com o mesmo brilho, janela opaca, caixa de roda vazia, carro alto demais do chão, interior liso, banco sem costura.
- **Detalhe barato**: costura, parafuso, tela, tecido e desenho de pneu vão em relevo e textura, não em triângulo. Triângulo é para silhueta, vão e curva.

## 5. Contrato com o jogo

Siga à risca. É o que faz tudo encaixar sem adaptação. Os números estão em `reference/vehicles.json`, e `make_example.py` gera um veículo de caixas que mostra cada nome no lugar certo.

**Medidas e eixos.** Metros. Y para cima. O veículo olha para +Z, a esquerda dele (lado do motorista) é +X, e a calçada fica em -X. A origem é o meio do comprimento e da largura, no chão. Os pneus tocam y = 0.

**Tamanhos.** As ruas, vagas e o trânsito foram feitos para estas medidas. Mantenha, com folga de 3 cm. A largura não conta os retrovisores, e a altura não conta o nó `roof_unit` (antena, bagageiro, giroflex, ar-condicionado).

| `base` | Comprimento | Largura | Altura | Entre-eixos | Pneu |
|---|---|---|---|---|---|
| sedan | 4,63 | 1,78 | 1,455 | 2,70 | 225/45 R18 |
| hatch | 4,015 | 1,72 | 1,47 | 2,53 | 205/50 R17 |
| suv | 4,404 | 1,855 | 1,685 | 2,636 | 235/55 R19 |
| wagon | 4,63 | 1,78 | 1,455 | 2,70 | 225/45 R18 |
| pickup | 5,325 | 1,855 | 1,815 | 3,085 | 265/60 R18 |
| van | 5,048 | 2,07 | 2,303 | 3,182 | 225/65 R16 |
| truck (baú) | 8,485 | 2,19 | 3,10 | 4,60 | 235/75 R17,5, dupla atrás |
| bus | 12,50 | 2,545 | 2,99 | 5,95 | 295/80 R22,5, dupla atrás |
| moto | 2,10 | até 0,80 | livre | 1,311 | 80/100 e 90/90 R18 |
| bicycle | 1,71 | até 0,65 | livre | 1,05 | raio de 0,329 |

O centro de cada roda está no arquivo, com folga de 1 cm. Dentro dessas medidas, a forma é livre.

**Nós que se movem**, nos arquivos `close` e `near`. Cada um tem a origem na sua dobradiça ou no seu eixo e, fechado, não tem giro nem escala.

- `wheel_fl`, `wheel_fr`, `wheel_rl`, `wheel_rr` (moto e bicicleta: `wheel_f`, `wheel_r`). Pinça de freio fora da roda.
- `door_fl`, `door_fr`, `door_rl`, `door_rr`, presas pela frente. Na van, `door_slide_r` corre. No ônibus, `door_bus_1` e `door_bus_2`, cada uma com suas folhas dentro.
- `glass_fl`, `glass_fr`, `glass_rl`, `glass_rr`: filhos da porta, descem para dentro dela.
- `hood`, e atrás `trunk`, `tailgate`, `dropgate` ou `cargo_l` e `cargo_r`, conforme o arquivo. No ônibus, `engine_lid`.
- `steering_wheel` (moto: `handlebar`), `wiper_l`, `wiper_r`, `mirror_l`, `mirror_r`.
- Abertura total, igual à do jogo: portas laterais, capô e porta-malas 66 graus. Tampa traseira, caçamba e baú 90 graus.

**Pontos**, que são nós vazios:

- `seat_driver`, `seat_front`, `seat_rear_l`, `seat_rear_c`, `seat_rear_r`; no ônibus, também `seat_01` em diante e `stand_01` em diante. O ponto é o **quadril** de quem senta. Banco virado para trás tem o nó girado 180 graus.
- `enter_driver`, `enter_front`, `enter_rear_l`, `enter_rear_r`: onde a pessoa fica em pé, no chão, para abrir aquela porta.
- `grip_l`, `grip_r`: mãos no volante, filhos dele. `light_low_l`, `light_low_r` (moto e bicicleta: `light_low`): de onde sai a luz. `plate_front`, `plate_rear`, `exhaust_1`, `cargo`.

**Encaixe das pessoas.** O jogo põe a bacia da pessoa no ponto do banco e toca um movimento pronto. `reference/seat_fit.json` traz, para cada movimento e cada corpo, onde ficam mãos, tornozelos, joelhos, olhos e limites. Medido a partir do quadril:

| Movimento | Onde | Mãos | Assoalho | Cabeça | Pés à frente |
|---|---|---|---|---|---|
| `carDrive` | motorista de carro baixo | 0,45 acima, 0,47 à frente | 0,18 abaixo | 0,82 acima | 0,86 |
| `carRide`, `carRearRide` | passageiros de carro baixo | no colo | 0,18 a 0,21 abaixo | 0,82 acima | 0,83 e 0,66 |
| `cabDrive`, `cabRide` | van, picape, caminhão e motorista de ônibus | 0,16 acima, 0,41 à frente | 0,475 abaixo | 0,82 acima | 0,65 |
| `chairSit` | passageiro de ônibus | no colo | 0,54 abaixo | 0,83 acima | 0,62 |
| `motoRide`, `motoStop` | moto | 0,24 acima, 0,56 à frente | pedaleira a 0,59; parado, pé no chão | 0,82 acima | 0,66 |
| `bikePedal`, `bikeStop` | bicicleta | 0,12 acima, 0,55 à frente | pedal; parado, pé no chão | 0,81 acima | 0,63 |

Deixe pelo menos 0,84 m livres acima do quadril. Teste com homem, mulher e criança em todos os bancos.

**Entrar e sair.** Crie os movimentos no mesmo esqueleto de 53 ossos de `reference/skeleton.json`, sem mudar nomes nem hierarquia, um arquivo `boarding.glb` por veículo. Nomes: `enter_driver_m`, `exit_driver_m` e assim por diante, com o nome do banco e `m`, `f` ou `c` no fim (homem, mulher, criança; corpos de referência 8, 0 e 14; criança não dirige). O lugar da bacia é medido nos eixos do veículo.

- `enter` começa no primeiro quadro de `idle`, em pé no ponto `enter_`, e termina no primeiro quadro do movimento sentado, com a bacia no ponto do banco. `exit` é o caminho de volta, também natural, não o mesmo filme ao contrário.
- A pessoa abre a porta pela maçaneta, abaixa a cabeça, senta, puxa as pernas e fecha. Em `vehicles.json`, diga em que segundo a porta começa a abrir e a fechar.
- Caminhão e van: sobe pelo degrau, segurando a alça. Moto e bicicleta: passa a perna por cima.

**Materiais**, com estes nomes: paint, paint_roof, glass_front, glass_side, glass_lamp, gloss_black, chrome, plastic, rubber, tyre, rim, brake, metal, fabric, leather, carpet, dash, screen, mirror, plate, sign, livery, e as luzes lamp_low, lamp_high, lamp_drl, lamp_position, lamp_tail, lamp_brake, lamp_turn_l, lamp_turn_r, lamp_reverse, lamp_fog, lamp_plate, lamp_cabin, lamp_beacon. Cada função de luz é um material só dela.

- As texturas ficam em `materials/`, **uma vez só para todos os veículos**. O `.glb` leva apenas o nome do material e, se precisar, uma imagem própria de até 2048 × 2048 com oclusão e detalhes.
- A cor da pintura muda por instância, sem trocar textura.

**Cores e ritmo das luzes**, no costume brasileiro: farol, luz diurna, ré e placa brancos; lanterna, freio e neblina traseira vermelhos; setas âmbar na frente, na lateral e atrás; faixas refletivas no caminhão. Setas a 1,5 piscada por segundo, metade do tempo acesas, todas pelo mesmo relógio. Luz azul de emergência só em polícia, bombeiros, ambulância e fiscalização de trânsito. Confira as cores no Anexo I da Resolução CONTRAN 667/2017, que eu não consegui ler. Placa Mercosul de 40 × 13 cm, e na moto 20 × 17 cm, com letras diferentes em cada veículo.

**Níveis de distância.** Cinco arquivos por veículo. Triângulos, no máximo:

| Arquivo | Até | carro | ônibus | caminhão | moto | bicicleta |
|---|---|---|---|---|---|---|
| `close.glb` | 12 m | 120 mil | 160 mil | 130 mil | 70 mil | 30 mil |
| `near.glb`, com interior | 95 m | 15 mil | 20 mil | 15 mil | 7 mil | 3 mil |
| `medium.glb` | 260 m | 2 mil | 3 mil | 2,5 mil | 1 mil | 700 |
| `far.glb` | 525 m | 300 | 600 | 400 | 150 | 300 |
| `distant.glb` | 900 m | 60 | 200 | 150 | 80 | 120 |

Nenhuma peça passa de 65.535 vértices. `near` usa no máximo 26 materiais; junte peças para gastar menos.

**`medium`, `far` e `distant`** são desenhados pelo jogo do jeito que ele já faz hoje. Por isso têm formato próprio: **uma malha, um material, sem textura**, com cor por vértice (`COLOR_0`) e duas marcas:

- `TEXCOORD_1.x` diz **que parte é**: 0 cor própria, 1 pintura, 2 farol, 3 lanterna e freio, 4 vidro, 5 letreiro, 6 teto pintado, 7 preto brilhante, 8 seta esquerda, 9 seta direita, 10 interior, 11 interior que acende à noite, 12 ré, 13 placa.
- `TEXCOORD_1.y` diz **como se move**, e `TEXCOORD_0` diz **em volta de quê**. A lista completa está em `fleet_limbs`. O principal: 0 parado, 1 roda que gira (`TEXCOORD_0` = y e z do centro), 2 porta presa pela frente (x e z da dobradiça), 4 lente da seta (x e y do meio dela), 5 capô, 6 porta-malas, 7 tampa traseira.
- Roda que esterça: `TEXCOORD_0` = y e z do centro, `TEXCOORD_1` = x do centro e o entre-eixos negativo.
- O jogo abre de uma vez tudo que tem movimento 2 ou 3. Então, nos carros, **só a porta dianteira do lado da calçada** leva o 2.
- Pintura tem cor de vértice branca; o jogo multiplica pela cor do carro. Vidro é opaco nesses níveis.

**No Godot 4.7.2**, entregue um complemento que funcione só de copiar a pasta para dentro de um projeto:

- GDScript com todos os tipos declarados e zero aviso, com os avisos tratados como erro (tipos não declarados, acesso inseguro, variável sem uso). Sem biblioteca externa e sem compilar nada.
- Shaders `.gdshader` para pintura com verniz, vidro, vidro molhado, lente de farol, pneu, interior e frota distante, com a mesma aparência da página.
- O jogo não usa física nem um nó por veículo: ele diz o lugar, o giro das rodas e o estado. Por isso o veículo de perto é um nó que se comanda assim:

```gdscript
class_name VehicleView extends Node3D
enum Lamp { LOW = 1, HIGH = 2, DRL = 4, TAIL = 8, BRAKE = 16, LEFT = 32, RIGHT = 64, REVERSE = 128, FOG = 256, CABIN = 512, BEACON = 1024 }
func setup(library: VehicleLibrary, appearance: VehicleAppearance) -> void
func pose(root: Transform3D, front_wheels: float, rear_wheels: float, steer: float) -> void  # giro das rodas e esterço, em radianos
func lamps(state: int) -> void  # soma de Lamp; LEFT + RIGHT é o pisca-alerta
func open(part: StringName, share: float) -> void  # 0 fechado, 1 todo aberto; serve para portas, vidros, capô e tampas
func weather(wet: float, dirt: float, wipers: float) -> void
func seat(seat_name: StringName) -> Transform3D
func set_level(level: int) -> void  # 0 close, 1 near, 2 medium, 3 far, 4 distant
func release() -> void
```

- `VehicleLibrary` carrega `vehicles.json` e entrega malhas e materiais prontos, sem repetir nada na memória. `VehicleAppearance` guarda modelo, cor, rodas, interior, faixa, placa e sujeira, e se salva em texto. O mesmo número de semente gera sempre o mesmo veículo.
- `near` precisa funcionar em `MultiMesh` ou com partes repetidas por instância: pode haver dezenas ao mesmo tempo.
- Farol de verdade (luz que ilumina a rua) só nos mais próximos. Nos outros, brilho e mancha no chão, baratos.

**Metas de desempenho**, para uma RTX 3060 em 1920 × 1080: um veículo em `close` com interior e portas abertas em até 0,6 ms; 60 em `near` em até 1,5 ms; 3.000 de `medium` a `distant` em até 1,0 ms; até 350 MB de memória de vídeo para todos os modelos. Se você não tiver placa de vídeo, não invente a medida: entregue a contagem de triângulos, desenhos e megabytes, e uma cena que mede na minha máquina.

## 6. O que entregar

```
vehicles/
  vehicles.json            modelos, partes que abrem, cores, faixas, tempos de porta, licenças
  models/<id>/close.glb near.glb medium.glb far.glb distant.glb boarding.glb
  materials/               texturas compartilhadas e materials.json
  addons/vehicles/         complemento do Godot, com os shaders
  demo/                    cena do Godot com todos os veículos, pessoas entrando e a medição
studio/                    a página do navegador, com o gerador
docs/HOW_TO_ADD.md         como criar um veículo novo
```

Cada veículo em `vehicles.json` tem `id`, `base` (um da tabela), `name`, `brand` e `parts`, a lista do que abre ou se move, com `node`, `moves` (hinge, slide, wheel ou steer), `axis`, `open_deg` ou `open_m` e `seconds`. Em `licences`, cada item tem `what`, `source`, `licence` e `holder`.

**Ordem dos modelos:**

1. Um **hatch** completo, de ponta a ponta. Me mostre e espere eu ver.
2. sedan, suv, pickup, van e wagon.
3. moto, bicycle, bus e truck.
4. Um segundo desenho para sedan, hatch, suv e moto, para a rua não ter só carros iguais.
5. Serviços, sempre nas medidas de uma `base`: táxi (sedan), viatura (suv), ambulância e escolar (van), bombeiros e coleta de lixo (truck).
6. Por último, se sobrar tempo, o vagão de trem e bonde de `rail_car`.

## 7. Como trabalhar

1. Veja primeiro o que o seu ambiente tem: internet, Python, Blender, Godot, navegador sem janela e placa de vídeo. Me diga em poucas linhas o que falta e como vai contornar. Se um endereço for bloqueado, diga qual e siga com o resto.
2. No primeiro carro, me mostre nesta ordem: a forma sem cor e com listras; a forma com vãos, vidros e rodas; pintura e luzes; interior; portas abertas; pessoas. Corrija a forma antes de pôr detalhe.
3. Monte um gerador que reaproveite o que é comum: rodas, bancos, volantes, lentes, borrachas, materiais e níveis de distância. Assim o segundo carro sai rápido.
4. Salve o trabalho a cada etapa pronta, para nada se perder se a sessão acabar.
5. Se faltar tempo ou espaço, entregue menos veículos completos, nunca muitos pela metade. Diga o que ficou de fora.

**Imagens que quero ver de cada veículo:** três quartos de frente e de trás, perfil, listras, frente de perto com farol aceso, roda de perto, interior visto do banco de trás e da porta aberta, tudo aberto, motorista e passageiros sentados, alguém entrando, noite com freio e seta, chuva, e uma rua com 60 veículos.

## 8. Quando está pronto

- `python check_vehicles.py vehicles` termina com "no fault".
- A pasta `vehicles/` abre em um projeto vazio do Godot 4.7.2 sem erro nem aviso, e a cena de demonstração abre as portas, acende as luzes e põe pessoas dentro. Se não puder rodar o Godot aí, diga claramente que isso não foi testado.
- Você olhou todas as imagens pedidas e nenhuma mostra reflexo quebrado, vão torto, porta que atravessa a lataria, vidro que não some ao descer, roda que encosta na caixa, mão fora do volante, cabeça no teto ou parte vazia ao abrir.
- Trocar de nível de distância não muda a cor, o tamanho nem a silhueta de um jeito que se note.
- As licenças estão completas, e nenhum veículo lembra um modelo real.

No fim, me diga em poucas linhas: o que está pronto, o que não foi testado e o que falta.
