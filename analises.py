import pandas as pd
import numpy as np
import sqlite3 

dfResults = pd.read_csv("data/results.csv")
dfRaces = pd.read_csv("data/races.csv")
dfCircuits = pd.read_csv("data/circuits.csv")
dfStatus = pd.read_csv("data/status.csv")

# Devido a um erro de atribuição, a localição do Rio de Janeiro, ficou por padrão com a altitude em 1126 m e a linha de codigo abaixo, corrigi para 10 m
dfCircuits.loc[dfCircuits["location"] == "Rio de Janeiro", "alt"] = 10

race_result = pd.merge(dfResults, dfRaces, on="raceId", suffixes=("_resultado", "_corridas"))
circuit_result = pd.merge(race_result, dfCircuits, on="circuitId", suffixes=("_resCircuito", "_circuito"))
status_result = pd.merge(circuit_result, dfStatus, on="statusId")

# Conversão de linhas especificas da coluna status para o tipo list
terminou = status_result.loc[status_result["status"].str.startswith(("Finished", "+"), na=False), "status"].unique().tolist()

# 1. Motor e Arrefecimento (23 itens)
motor_e_arrefecimento = [
    # Motor e componentes internos / combustão
    "Engine", "Power Unit", "Crankshaft", "Engine misfire", "Power loss",
    "Turbo", "Supercharger", "Exhaust",
    
    # Ignição direta do motor
    "Ignition", "Spark plugs", "Distributor", "Magneto",
    
    # Arrefecimento (Água / Temperatura)
    "Overheating", "Cooling system", "Radiator", "Water pump", 
    "Water leak", "Water pressure", "Water pipe",
    
    # Lubrificação do motor (Óleo)
    "Oil leak", "Oil pressure", "Oil pump", "Oil pipe"
]

# 2. Outras Mecânicas (28 itens)
outras_mecanicas = [
    # Câmbio e Transmissão
    "Gearbox", "Transmission", "Clutch", "Differential", 
    "Driveshaft", "Halfshaft", "Axle",
    
    # Chassi, Suspensão, Freios e Direção
    "Chassis", "Suspension", "Brakes", "Steering", 
    "Wheel", "Tyre", "Wheel bearing", "Wheel nut",
    
    # Hidráulica e Genérico
    "Hydraulics", "Mechanical",
    
    # Elétrica e Eletrônica
    "Electrical", "Electronics", "Battery", "Alternator",
    
    # Sistema de Alimentação / Combustível
    "Fuel system", "Fuel pump", "Fuel leak", "Fuel pressure", 
    "Out of fuel", "Injection", "Throttle"
]

acidente = ["Accident", "Collision", "Spun off", "Collision damage"]

# Filtro 1
status_result = status_result[~status_result["status"].isin(["Did not qualify", "Did not prequalify"])]

# Base para a utilização do "np.select"
condicoes = [
    status_result["status"].isin(terminou),
    status_result["status"].isin(motor_e_arrefecimento),
    status_result["status"].isin(outras_mecanicas),
    status_result["status"].isin(acidente),
]
resultados = ["Terminou", "Motor e arrefecimento", "Outras mecânicas", "Acidente"]

# np.select
status_result["situacao"] = np.select(condicoes, resultados, default="Outros")

# Filtro 2
status_result = status_result[~((status_result["grid"] == 0) & (status_result["situacao"] != "Terminou"))]

# Renomeação
status_result = status_result.rename(columns={"name_circuito": "name"})

conexao = sqlite3.connect("banco_de_dados_F1.db")
status_result[["resultId", "raceId", "year", "circuitId", 
               "name", "location", "country", "alt", 
               "grid", "positionOrder", "laps", "status", "situacao"
               ]].to_sql(
    name="Dados_Formula_1",
    con =conexao,
    if_exists="replace",
    index=False
)
conexao.close()

# Consultas no Banco de Dados
conexao = sqlite3.connect("banco_de_dados_F1.db")
query = """
    SELECT COUNT(*) AS n_largadas, year/10*10 AS decada, 
        ROUND(AVG(
        CASE 
            WHEN situacao = 'Motor e arrefecimento' THEN 100.0 
            ELSE 0
        END), 2) AS taxa_falhas, 
        CASE 
            WHEN alt <= 13 THEN 'baixa'
            WHEN alt < 145 THEN 'media'
            WHEN alt < 1000 THEN 'alta'
            ELSE 'muito alta'
        END AS faixas_altitude, 
        COUNT(DISTINCT circuitId) AS n_circuitos
    FROM Dados_Formula_1 
    GROUP BY decada, faixas_altitude
    ORDER BY decada
    ;
"""

df_F1 = pd.read_sql_query(query, conexao)
conexao.close()

print(df_F1.pivot(index="decada", columns="faixas_altitude", values="taxa_falhas_motor"))

# print(status_result["situacao"].value_counts(normalize=True).to_string())
#print(status_result.columns)
#print(status_result.describe())