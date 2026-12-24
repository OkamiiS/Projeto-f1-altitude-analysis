# Projeto-f1-altitude-analysis
Projeto de analise de alguns dados do Dataset: Formula 1 World Championship (1950 - 2024)

# Altitude e falhas mecânicas na Fórmula 1

<!-- Resumo de 2 ou 3 frases: pergunta + resposta principal. Escreva por último. -->

## Pergunta
<!-- A pergunta e como "resultado" foi definido: taxa de abandono por falha
     de motor e arrefecimento (e, se fizer, diferença entre largada e chegada).
     Explique em uma frase por que isso se liga à altitude (ar rarefeito). -->

## Dados
    https://www.kaggle.com/datasets/rohanrao/formula-1-world-championship-1950-2020
    Download feito em 22/12/2026.
    Tabelas usadas: circuits, races, results, status.

## Método
<!-- 1. Junção das tabelas (results → races → circuits; results → status)
        e conferência de que o número de linhas não mudou.
     2. Quem foi excluído por não ter largado.
     3. Classificação dos status em grupos.
     4. Cálculo da taxa por circuito (e onde entra o SQL). -->

## Decisões e limitações
    Quem não largou e possuem os status "Did not qualify" e "Did not prequalify" foram removidos, mais as linhas com "grid == 0" de quem não terminou. A também 12 "Did not qualify" com grid diferente de 0 (por isso usei um filtro com dois critérios) e o "grid == 0" também aparece em quem terminou, fato que eu interpretei como largada dos boxes ou dado ausente, mas não á uma confirmação pelo dataset. 

    Para os grupos, O primeiro grupo ("Terminou") engloba apenas os status "Finisehd" ou "+N Laps", representando quem terminou a corrida; Os problemas mecânicos no motor e arrefecimento relacionados ao ar rarefeito, foram para o segundo grupo ("motor e arrefecimento"); Problemas não relacionados foram para o terceiro grupo ("Outras mecanicas"); O quarto grupo ("Acidente") engloba todos os status relacionados a acidentes; E o quinto grupo ("Outros") que trata as desclassificações, retiradas e status raros, representando apenas 3% dos resultados

    Os status Brakes, Injection, Throttle e combustivel, podem ser incorporados tanto ao segundo grupo, quanto ao terceiro, eu optei por deixar eles no terceiro grupo

    O status "Withdrew" mistura quem não completou nenhuma volta e quem correu bastante e se retirou, por isso ficou em "Outros".

    Devido a um erro de atribuição, a localição do Autódromo de Jacarepaguá (Rio de Janeiro), ficou por padrão com a altitude em 1126 m, gerando um outlier, esse erro foi corrigido via linha de comando e mudando para o valor verdadeiro de 10 m. 
    Fonte: https://mapcarta.com/pt/29133736

## Resultados
<!-- Gráficos (salve em uma pasta images/ e referencie) + as conclusões em linguagem simples. -->

## Como reproduzir
<!-- Bibliotecas necessárias e a ordem de execução. -->