# Zombie sprites

Three zombie types. Every sheet is one row of **7 frames**:

| Frame | 0-3 | 4-5 | 6 |
|---|---|---|---|
| Pose | walk cycle | attack | dead (corpse) |

![preview](preview.png)

| Type | Sheet(s) | Frame size | Idea |
|---|---|---|---|
| Walker | `Zombie_Walker_1.png`, `_2`, `_3` (same zombie, 3 shirt colours so hordes look less cloned) | 64 × 64 | Classic shambler: arms reaching forward, normal speed and health |
| Burned | `Zombie_Burned.png` | 64 × 64 | Charred by the lava, glowing cracks, sprinting arms: fast but fragile |
| Brute | `Zombie_Brute.png` | 80 × 80 | Huge, slow and tanky: overhead fist slam |

Suggested collision radius: Walker about 18 px, Burned about 16 px, Brute about 30 px.

* Top-down view. At **rotation 0 a zombie faces down (+y)**, the same as the players. Draw with
  `pygame.transform.rotate(frame, -rotation)` and centre it on the zombie position.
* These are not in the Tiled map. The map only gives the `zombie_spawn` points (with the `zone`
  they belong to) in the `Spawns` layer.

```python
sheet = pygame.image.load(join('Assets', 'Images', 'Zombies', 'Zombie_Brute.png')).convert_alpha()
size = sheet.get_height()                    # 64, or 80 for the Brute
frames = [sheet.subsurface((i * size, 0, size, size)) for i in range(sheet.get_width() // size)]
```
