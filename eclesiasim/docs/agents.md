# Definition of the agents (`agents.py`)
This document is directly related to the creation and the behaviour of the agents.

## 📌Main responsibilities

### 1. Creation of the agents
Defines how an agent is created and also its initial state (**Non-believer**, **Enthusiast**, **Disciple** and **Inactive**).

### 2. Behaviour
Rules for how an agent interacts with other agents or with the environment.

### 3. Attributes
Characteristics that change the "personality" of the agent, such as:
* **Probability of conversion**
* **Connection with other agents**

---
## 🔗 Integration
The agents are instantiated and managed by the model file (model.py). The model coordinates the life cycle and the update of the states of each agent at each iteration.
