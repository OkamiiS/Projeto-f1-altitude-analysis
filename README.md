# Altitude e falhas mecânicas na Fórmula 1
- Projeto de análise de alguns dados do Dataset: Formula 1 World Championship (1950 - 2024)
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
<!-- Gráficos (salve em uma pasta images/ e referencie) + as conclusões em linguagem simples. -->

## Como reproduzir
<!-- Bibliotecas necessárias e a ordem de execução. -->