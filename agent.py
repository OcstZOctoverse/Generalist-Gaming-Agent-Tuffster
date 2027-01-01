import random #for the time being

from gga.protocol import Action #this is provided by stuff in the notebook


KEYS = ['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown', 
        'Space', 'Enter', 'w', 'a', 's', 'd'] #idk if I need wasd as well

class Behavior: #random for the time being. Also is there a better name, like that means decision making idk

    def __init__(self, seed=0):
        self.seed = seed

        self.on_start()


    def on_start(self):
        self.rng = random.Random(self.seed)


    def choose(self, observation): #observation not used yet because nothing being observed yet, goes for everything that takes observation but doesn't use it
        rn = self.rng.random() #rn meaning random number ahaha
        
        if rn < 0.5:
            return {'kind_input': 'key', 'key': self.rng.choice(KEYS),
                    'ms': self.rng.choice(random.randint(1, 500))}
        if rn < 0.8:
            return {"type_input": "click", "x": self.rng.random(), "y": self.rng.random()}
        if rn < 0.9:
            return {"type_input": "afk"}
        return {"type_input": "skip"}



class Agent:

    def __init__(self):
        self.behavior = Behavior(seed=0)
        self.time_elapsed = None
        self.turns_taken = 0


    def do_new_game_stuff(self, observation): #by "stuff" I mean check if there's a new game and then reset stuff
        local_time_elapsed = observation.seconds_elapsed

        if self.time_elapsed is None or local_time_elapsed < self.time_elapsed:
            self.behavior.on_start()
            self.turns_taken = 0

        self.time_elapsed = local_time_elapsed


    def turn(self, observation, tools): #tools being actions the agent can take
        try:
            self.do_new_game_stuff(observation)
            self.turns_taken += 1
            return self.act(self.behavior.choose(observation), observation) #maybe pass in tools and then do something with that
        except Exception:
            return Action('skip', {})


    def act(self, choice, observation):
        type_input = choice['type_input']
        
        if type_input == 'key':
            return Action("sequence", {"steps": [
                {"keys": [choice["key"]], "duration_ms": choice["ms"]}]})
        if type_input == "click":
            w, h = observation.info["width"], observation.info["height"]
            return Action("click", {"x": int(choice["fx"] * (w - 1)),
                                    "y": int(choice["fy"] * (h - 1))})
        if type_input == "afk":
            return Action("wait", {"duration_ms": 200, "release_inputs": True})
        return Action("skip", {})
#perhaps I should learn better formatting
