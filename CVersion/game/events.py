"""Observer pattern: a small publish/subscribe event bus.

Game systems never call each other directly for things like "a zombie died".
They publish an event and whoever cares (HUD, score, sounds, network) listens.
"""
from collections import defaultdict

# Event names
ZOMBIE_SPAWNED = "zombie_spawned"
ZOMBIE_KILLED = "zombie_killed"        # zombie, killer (player id or None)
SHOT_FIRED = "shot_fired"              # player
PLAYER_DAMAGED = "player_damaged"      # player, amount
PLAYER_DIED = "player_died"            # player
ALL_PLAYERS_DEAD = "all_players_dead"


class EventBus:
    def __init__(self):
        self._handlers = defaultdict(list)

    def subscribe(self, event, handler):
        self._handlers[event].append(handler)

    def unsubscribe(self, event, handler):
        if handler in self._handlers[event]:
            self._handlers[event].remove(handler)

    def publish(self, event, **data):
        for handler in list(self._handlers[event]):
            handler(**data)
