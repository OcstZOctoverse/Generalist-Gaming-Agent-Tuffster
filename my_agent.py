import random #for the time being

from gga.protocol import Action #this is provided by stuff in the notebook


KEYS = ['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown', 
        'Space', 'Enter', 'w', 'a', 's', 'd'] #idk if I need wasd as well


def available_tools(tools):
    available_list = set()

    for tool in tools or []:
        name = tool.get('name') if isinstance(tool, dict) else getattr(tool, 'name', None)
    
        if name:
            available_list.add(name)

    return available_list


    
class Behavior: #random for the time being. Also is there a better name, like that means decision making idk

    def __init__(self, seed=0):
        self.seed = seed

        self.on_start()


    def on_start(self):
        self.rng = random.Random(self.seed)


    def choose(self, observation, tools): #observation not used yet because nothing being observed yet, goes for everything that takes observation but doesn't use it
        tools_available = available_tools(tools)

        #weights stuff and other stuff goes here

        options = [('key', 0.5, 'sequence'),
                   ('click', 0.3, 'click'),
                   ('wait', 0.1, 'wait'),
                   ('skip', 0.1, 'skip')]

        options = [(type_input, weight) for type_input, weight, tool in options
                   if not tools_available or tool in tools_available] or [('skip', 1.0)]

        type_inputs, weights = zip(*options)
        type_input = self.rng.choices(type_inputs, weights)[0]

        if type_input == 'key':
            return {'type_input': 'key', 'key': self.rng.choice(KEYS),
                    'duration_ms': self.rng.random.randint(1, 500)}
        if type_input == 'click':
            return {'type_input': 'click', 'x': self.rng.random(), 'y': self.rng.random()}
        return {'type_input': type_input}

class Agent:

    def __init__(self):
        self.behavior = Behavior(seed=0)
        self.time_elapsed = None
        self.turns_taken = 0


    def do_new_game_stuff(self, observation): #by 'stuff' I mean check if there's a new game and then reset stuff
        local_time_elapsed = observation.elapsed_s

        if self.time_elapsed is None or local_time_elapsed < self.time_elapsed:
            self.behavior.on_start()
            self.turns_taken = 0

        self.time_elapsed = local_time_elapsed


    def step(self, observation, tools): #tools being actions the agent can take
        try:
            self.do_new_game_stuff(observation)
            self.turns_taken += 1
            return self.act(self.behavior.choose(observation, tools), observation)
        except Exception:
            return Action('skip', {})


    def act(self, choice, observation):
        type_input = choice['type_input']
        
        if type_input == 'key':
            return Action('sequence', {'steps': [
                {'keys': [choice['key']], 'duration_ms': choice['duration_ms']}]})
        if type_input == 'click':
            w, h = observation.info['width'], observation.info['height']
            return Action('click', {'x': int(choice['x'] * (w - 1)),
                                    'y': int(choice['y'] * (h - 1))})
        if type_input == 'wait':
            return Action('wait', {'duration_ms': 200, 'release_inputs': True})
        return Action('skip', {})
#perhaps I should learn better formatting
