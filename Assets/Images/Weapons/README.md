# Weapon sprites

| Weapon | In hand (top-down layer) | HUD / UI icon (side view) | Body row to use | Muzzle offset |
|---|---|---|---|---|
| M1911 | `InHand/M1911.png` | `UI/M1911_UI.png` | 0 (pistol grip) | (0, 28) |
| Ray Gun | `InHand/RayGun.png` | `UI/RayGun_UI.png` | 0 (pistol grip) | (0, 30) |
| MP40 | `InHand/MP40.png` | `UI/MP40_UI.png` | 1 (long-gun grip) | (6, 29) |
| AN-94 | `InHand/AN94.png` | `UI/AN94_UI.png` | 1 (long-gun grip) | (6, 31) |
| Remington 870 | `InHand/Remington.png` | `UI/Remington_UI.png` | 1 (long-gun grip) | (6, 31) |

![preview](preview.png)

## How the swap works

Each player sprite is two layers on the same 64 × 64 grid:

1. the **body** frame from `Assets/Images/Player/CDC_Agent_<colour>.png`, in the row for the weapon's grip;
2. the **weapon** frame from `Assets/Images/Weapons/InHand/<weapon>.png`, with the **same frame index**,
   drawn at (0, 0) on top of the body. It includes the gloves, so the hands hold the gun.

Weapon sheets have the same 7 frames as the bodies:

| Frame | 0-4 | 5 | 6 |
|---|---|---|---|
| Weapon | held (same for idle and walk) | firing: recoil + muzzle flash | dropped on the floor next to the downed body |

Changing weapon only means picking another weapon sheet (and the body row for its grip).
The finished frame rotates like before.

```python
grip_row = 0 if weapon_name in ('M1911', 'RayGun') else 1
frame = body_sheet.subsurface((i * 64, grip_row * 64, 64, 64)).copy()
frame.blit(weapon_sheet.subsurface((i * 64, 0, 64, 64)), (0, 0))
img = pygame.transform.rotate(frame, -player.get_rotation())
screen.blit(img, img.get_rect(center=player.get_position()))

# where bullets should start: the muzzle, rotated with the player
muzzle = pygame.Vector2(player.get_position()) + pygame.Vector2(6, 31).rotate(player.get_rotation())
```

The muzzle offset is in pixels from the sprite centre in the unrotated frame (facing down). The long
guns sit 6 px to the side, on the shoulder.

The `UI` icons are side views for the HUD, wall-buys or the mystery box. They are drawn at 3× pixel scale.
