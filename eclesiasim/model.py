from mesa import Model
import networkx as nx
from mesa.datacollection import DataCollector
from agents import CongregantAgent

NON_BELIEVER = "NON_BELIEVER"
ENTHUSIAST = "ENTHUSIAST"
DISCIPLE = "DISCIPLE"
INACTIVE = "INACTIVE"

def collect_stocks(model):
    states = [a.state for a in model.congregant_agents]
    return {
        "NON_BELIEVER": states.count(NON_BELIEVER),
        "ENTHUSIAST": states.count(ENTHUSIAST),
        "DISCIPLE": states.count(DISCIPLE),
        "INACTIVE": states.count(INACTIVE),
        "TOTAL_CHECKED": len(model.congregant_agents),
    }


class EclesiaSimModel(Model):
    def __init__(self, num_agents=1000, network_topology="small-world",initial_proportion=0.05,p_exit = 0.01, rewiring_probability=0.1, tau = 12, delta = 3, beta = 0.05, seed = None):

        super().__init__(seed=seed)
        self.num_agents = num_agents
        self.running = True
        self.network_topology = network_topology
        self.congregant_agents = []
        self.initial_proportion = initial_proportion
        self.p_exit = p_exit
        self.tau = tau
        self.delta = delta
        self.beta = beta

        self.datacollector = DataCollector(
            model_reporters={
                "NON_BELIEVER": lambda m: collect_stocks(m)['NON_BELIEVER'],
                "ENTHUSIAST": lambda m: collect_stocks(m)['ENTHUSIAST'],
                "DISCIPLE": lambda m: collect_stocks(m)['DISCIPLE'],
                "INACTIVE": lambda m: collect_stocks(m)['INACTIVE'],
                "TOTAL_CHECKED": lambda m: collect_stocks(m)['TOTAL_CHECKED'],
            }
        )

        for i in range(self.num_agents):
            if self.random.random() < self.initial_proportion:
                initial_state = ENTHUSIAST
            else:
                initial_state = NON_BELIEVER

            a = CongregantAgent(i, self, initial_state)
            self.congregant_agents.append(a)

        self.G = nx.Graph()
        self.G.add_nodes_from(range(self.num_agents))

        if self.network_topology == "small-world":
            self.G = nx.watts_strogatz_graph(n=self.num_agents, k=4, p=rewiring_probability, seed=self.random)
        elif self.network_topology == "star":
            self.G = nx.star_graph(self.num_agents - 1)
        else:
            raise ValueError("Unrecognized network topology.")

    def step(self):
        for agent in self.congregant_agents:
            agent.step()