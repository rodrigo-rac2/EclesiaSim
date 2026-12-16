from mesa import Agent

NON_BELIEVER = "NON_BELIEVER"
ENTHUSIAST = "ENTHUSIAST"
DISCIPLE = "DISCIPLE"
INACTIVE = "INACTIVE"


class CongregantAgent(Agent):
    def __init__(self, unique_id, model, initial_state):
        super().__init__(model)
        self.unique_id = unique_id
        self.model = model
        self.state = initial_state

        if self.state == ENTHUSIAST:
            self.enthusiast_time = 0
        else:
            self.enthusiast_time = -1

        self.connection_degree = 0

    def update_isolation(self):
        if self.model.G.has_node(self.unique_id):
            self.connection_degree = self.model.G.degree(self.unique_id)
        else:
            self.connection_degree = 0

    def step(self):
        self.update_isolation()

        if self.state in [ENTHUSIAST, DISCIPLE]:
            if self.random.random() < self.model.p_exit:
                self.state = INACTIVE
                self.enthusiast_time = -1
                return

        if self.state in [ENTHUSIAST, DISCIPLE]:
            if self.connection_degree <= self.model.delta:
                if self.random.random() < self.model.p_exit:
                    self.state = INACTIVE
                    self.enthusiast_time = -1
                    return

        if self.state == ENTHUSIAST:
            self.enthusiast_time += 1
            if self.enthusiast_time >= self.model.tau:
                self.state = DISCIPLE
                self.enthusiast_time = -1

        if self.state == ENTHUSIAST:
            neighbor_ids = list(self.model.G.neighbors(self.unique_id))
            for neighbor_id in neighbor_ids:
                if neighbor_id < len(self.model.congregant_agents):
                    neighbor = self.model.congregant_agents[neighbor_id]
                else:
                    neighbor = None
                if neighbor and neighbor.state == NON_BELIEVER:
                    if self.random.random() < self.model.beta:
                        neighbor.state = ENTHUSIAST
                        neighbor.enthusiast_time = 0