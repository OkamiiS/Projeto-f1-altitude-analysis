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

# Devido a um erro de atribuição, a localização do Rio de Janeiro, ficou por padrão com a altitude em 1126 m e a linha de código abaixo, corrigi para 10 m
dfCircuits.loc[dfCircuits["location"] == "Rio de Janeiro", "alt"] = 10

race_result = pd.merge(dfResults, dfRaces, on="raceId", suffixes=("_resultado", "_corridas"))
circuit_result = pd.merge(race_result, dfCircuits, on="circuitId", suffixes=("_resCircuito", "_circuito"))
status_result = pd.merge(circuit_result, dfStatus, on="statusId")

# Verifica se o número de linhas de cada merge é igual ao do dataframe dfResults
assert len(dfResults) == len(race_result), "A quantidade de linhas precisa ser igual"
assert len(dfResults) == len(circuit_result), "A quantidade de linhas precisa ser igual"
assert len(dfResults) == len(status_result), "A quantidade de linhas precisa ser igual"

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

# Descomente o comando abaixo para ver o gráfico em uma nova janela
# plt.show()

# Consulta para a criação da Tabela de época
conexao = sqlite3.connect("banco_de_dados_F1.db")
query = """
    SELECT name, country, MIN(year) AS primeiro_ano, MAX(year) AS ultimo_ano, alt, ROUND(AVG(
        CASE 
            WHEN situacao = 'Motor e arrefecimento' THEN 100.0
            ELSE 0
        END), 1) AS taxa_falhas
    FROM Dados_Formula_1 
    GROUP BY name, location, country, alt
    HAVING COUNT(DISTINCT raceId) >= 10
    ORDER BY taxa_falhas DESC
    ;
"""
df_tabela = pd.read_sql_query(query, conexao)
conexao.close()

# Junção dos 3 circuitos com taxa de falhas de motor mais alto, com os 3 mais baixos
df_juncao = pd.concat([df_tabela.head(3), df_tabela.tail(3)])

# União dos primeiros anos com os últimos anos em uma unica coluna
posicao = df_juncao.columns.get_loc("primeiro_ano")
periodos = df_juncao["primeiro_ano"].astype(str) + "-" + df_juncao["ultimo_ano"].astype(str)
df_juncao.insert(posicao,"periodo",periodos)
df_juncao = df_juncao.drop(columns=["primeiro_ano", "ultimo_ano"])

# Renomeação
df_juncao = df_juncao.rename(columns={"name": "Circuito",
                                      "country": "País",
                                      "periodo": "Período",
                                      "alt": "Altitude (m)",
                                      "taxa_falhas": "Taxa de falhas de motor (%)"})

# Ordenação das colunas
ordem_colunas = ['baixa', 'média', 'alta', 'muito alta']
# Com df_motor (grupo "Motor e arrefecimento"), imprime o "7 de 8 décadas" e o resto do Resultados.
# Com df_controle, imprime a conclusão do controle
print("\n", "=== Taxa por década e faixa (motor) ===")
print(df_motor.pivot(index="decada", columns="faixas_altitude", values="taxa_falhas").reindex(columns=ordem_colunas))

print("\n", "=== Taxa por década e faixa (controle) ===")
print(df_controle.pivot(index="decada", columns="faixas_altitude", values="taxa_falhas").reindex(columns=ordem_colunas))


# Imprime os poucos circuitos na faixa muito alta
print("\n", "=== Circuitos com faixa muito alta ===")
print(df_motor.pivot(index="decada", columns="faixas_altitude", values="n_circuitos").reindex(columns=ordem_colunas))

# Imprime os "Outros ≈ 3%"
print("\n", "=== Outros ≈ 3% ===")
print(status_result["situacao"].value_counts(normalize=True).to_string())

# Imprime de onde vieram os cortes de 13 e 145 m
print("\n", "=== Estatísticas da altitude ===")
print(status_result["alt"].describe())

# Imprime a tabela do database df_juncao
print("\n", "=== Tabela de circuitos de maior e menor taxa ===")
print(df_juncao.to_markdown(index=False, floatfmt=".1f"))