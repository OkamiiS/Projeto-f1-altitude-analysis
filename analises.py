import pandas as pd 
import numpy as np 
import sqlite3 
import matplotlib.pyplot as plt
import seaborn as sns 
import os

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

# Criação do Banco de Dados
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

# Função de Consultas do Banco de Dados
def consult_db (consult_grupo, conexao):
    query = """
        SELECT COUNT(*) AS n_largadas, year/10*10 AS decada, 
            ROUND(AVG(
            CASE 
                WHEN situacao = ? THEN 100.0 
                ELSE 0
            END), 2) AS taxa_falhas, 
            CASE 
                WHEN alt <= 13 THEN 'baixa'
                WHEN alt < 145 THEN 'média'
                WHEN alt < 1000 THEN 'alta'
                ELSE 'muito alta'
            END AS faixas_altitude, 
            COUNT(DISTINCT circuitId) AS n_circuitos
        FROM Dados_Formula_1 
        GROUP BY decada, faixas_altitude
        ORDER BY decada
        ;
    """
    df_funcao = pd.read_sql_query(query, conexao, params=[consult_grupo])
    df_funcao["grupo"] = consult_grupo
    return df_funcao

conexao_db = sqlite3.connect("banco_de_dados_F1.db")

# Chamada de função
df_motor = consult_db("Motor e arrefecimento", conexao_db)
df_controle = consult_db("Outras mecânicas", conexao_db)

conexao_db.close()

# União dos dois Dataframe criados na chamada
df_F1 = pd.concat([df_motor, df_controle], ignore_index=True)

# Criação dá pasta de imagens para guardar o gráfico, caso não exista
pasta = "graficos_F1"
os.makedirs(pasta, exist_ok=True)

# Criação do gráfico
g = sns.relplot(data=df_F1, 
            x="decada", 
            y="taxa_falhas", 
            hue="faixas_altitude",
            palette="flare",
            col="grupo", 
            hue_order=["baixa", "média", "alta", "muito alta"], 
            marker="o", kind="line")

# Formatação do gráfico
g.set_axis_labels(x_var="Década", y_var= "Taxa de falhas (%)")
g.legend.set_title("Escala da faixa de altitude")
g.set_titles("{col_name}")

# Salvamento do gráfico na pasta
g.savefig(f"{pasta}/grafico_df_F1.png", dpi=300, bbox_inches="tight")

plt.show()

#print(df_grupo_arref.pivot(index="decada", columns="faixas_altitude", values="taxa_falhas"))
# print(status_result["situacao"].value_counts(normalize=True).to_string())
#print(status_result.columns)
#print(status_result.describe())