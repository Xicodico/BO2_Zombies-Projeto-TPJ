# Lista de problemas

> **Como marcar como resolvido:** muda `- [ ]` para `- [x]` e põe o texto entre `~~` para ficar riscado.
> Exemplo: `- [x] ~~O ESC nunca dispara.~~`
> No VS Code, com a extensão *Markdown All in One*, `Alt+C` marca/desmarca a checkbox da linha onde estás.

## 1. EventHandler / InputHandler (`EventHandler.py`)

### Problemas atuais
- [ ] **`player` e `mystery_box` não estão definidos em `handleEvents`.** A função passou a receber `gameObj` (linha 89), mas o corpo ainda usa `player` (linhas 94, 117, 122, 128, 141–170) e `mystery_box` (linha 132). Só funciona se o Python encontrar uma variável global com esse nome.
- [ ] **O ESC nunca dispara.** A linha 97 compara `event.type == pygame.K_ESCAPE`, mas `K_ESCAPE` é uma tecla, não um tipo de evento. Tem de ir para dentro do ramo `KEYDOWN`: `if event.key == pygame.K_ESCAPE:`.
- [ ] **`Playing` e `Paused` só são importados dentro de `if TYPE_CHECKING:`** (linha 8), por isso o `isinstance` dá `NameError` quando o jogo corre. Tem de ser um import normal no topo.

### Para multiplayer
- [ ] **Um `InputHandler` por jogador local.** O teclado e o rato pertencem a **um só** jogador, o do computador local. **Não** se percorre a lista de jogadores do `GameObject` no `handleEvents`. Cada `InputHandler` controla um jogador por id:
  ```python
  class InputHandler():
      def __init__(self, player_id: int = 0):
          self.player_id = player_id

      def handleEvents(self, gameObj):
          player = gameObj.get_players()[self.player_id]
          ...
  ```
- [ ] **Separar o `handleEvents` em "ler" e "aplicar".**
  1. **Ler** o teclado e o rato para um dicionário, por exemplo `{"move": (1, 0), "aim": 90.0, "shoot": True, "reload": False, "interact": False}`.
  2. **Aplicar** esse dicionário ao jogador.

  Em single player, as duas partes correm no mesmo computador. Em multiplayer, cada cliente envia o dicionário ao host. O host aplica os inputs de todos (`for pid, inp in inputs.items()`), corre `gameObj.update()` e envia o estado de volta. As classes Command mantêm-se, mas escrevem no dicionário em vez de mexerem diretamente no jogador.

## 2. Render (`Render.py`)

- [ ] **O mapa inteiro é desenhado em cada frame.** Em `Render.update` (linhas 177–187), o ciclo `for x, y, image in layer.tiles()` percorre **todos** os tiles de **todas** as camadas, e todos os objetos (carros, props, luzes…), mesmo os que estão fora do ecrã. O mapa tem 84 × 88 = 7392 tiles por camada, mas só cabem cerca de 40 × 23 ≈ 920 no ecrã (1280×720 com tiles de 32 px). Mais de 85 % do trabalho é para coisas que nunca se veem.

  **Solução:** desenhar só os tiles dentro da câmara:
  ```python
  tw, th = town_map.tilewidth, town_map.tileheight
  cam = player.get_camera()
  x0 = max(0, int(cam.x // tw));  x1 = min(town_map.width,  int((cam.x + SCREEN_WIDTH)  // tw) + 1)
  y0 = max(0, int(cam.y // th));  y1 = min(town_map.height, int((cam.y + SCREEN_HEIGHT) // th) + 1)

  for layer in town_map.visible_layers:
      if isinstance(layer, pytmx.TiledTileLayer):
          for y in range(y0, y1):
              for x in range(x0, x1):
                  image = town_map.get_tile_image_by_gid(layer.data[y][x])
                  if image:
                      self.display.blit(image, (x * tw - cam.x, y * th - cam.y))
  ```
  Para os objetos, saltar os que não tocam no ecrã:
  ```python
  view = pygame.Rect(cam.x, cam.y, SCREEN_WIDTH, SCREEN_HEIGHT)
  if not view.colliderect(pygame.Rect(obj.x, obj.y, obj.width, obj.height)):
      continue
  ```
  Alternativa ainda mais rápida: desenhar as camadas de chão **uma vez** para uma `Surface` grande no arranque e, em cada frame, fazer só um `blit` da parte visível.

- [ ] **`walls`, `doors` e `perks` são recriados em cada frame** (linhas 189–192). `walls` nunca é usado aqui, e `doors`/`perks` só servem para o `if perks or doors:` antes de `draw_interactable`. Já existem no `GameObject` (`self._walls`, `self.doors`, `self.perks`), por isso devem vir de lá em vez de serem reconstruídos 60 vezes por segundo.

- [ check ] **`draw_weapon` é chamado duas vezes por frame.** Uma vez dentro de `draw_players` (linha 130) e outra em `Render.update` (linha 201). O texto da arma e as balas são desenhados a dobrar.

- [ ] **Trabalho repetido em cada frame que podia ser guardado em cache.**
  - `pygame.transform.scale` dos ícones dos perks (linha 141), apesar de terem sempre o mesmo tamanho.
  - `.copy()` mais `pygame.transform.rotate` das sprites dos zombies (linha 101) e do jogador (linha 112).
  - `font.render` dos textos do HUD (pontos, munição, wave), mesmo quando o valor não mudou.

## 3. Zombies e waves (`Zombie.py`, `States.py`)

- [ ] **Cada zombie novo carrega a imagem do disco.** `Zombie.py:10` faz `pygame.image.load(...)` no `__init__`, e `Playing.update` (`States.py:~100`) cria um zombie por frame durante a wave. Isto dá pequenos engasgos. A imagem devia ser carregada uma vez por sprite e partilhada pelos zombies.

## 4. Tiros (`ShotSystem.py`)

- [ ] **A colisão das balas com os carros rodados cria um `Vector2` por bala, por carro, por frame** (`ShotSystem.py:~248-262`). O custo é pequeno, mas cresce com o número de balas no ecrã.

## 5. Estados e menus (`States.py`, `UI/UI.py`)

- [ ] **Cada pausa cria um `PauseMenu` novo e volta a carregar as fontes.** `Paused.enter` (`States.py:53`) chama `PauseMenu()`, que faz dois `pygame.font.Font(...)`. O problema é pequeno, porque só acontece ao pausar. Mesmo assim, o menu podia ser criado uma só vez e reutilizado.
