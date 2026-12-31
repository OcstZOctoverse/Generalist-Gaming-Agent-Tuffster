import io, time
from PIL import Image
from gga.protocol import Action
from actions import OPTIONS, QUESTION

REPLY_SECONDS = 1.25

class Agent:
    def __init__(self, model):
        self.model = model
        self.last_action = 'none'
        self.probability = 0
        self.thought_s = 0

    def step(self, obs, tools):
        start = time.time()
        frame = Image.open(io.BytesIO(obs.image)).convert('RGB')
        frame.thumbnail((768, 768))
        state = (f"Brief: {obs.info['description']}\nControls: {obs.info['controls']}\n"
                 f"Previous action: {self.last_action}")
        probabilities = self.model.predict([{'state': state, 'question': QUESTION, 'images': [frame]}])[0]
        best = max(range(len(OPTIONS)), key=probabilities.__getitem__)
        self.last_action, target = list(OPTIONS.items())[best]
        self.probability = probabilities[best]
        self.thought_s = time.time() - start
        time.sleep(max(0, REPLY_SECONDS - self.thought_s))
        if target is None:
            return Action('wait', {'duration_ms': 1, 'release_inputs': True})
        if isinstance(target[0], str):
            return Action('sequence', {'steps': [{'keys': [], 'duration_ms': 50}, {'keys': target, 'duration_ms': 0}]})
        x, y = target
        return Action('click', {'x': round(x * (obs.info['width'] - 1)), 'y': round(y * (obs.info['height'] - 1))})
    