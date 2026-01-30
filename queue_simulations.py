import os
import base64
import argparse
import pandas as pd
from pandas import DataFrame
import typing
from parameter_objects import NewSimulation
from parameter_objects import CalculationService
from simulation_controller import SimulationController
import subprocess

error_code = 1
success_code = 0

def run_external_encoder(encoder_path, input_file_path):
    try:
        command = f'{encoder_path} "{input_file_path}"'
        process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, shell=True)
        output, error = process.communicate()
        returncode = process.returncode

        if returncode == 0:
            return output.decode('utf-8')
        else:
            print(f"Error executing command: {error.decode('utf-8')}")
            return None
    except Exception as e:
        print(f"An error occurred: {str(e)}")
        return None

def create_simulations(input_data:typing.Dict[str, DataFrame], path_to_custom_base_64_encoder='') -> list[NewSimulation]:
    calculation_services:typing.Dict[str, list[CalculationService]] = {}
    result = []
    for index, row in input_data["Calculation-Services"].iterrows():
        calculation_services_name = row["calculation_services_name"]

        if not calculation_services_name in calculation_services.keys():
            calculation_services[calculation_services_name] = []

        calculation_services[calculation_services_name].append(CalculationService(row["esdl_type"], 
                                                                                  row["calc_service_name"], 
                                                                                  row["service_image_url"], 
                                                                                  row["nr_of_models"]))

    for index, row in input_data["Simulations"].iterrows():
        esdl_file_path = row["esdl_file_path"]
        simulation_name = row["name"]
        if os.path.isfile(esdl_file_path):
            if path_to_custom_base_64_encoder != '':
                encoded_data = run_external_encoder(path_to_custom_base_64_encoder, esdl_file_path)
            else:
                with open(esdl_file_path, "rb") as file:
                    encoded_data = base64.b64encode(file.read()).decode("utf-8")
            new_simulation = NewSimulation(row["name"],
                                str(row["start_date"]),
                                row["simulation_duration_in_seconds"],
                                # row["nr_of_time_steps"],
                                # row["max_step_calc_time_minutes"],
                                row["keep_logs_hours"],
                                row["log_level"],
                                calculation_services[row["calculation_services_name"]],
                                encoded_data)
            result.append(new_simulation)
        else:
            print(f"ESDL file {esdl_file_path} not found ignoring simulation {simulation_name}")
    return result

def queue_simulations(so_api_url: str, username : str, password : str, input_simulations:typing.Dict[str, DataFrame], encoder_path : str = ''):
    simulations_to_queue = create_simulations(input_simulations, encoder_path)
    if len(simulations_to_queue) > 0:
        simulation_controller = SimulationController(so_api_url, username, password)
        for simulation in simulations_to_queue:
            print(f"Queing simulation with parameters, name: {simulation.name}, start_date: {simulation.start_date}, simulation_duration_in_seconds: {simulation.simulation_duration_in_seconds}, keep_logs_hours: {simulation.keep_logs_hours}, log_level: {simulation.log_level}")
            simulation_status = simulation_controller.queue_simulation(simulation)
            if simulation_status:
                print(f"Successfully queued simulation: {simulation_status.simulation_name}, with id: {simulation_status.simulation_id}")
            else:
                print(f"Failed to queue simulation: {simulation.name}")

def list_simulation_statuses(so_api_url: str, username : str, password : str):
    simulation_controller = SimulationController(so_api_url, username, password)
    for simulation_status in simulation_controller.get_all_simulations():
        print(f"Simulation Status, simulation_id {simulation_status.simulation_id}, simulation_name: {simulation_status.simulation_name}, simulation_status: {simulation_status.simulation_status} ")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("url", type=str, help="Url to the simulation orchestrator")
    parser.add_argument("-l", "--liststatus", action="store_true", help="specify to view the statusses of the simulations")
    parser.add_argument("-i", "--input_sheet", help="Path to the excel sheet containing all the simulations to queue")
    parser.add_argument("-u", "--username", help="Username to authenticate with the simulation api")
    parser.add_argument("-p", "--password", help="Password to authenticate with the simulation api")
    parser.add_argument("-e", "--encoder", help="Path to a custom base64 encoder")

    args = parser.parse_args()
    input_sheet = args.input_sheet

    if args.liststatus:
        list_simulation_statuses(args.url, args.username, args.password)
        return success_code

    if not os.path.isfile(input_sheet):
        print(f"File {input_sheet} not found, exiting with code > 0")
        return error_code

    encoder_path = args.encoder
    if args.encoder == None or not os.path.isfile(args.encoder):
        print(f"No custom encoder specified, using python base64 encoder")
        encoder_path = ''

    input_simulations = pd.read_excel(input_sheet, sheet_name=["Simulations", "Calculation-Services"])

    queue_simulations(args.url, args.username, args.password, input_simulations, encoder_path)

    return success_code

if __name__ == "__main__":
    exit(main())
