# Altitude e falhas mecânicas na Fórmula 1
Projeto de análise de alguns dados do Dataset: Formula 1 World Championship (1950 - 2024)
<!-- Resumo de 2 ou 3 frases: pergunta + resposta principal. Escreva por último. -->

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
Grupo de controle ("Outras mecânicas"): a análise por década e faixa foi repetida para as falhas de câmbio, freios, suspensão e afins, que servem de comparação para as falhas de motor e arrefecimento.

## Decisões e limitações

O dataset mistura dois Autódromos do Brasil, o Autódromo de Jacarepaguá (Rio de Janeiro) com o Autódromo Nelson Pique (Brasília), colocando o nome, a altura e a url referentes ao de Brasília, e a referêcia do circuito, a localização, a latitude e a longitude do Rio de Janeiro, sabendo disso, mudei a altitude para 10m para ficar de acordo com o do Rio de Janeiro.
Fonte da altura: https://mapcarta.com/pt/29133736

- Quem não largou e possuem os status "Did not qualify" e "Did not prequalify" foram removidos, mais as linhas com "grid == 0" de quem não terminou. A também 12 "Did not qualify" com grid diferente de 0 (por isso usei um filtro com dois critérios) e o "grid == 0" também aparece em quem terminou, fato que eu interpretei como largada dos boxes ou dado ausente, mas não á uma confirmação pelo dataset. 

- Grupos de status: 
Terminou: Todos com "Finished" e "+N Laps" 
Motor e arrefecimento: problemas mecânicos no motor e arrefecimento relacionados ao ar rarefeito. 
Outras mecanicas: demais problemas mecânicos. 
Acidente: acidentes durante a corrida. 
Outros(3%): desclassificações, retiradas e status raros. 

- Os status Brakes, Injection, Throttle e combustivel, podem ser incorporados tanto ao segundo grupo, quanto ao terceiro, eu optei por deixar eles no terceiro grupo.

- O status "Withdrew" mistura quem não completou nenhuma volta e quem correu bastante e se retirou, por isso ficou em "Outros".

- A taxa de falhas caiu muito ao longo das décadas. Comparar circuitos de épocas diferentes misturaria o efeito da época com o da altitude, por isso a comparação é feita dentro de cada década. 
E foi feito um teste com os cortes 13, 401 e 1000, mostrando algumas mudanças na ordem entre média e alta, a baixa e muito alta se mantiveram nos extremos

- O corte de 10 corridas descarta circuitos com poucas largadas, deixando 34 circuitos e ele só vale para a tabela por circuito, enquanto a análise por década usa todos os circuitos.

- Os cortes de altitude: baixa: até 13 m (primeiro quartil); média: de 13 a 145 n (até a mediana); alta: de 145 a 1000 m, que cobre quase metade das largadas; muito alta: acima de 1000 m, um corte escolhido por motivo físico (o efeito do ar rarefeito cresce com a altitude), e não estatístico.

- 


## Resultados
<!-- Gráficos (salve em uma pasta images/ e referencie) + as conclusões em linguagem simples. -->

## Como reproduzir
<!-- Bibliotecas necessárias e a ordem de execução. -->