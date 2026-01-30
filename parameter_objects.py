from dataclasses import dataclass

@dataclass
class CalculationService:
    esdl_type : str
    calc_service_name : str
    service_image_url : str
    nr_of_models : int

@dataclass
class NewSimulation:
    name : str
    start_date : str
    simulation_duration_in_seconds : int
    keep_logs_hours : int
    log_level : str
    calculation_services : [CalculationService]
    esdl_base64string : str


