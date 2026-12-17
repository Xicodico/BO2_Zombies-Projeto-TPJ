class FSM:
    def __init__(self, initial, transitions, actor):
        self.current = initial
        self.transitions = transitions
        self.actor = actor
        self.current.enter(self.actor)

    def change(self, target):
        if target is self.current:
            return
        self.current.exit(self.actor)
        self.current = target
        self.current.enter(self.actor)

    def tick(self, event):
        target = self.transitions.get(
            (self.current, event)
        )
        if target is not None:
            self.change(target)

        self.current.update(self.actor)

