# Prompt: continuar os veículos do jogo

Cole este texto numa sessão nova, junto com este pacote aberto na pasta de trabalho.

---

Você vai continuar um trabalho em andamento: os veículos de um jogo de construção de cidade em **Godot 4.7.2** (Forward+, D3D12, núcleo em C++), que **será vendido**. A meta é qualidade de GTA 6, no mínimo, com desempenho máximo.

Leia primeiro, nesta ordem:

1. `brief/PROMPT.md`: o pedido original inteiro. Ele continua valendo.
2. `docs/BOARDING.md`: como funciona o código dos movimentos, os comandos e as gravações que já temos.
3. As imagens de `docs/boarding-state/`, **uma por uma, em tamanho grande**. Elas mostram os erros de hoje.

## Como trabalhar comigo

- Fale em português do Brasil, com frases curtas. Código, arquivos, pastas e documentos ficam em inglês.
- Não invente: nem número, nem teste, nem enfeite que eu não pedi. O que não foi testado, diga que não foi.
- **Olhe cada imagem sozinha, grande, de pelo menos dois ângulos, antes de dizer que está bom.** Eu já vi corpo atravessando e se deformando em imagens que me mandaram como certas. Folha com quadros pequenos não serve para conferir.
- O número do teste não prova nada sozinho. Se a imagem mostra erro, está errado.
- Mostre imagens grandes e um vídeo curto sem eu pedir.
- Use movimentos prontos, de biblioteca. Não faça movimento de gente à mão.
- Licença não me preocupa. Precisa ser grátis e completo. Mesmo assim, anote a origem. Nada pago, nada de Unreal, nenhum carro ou marca real copiado.
- Não fique horas mexendo no mesmo ponto sem mostrar nada. Rode em paralelo o que puder.

## O que está pronto e não se mexe

- Os 30 modelos, com carroceria, materiais, luzes e níveis de distância. A forma externa fica como está.
- O helicóptero e o avião leve ficam **como estão**. O redesenho foi cancelado por mim.
- A página, a biblioteca para Godot, os shaders e a demo.
- Os verificadores passam: `check_vehicles.py` (18 veículos) e `check_transport.py` (12 veículos).

Esses verificadores olham nomes, medidas e contrato. Eles **não** veem se uma pessoa atravessa o carro.

## O que está errado hoje

**1. As pessoas sentadas não cabem direito nos bancos.** Isso aparece o tempo todo, não só no embarque.

- Picape (`caure_lavra`): a cabeça e as costas do motorista atravessam o encosto. É o pior caso. Veja `seated_pickup_driver.jpg`. A medição mostra o mesmo nos outros três bancos dela.
- Hatch, sedãs, perua e SUV: as costas afundam até 7 cm, o joelho direito corta o aro do volante e a ponta dos pés entra no piso ou nos pedais. Veja `seated_hatch_driver.jpg`.
- Van: afunda cerca de 4 cm no encosto. As panturrilhas entram na frente do assento: até 7 cm nos adultos, 10 cm na criança.
- Caminhões, ônibus, motos e bicicleta: esta medida do banco ainda não foi feita. Em duas das motos, as coxas entram de 3 a 7 cm no tanque.

**2. Os movimentos de entrar e sair que estão em `vehicles/` são os antigos, feitos à mão, e estão errados.** Pelo teste antigo, que ignora mãos, banco, volante e painel, 224 dos 232 cortam a lataria em mais de 1 cm. Todos precisam ser trocados.

**3. Os movimentos novos, de gente real gravada, ainda não estão prontos.** Só o motorista do hatch foi trabalhado a sério, e ele ainda tem erros. Nada disso entrou em `vehicles/`.

Entrando (`enter_*.jpg`):

- 2,0 s: a mão esquerda fica aberta no ar, sem segurar a porta. O braço direito dobra errado e a mão some dentro da lateral traseira.
- 2,7 s: os dedos da mão direita entram no encosto. A cabeça corta a moldura da porta.
- 3,0 a 3,5 s: o tronco dobra perto de 50°, quase deitado, com o rosto no volante. Na gravação são 32° a 40°.
- 4,2 s: continua curvado demais, e a mão esquerda atravessa o forro da porta.

Saindo (`exit_*.jpg`):

- 1,4 s: os dedos da mão esquerda furam a porta e aparecem do lado de fora.
- 1,8 s: o tronco desaba, a mão quase toca o chão e o braço atravessa a perna.
- 2,2 a 2,5 s: a mão e o antebraço esquerdos entram na coluna e na porta traseira. O quadril entra no banco. A roupa rasga na axila.

## Por que não deu certo até agora

Não repita estes erros:

1. O teste ignorava banco, volante, painel e mãos, e o resultado dele foi tomado como verdade.
2. As imagens foram conferidas em quadros pequenos.
3. O corretor automático (`settle.py`) resolvia as batidas dobrando a coluna. A gravação pura é natural. **Quem deforma é o ajuste.**
4. O embarque foi ajustado sobre bancos em que a pose final já estava enterrada.
5. O trabalho foi espalhado por toda a frota antes de um único caso ficar certo.

## O trabalho, nesta ordem

### Etapa 1. Bancos, volante e piso

Faça o interior servir à pose sentada do kit. A pose e o ponto `seat_` não mudam. Quem se move é o meu interior: encosto, assento, aro do volante, pedais e piso. Comece pela picape e pelo hatch.

Pronto quando homem, mulher e criança (criança não dirige) estiverem sentados **sobre** o banco, com no máximo 2 a 3 cm de espuma apertada, sem perna no volante e sem pé no piso.

### Etapa 2. Um caso perfeito: motorista do hatch, homem, entrar e sair

1. Olhe a gravação pura: `boarding_frames.py recording`.
2. Olhe ela só encaixada no carro, sem corretor: `boarding_try.py ... --bare`.
3. Acerte primeiro **o caminho e o tempo do quadril**: altura, distância e a hora de passar pelo vão. Depois os pés. Depois as mãos na maçaneta, na porta e no puxador, com o punho virado para a superfície e os dedos em volta dela.
4. Só então use o corretor, para sobras de poucos centímetros. O tronco não pode sair mais que uns 10° da gravação. Se precisar de mais que isso, o caminho está errado, não a coluna.
5. Se em duas tentativas o corretor não resolver, **abandone o corretor**. Faça o ajuste direto sobre a gravação, no Blender (`bpy` já é usado aqui), com alvos para mãos e pés.

Mostre-me o vídeo e os quadros grandes. **Espere a minha aprovação antes de seguir.**

### Etapa 3. O resto do hatch, depois os outros

Passageiro e bancos de trás, homem, mulher e criança. Depois sedãs, perua, SUV e picape. Depois van e caminhões. Depois ônibus. Mostre cada família antes de passar à próxima.

### Etapa 4. Motos e bicicleta

A busca feita até agora não achou gravação grátis e sem login de alguém montando ou descendo de moto ou bicicleta. Procure de novo, rápido. Há um pacote grátis na loja da Unity que diz ter isso ("Motorcycle Interaction Animset FREE", de SpectraMotions), mas exige conta, e ninguém conferiu o conteúdo. Se for o caminho, peça que eu baixe. Se nada servir, me diga claramente e pergunte. Não faça à mão sem falar comigo.

### Etapa 5. Entrega

Grave `boarding.glb` e os tempos, mova os pontos `enter_` junto, atualize `vehicles.json` e `LICENCES.md`, rode os dois verificadores, importe numa cópia vazia do Godot 4.7.2 sem erro nem aviso, atualize a página e gere o zip.

## Quando um movimento está aprovado

Confira 10 quadros por segundo, um quadro por vez:

- Nada do corpo atravessa porta, coluna, teto, banco, volante, painel, console ou piso.
- Mãos e dedos também não. A mão que segura toca a peça e fecha em volta dela.
- Nenhum braço atravessa o próprio corpo ou a própria perna.
- Ombro, cintura, cotovelo, punho e joelho dobram como os de uma pessoa. Sem membro esticado, torcido ou amassado.
- O pé de apoio não escorrega nem entra no chão.
- A porta só se move enquanto a mão a leva.
- Começa em pé no ponto `enter_` e termina exatamente na pose sentada do kit.

## O que ainda não foi testado

Desempenho em placa de vídeo real, D3D12 no Windows e celular. Nunca houve placa de vídeo disponível. Não invente número de desempenho.
