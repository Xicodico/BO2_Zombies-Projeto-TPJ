class Animation():
    def __init__(self, frames, fps=10):
        self._frames = frames
        self._frame_index = 0
        self._frame_timer = 0
        self._frame_time = 1/fps

    def update(self):
        raise NotImplementedError

class PlayerAnimation(Animation):
    def __init__(self, frames, row=0, fps=15):
        super().__init__(frames, fps)
        self._row = row
        self._shotTime = None

    def update(self, dt):
        self._frame_timer += dt
        if self._frame_timer >= self._frame_time:
            self._frame_timer -= self._frame_time
            self._frame_index = (self._frame_index + 1) % len(self._frames)

    def reset(self):
            self._frame_index = 0
            self._frame_timer = 0

    """ def shoot_anim(self, dt, shot):
        if(shot == True and self._shotTime == None):
            self._shotTime = dt
            self._frame_index = 5 """

    
    def set_frame(self, index):
        self._frame_index = index

    def image(self):
        return self._frames[self._frame_index]

class ZombieAnimation(Animation):
    def __init__(self, frames, row=0, fps=15):
        super().__init__(frames, fps)
        self._row = row
        self._shotTime = None

    def update(self, dt):
        self._frame_timer += dt
        if self._frame_timer >= self._frame_time:
            self._frame_timer -= self._frame_time
            self._frame_index = (self._frame_index + 1) % len(self._frames)

    def set_frame(self, index):
        self._frame_index = index

    def image(self):
        return self._frames[self._frame_index]
    

    