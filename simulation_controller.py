from rest_base import RestApiBase
from parameter_objects import NewSimulation
import dataclasses

class SimulationStatus:
    def __init__(self, simulation_name : str, simulation_id : str, simulation_status : str):
        self.simulation_name = simulation_name
        self.simulation_id = simulation_id
        self.simulation_status = simulation_status

class SimulationController(RestApiBase):

    def __init__(self, base_url : str, username : str, password : str):
        super().__init__(base_url)
        token_object = self.post_request("token", param_object={"username" : username, "password" : password}, json_params=False)
        if token_object:
            self.authorization_header = {
                "Authorization" : f"{token_object['token_type']} {token_object['access_token']}"
            }

    def get_all_simulations(self) -> list[SimulationStatus]:
        simulations = self.get_request('', http_headers=self.authorization_header)["simulations"]
        return_value = []
        for simulation in simulations:
            return_value.append(SimulationStatus(simulation["name"], simulation["simulation_id"], simulation["simulation_status"]))

        return return_value

    def queue_simulation(self, new_simulation : NewSimulation):
        queued_simulation = self.post_request("queue", dataclasses.asdict(new_simulation), http_headers=self.authorization_header)
        if queued_simulation:
            return SimulationStatus(queued_simulation["name"], queued_simulation["simulation_id"], queued_simulation["simulation_status"])
        return None
