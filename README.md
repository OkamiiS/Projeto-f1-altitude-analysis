# Altitude e falhas mecânicas na Fórmula 1
Análise das falhas de motor e arrefecimento na Fórmula 1 (1950–2024), comparando circuitos por faixa de altitude

**Pergunta**Circuitos em altitudes maiores tiveram mais abandonos por falha de motor e arrefecimento na Fórmula 1 (1950–2024), depois de separar o efeito da época?

**Resposta:** Comparando dentro de cada década, a faixa de altitude mais baixa teve a menor taxa de falhas de motor e arrefecimento em 7 das 8 décadas, e a faixa muito alta tendeu a ter a maior. Essa diferença é mais clara de 1950 a 1990 e diminui a partir dos anos 2000.

**Cautela:** A relação não é uniforme (as faixas média e alta se alternam), a faixa muito alta tem poucos circuitos e os dados mostram associação, e não causa. Além disso, o tipo de circuito (rua ou autódromo) não está no dataset e pode explicar parte do padrão.

**Ferramentas:** Python (pandas, seaborn, matplotlib) e SQL (SQLite)

## Pergunta
- Circuitos em altitudes maiores tiveram mais abandonos por falha de motor e arrefecimento na Fórmula 1 (1950–2024), depois de separar o efeito da época?
- **Medida:** Falha de motor e arrefecimento, em proporção das largadas
- **Hipótese:** O ar rarefeito prejudica a combustão e o resfriamento

## Dados
- **Fonte:** [Formula 1 World Championship (1950 - 2024)] (https://www.kaggle.com/datasets/rohanrao/formula-1-world-championship-1950-2020)
- **Licença** https://creativecommons.org/publicdomain/zero/1.0/
- **Observação:** O link diz 2020, porém o dataset foi atualizado em 2024, o que causa a diferença do nome pro link
- **Observação:** Download feito em 22/12/2026.
- **Tabelas usadas:** Tabelas usadas: circuits(guarda as localizações de cada circuito), races(guarda as informações de cada corrida), results(guarda os resultados), status(guarda os status para cada evento que venha a ocorre na corrida com o piloto).

## Método
- Correção da altitude do Autódromo do Rio de Janeiro, de 1126 para 10 (ver Decisões).
- Junção das tabelas (results → races → circuits; results → status) e conferência de que o número de linhas não mudou.
- Remoção de quem não largou: "Did not qualify" e "Did not prequalify" e linhas com grid 0 de quem não terminou (ver Decisões).
- Status classificados em 5 grupos na coluna "situacao": Terminou, Motor e arrefecimento, Outras mecânicas, Acidente, e Outros.
- Tabela tratada gravada num banco SQLite (detalhes em Como reproduzir).
- Taxa por circuito: falhas de motor e arrefecimento ÷ largadas, com o corte de pelo menos 10 corridas (34 circuitos).
- Taxa de falhas de motor e arrefecimento por década e por faixa de altitude: baixa (até 13 m), média (de 14 a 144 m), alta (de 145 a 999 m) e muito alta (acima de 1000 m). Calculada em SQL, com a tabela montada no Pandas organizada com a função pivot (ver Decisões).
- Grupo de controle ("Outras mecânicas"): a análise por década e faixa foi repetida para as falhas de câmbio, freios, suspensão e afins, que servem de comparação para as falhas de motor e arrefecimento.

## Decisões

- O dataset mistura dois Autódromos do Brasil, o Autódromo de Jacarepaguá (Rio de Janeiro) com o Autódromo Nelson Piquet (Brasília), colocando o nome, a altitude e a url referentes ao de Brasília, e a referência do circuito, a localização, a latitude e a longitude do Rio de Janeiro, sabendo disso, mudei a altitude para 10m para ficar de acordo com o do Rio de Janeiro.
- Fonte da altitude: https://mapcarta.com/pt/29133736

- Quem não largou e possuem os status "Did not qualify" e "Did not prequalify" foram removidos, mais as linhas com "grid == 0" de quem não terminou. Há também 12 "Did not qualify" com grid diferente de 0 (por isso usei um filtro com dois critérios) e o "grid == 0" também aparece em quem terminou, fato que eu interpretei como largada dos boxes ou dado ausente, mas não há uma confirmação pelo dataset. 

- Grupos de status: 
  - Terminou: Todos com "Finished" e "+N Laps" 
  - Motor e arrefecimento: problemas mecânicos no motor e arrefecimento relacionados ao ar rarefeito. 
  - Outras mecânicas: demais problemas mecânicos. 
  - Acidente: acidentes durante a corrida. 
  - Outros(3%): desclassificações, retiradas e status raros. 

- Os status Brakes, Injection, Throttle e combustível, podem ser incorporados tanto ao segundo grupo, quanto ao terceiro, eu optei por deixar eles no terceiro grupo.

- O status "Withdrew" mistura quem não completou nenhuma volta e quem correu bastante e se retirou, por isso ficou em "Outros".

- A taxa de falhas caiu muito ao longo das décadas. Comparar circuitos de épocas diferentes misturaria o efeito da época com o da altitude, por isso a comparação é feita dentro de cada década.

- Foram feitos dois testes o primeiro com os cortes 13, 145 e 1000 e o segundo com 12/150, 800 e 1200, mostrando algumas mudanças na ordem entre média e alta, a baixa e muito alta se mantiveram nos extremos e na faixa "muito alta", 2020 foge do padrão, com poucas largadas.
Os cortes 800 e 1200 deram o mesmo resultado, porque nenhum circuito fica entre Interlagos (785 m) e Kyalami (1460 m). Já 12/150 mudou no máximo ≈ 0,9 ponto percentual, sem alterar a ordem das faixas.

- O corte de 10 corridas descarta circuitos com poucas largadas, deixando 34 circuitos e ele só vale para a tabela por circuito, enquanto a análise por década usa todos os circuitos.

- Os cortes de altitude: baixa: até 13 m (primeiro quartil); média: de 13 a 145 m (até a mediana); alta: de 145 a 1000 m, que cobre quase metade das largadas; muito alta: acima de 1000 m, um corte escolhido por motivo físico (o efeito do ar rarefeito cresce com a altitude), e não estatístico.

- O padrão observado é compatível com a hipótese do ar rarefeito, mas devido a falta do tipo de circuito no dataset, a análise mostra associação e não causa e há poucos circuitos em altitude alta

## Limitações

- O dataset não informa o tipo de circuito (de rua ou autódromo). Isso importa porque os circuitos de baixa altitude incluem vários de rua (Mônaco, Albert Park, Marina Bay), que podem exigir mais de câmbio, freios e suspensão e menos de motor em aceleração total. Isso pode explicar menos falhas de motor e mais falhas "outras" em baixa altitude, sem relação com o ar.

- Poucos circuitos: a faixa "muito alta" tem só Kyalami e Cidade do México, e em 2010 e 2020 só a Cidade do México. Por isso 2020 pode ser exceção sem significar nada.

- Década de 2020: vai de 2020 a 2024.

- Algumas peças que também dependem do ar (freios, injeção, acelerador e combustível) ficaram no grupo "Outras mecânicas", o que torna o grupo de controle impuro. Mas ao refazer o controle sem as peças, o padrão da faixa baixa com taxa maior que a alta se manteve em 7 de 8 décadas (a exceção, 1980, já era quase um empate).

## Resultados

**Resposta:** Comparando dentro de cada década, a faixa de altitude mais baixa teve a menor taxa de falhas de motor e arrefecimento em 7 das 8 décadas, e a faixa muito alta tendeu a ter a maior. Essa diferença é mais clara de 1950 a 1990 e diminui a partir dos anos 2000.

**Cautela:** A relação não é uniforme (as faixas média e alta se alternam), a faixa muito alta tem poucos circuitos e os dados mostram associação, e não causa.

![Taxa de falhas por década e faixa de altitude](graficos_F1/grafico_df_F1.png)

- **A queda geral:** a taxa de falhas de motor foi de cerca de 12 a 25% nos anos 1950 para 1 a 4% nos anos 2020.
- **O motor:** a faixa baixa tem a menor taxa em 7 de 8 décadas, e a muito alta tende a ter a maior (com poucos circuitos).
- **O controle:** nas outras mecânicas o padrão se inverte, com a faixa baixa no topo em 7 de 8 décadas.
- **A convergência:** nas décadas recentes, as diferenças entre faixas ficam pequenas.
- **A ressalva:** o resultado é compatível com a hipótese do ar rarefeito, e a seção de limitações explica por que não a prova.

- A tabela abaixo mostra por que a época precisava ser controlada, seguindo os seguintes critérios: circuitos com pelo menos 10 corridas, ordenados pela taxa de falhas de motor e arrefecimento, mostrando os três maiores e os três menores.

| Circuito                       | País         | Período   |   Altitude (m) |   Taxa de falhas de motor (%) |
|:-------------------------------|:-------------|:----------|---------------:|------------------------------:|
| Reims-Gueux                    | France       | 1950-1966 |             88 |                          28.1 |
| Kyalami                        | South Africa | 1967-1993 |           1460 |                          22.1 |
| Watkins Glen                   | USA          | 1961-1980 |            485 |                          18.5 |
| Yas Marina Circuit             | UAE          | 2009-2024 |              3 |                           3.0 |
| Circuit of the Americas        | USA          | 2012-2024 |            161 |                           2.4 |
| Shanghai International Circuit | China        | 2004-2024 |              5 |                           1.9 |

- A tavela mostra que os três circuitos de maior taxa deixaram o calendário até 1993, e os três de menor taxa começaram a partir de 2004 e continuam ativos, por isso a altitude não pode ser comparada entre circuitos sem separar a época.
- Por exemplo o Kyalami, ele está entre os mais altos e também entre os de maior taxa, mas de outra época.

## Como reproduzir

**Requisitos:** Python 3.14.5 (versão usada no desenvolvimento) 

**Passo a passo**
1. Clone o repositório e entre na pasta: 
   - `git clone https://github.com/OkamiiS/Projeto-f1-altitude-analysis.git` e depois `cd Projeto-f1-altitude-analysis`

2. Criar e ativar o ambiente virtual:
   - Windows: `py -m venv .venv` e depois `.venv\Scripts\activate`
   - Linux/macOS: `python3 -m venv .venv` e depois `source .venv/bin/activate`

3. Instalar as dependências a partir do requirements.txt:
   - `pip install -r requirements.txt`

4. Rodar o script a partir da pasta do projeto (os caminhos dos dados são relativos):
   - `python analises.py`

**O que o script faz e o que gera:** cria o banco SQLite `banco_de_dados_F1.db` (que não vai para o Git), salva o gráfico em `graficos_F1/` e imprime seguintes resultados:
- A taxas de falhas por década e faixa de altitude, nos dois grupos (base das conclusões em Resultados);
- O número de circuitos em cada combinação de década e faixa (base da ressalva sobre a faixa "muito alta");
- A proporção de cada grupo de status (origem do "Outros ≈ 3%");
- As estatísticas da altitude (origem dos cortes de 13 m e 145 m);
- A tabela de circuitos de maior e menor taxa (a mesma da seção Resultados).

**Sobre o banco de dados e o gráfico:**
- Os dados já estão na pasta data/, então não é preciso baixá-los do Kaggle. 
- E o banco é recriado a cada execução e o gráfico é sobrescrito na execução.