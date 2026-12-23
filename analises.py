import pandas as pd
import numpy as np

dfResults = pd.read_csv("data/results.csv")
dfRaces = pd.read_csv("data/races.csv")
dfCircuits = pd.read_csv("data/circuits.csv")
dfStatus = pd.read_csv("data/status.csv")

race_result = pd.merge(dfResults, dfRaces, on="raceId", suffixes=("_resultado", "_corridas"))
circuit_result = pd.merge(race_result, dfCircuits, on="circuitId", suffixes=("_resCircuito", "_circuito"))
status_result = pd.merge(circuit_result, dfStatus, on="statusId")

#print(status_result["status"].value_counts().head(30))

# Se possui o status "Did not qualify", o grid vai ser igual a 0
#print(status_result[status_result["status"] == "Did not qualify"])

terminou = status_result.loc[status_result["status"].str.startswith(("Finished", "+"), na=False), "status"].unique().tolist()

mecanico = ["Engine", "Gearbox", "Suspension", "Transmission", "Electrical", 
            "Brakes", "Clutch", "Fuel system", "Turbo", "Hydraulics", "Overheating", 
            "Ignition", "Oil leak", "Throttle", "Out of fuel", "Halfshaft", "Wheel", 
            "Oil pressure", "Fuel pump", "Differential", "Tyre", "Fuel leak", "Radiator", 
            "Power Unit", "Wheel bearing", "Injection", "Fuel pressure", "Water leak", 
            "Alternator", "Mechanical", "Driveshaft", "Axle", "Battery", "Power loss", "Oil pump", 
            "Distributor", "Oil pipe", "Electronics", "Water pressure", "Wheel nut", "Water pump",
            "Exhaust", "Magneto", "Chassis", "Steering", "Supercharger", "Spark plugs", "Crankshaft", 
            "Engine misfire", "Cooling system", "Water pipe"]

acidente = ["Accident", "Collision", "Spun off", "Collision damage"]

status_result = status_result[~status_result["status"].isin(["Did not qualify", "Did not prequalify"])]

condicoes = [
    status_result["status"].isin(terminou),
    status_result["status"].isin(mecanico),
    status_result["status"].isin(acidente),
]
resultados = ["Terminou", "Mecanico", "Acidente"]

status_result["situacao"] = np.select(condicoes, resultados, default="Outros")

status_result = status_result[~((status_result["grid"] == 0) & (status_result["situacao"] != "Terminou"))]

print(status_result["situacao"].value_counts(normalize=True).to_string())
#print(status_result[(status_result["status"] == "Withdrew") & status_result["grid"] > 0][["laps", "year"]].to_string())