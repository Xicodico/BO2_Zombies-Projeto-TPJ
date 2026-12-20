# Player sprites (CDC agents)

Same hazmat-suit agent for every player. Only the suit colour changes:

| Player | Sheet |
|---|---|
| 1 | `CDC_Agent_Yellow.png` |
| 2 | `CDC_Agent_Orange.png` |
| 3 | `CDC_Agent_White.png` |
| 4 | `CDC_Agent_Blue.png` |

![preview](preview.png)

The body has **no weapon**. The gun is a separate layer from `Assets/Images/Weapons/InHand/` drawn on top
(see `Assets/Images/Weapons/README.md`), so any player can hold any gun.

Each sheet has **2 rows × 9 frames, 64 × 64 px** each:

* **Row 0, pistol grip**: both hands together in front (M1911, Ray Gun).
* **Row 1, long-gun grip**: one hand on the grip, one on the fore-end (MP40, AN-94, Remington).

| Frame | 0 | 1-4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|
| Pose | idle | walk cycle | shoot (arms recoil) | downed, on the back waving for help | dead (limp, cracked visor, blood pool) | downed, crawling face down (faces +y like the others, so it can rotate while crawling) |

Frames 7 and 8 are the same in both rows. Weapon sheets still have 7 frames, so draw frames 7 and 8 without a weapon layer.

* Top-down view. The body is about 40 px wide, which matches `PLAYER_RADIUS = 20`.
* At **rotation 0 the agent faces down (+y)**. That is the same convention as `Player.get_rotation()`
  and the triangle in `Render.py`, so draw with `pygame.transform.rotate(frame, -rotation)` and centre
  the result on the player position.
* These are not in the Tiled map. Players move, rotate and animate at runtime, so the game loads them.
  The map only says where they start: the `Spawns` layer has `player_spawn` points with `player` = 1-4.
