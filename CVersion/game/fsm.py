"""A generic finite state machine.

States are stateless singletons: per-entity data (timers, target...) lives on
the owner, so one state object is shared by every zombie.
`update` returns the next state, or None to stay in the current one.
"""


class State:
    name = "state"

    def enter(self, owner, world):
        pass

    def update(self, owner, world, dt):
        return None

    def exit(self, owner, world):
        pass


class StateMachine:
    def __init__(self, owner, initial, world):
        self.owner = owner
        self.current = None
        self.change(initial, world)

    def change(self, new_state, world):
        if new_state is self.current:
            return
        if self.current is not None:
            self.current.exit(self.owner, world)
        self.current = new_state
        new_state.enter(self.owner, world)

    def update(self, world, dt):
        nxt = self.current.update(self.owner, world, dt)
        if nxt is not None:
            self.change(nxt, world)

    @property
    def state_name(self):
        return self.current.name
