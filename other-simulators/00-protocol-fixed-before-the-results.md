# Protocolo fixado antes da inspeção do comportamento dos candidatos

Este arquivo foi escrito antes de qualquer candidato ser executado. Ele não foi alterado depois.

## Critérios de seleção

Um simulador é incluído quando cumpre todos os critérios a seguir.

1. C1. O repositório é público e tem licença aberta declarada.
2. C2. O modelo é baseado em agentes.
3. C3. O modelo é estocástico.
4. C4. O código do modelo (agentes e modelo, sem interface gráfica, sem testes e sem cadernos) tem entre 100 e 1.000 linhas, mesma ordem de grandeza das 322 linhas do EclesiaSim.
5. C5. O modelo executa em Python sem interface gráfica, com as dependências instaláveis pelo `pip`.
6. C6. O modelo tem pelo menos dois parâmetros numéricos de comportamento e produz uma série temporal agregada.
7. C7. O modelo não foi escrito pelos autores do artigo.
8. C8. O modelo tem documentação própria (arquivo de descrição, comentários ou artigo) que declara o que as regras e os parâmetros significam. Sem isso, não há como classificar um achado como defeito.

A amostra deve reunir modelos distribuídos com uma biblioteca de simulação e pelo menos um modelo de autor independente ou publicado com artigo. A meta é de três simuladores, com mínimo de dois. A ordem de exame dos candidatos é a ordem em que aparecem na busca. O exame para ao se completar a meta. Nenhum simulador é retirado depois da execução das verificações.

## Regras de adaptação, iguais para todos

- Passos e pontos: a série tem 120 pontos (uma coleta inicial e 119 passos), como no EclesiaSim. Se o modelo se encerra antes por regra própria, usa-se o horizonte do próprio modelo, e isso é registrado.
- População e demais valores: valores padrão do simulador.
- Parâmetros calibrados: todos os parâmetros numéricos de comportamento do construtor (probabilidades, taxas, durações e condição inicial). Ficam de fora o tamanho da população, o tamanho do espaço, a estrutura da rede e a *seed*.
- Parâmetros verdadeiros: valores padrão do simulador.
- Intervalo de busca de cada parâmetro: de 0 (ou do menor valor válido) até 5 vezes o valor verdadeiro, limitado ao maior valor válido (1 para probabilidades). No EclesiaSim, os limites superiores são de 4 a 5 vezes os valores verdadeiros.
- Série agregada: a que conta os agentes no estado "ativo" do modelo (infectados, em um modelo epidêmico). A escolha é registrada antes da execução da calibração.
- Algoritmo genético: o de `eclesiasim/calibracao_ga.py`, sem mudança. População de 100, 10 gerações, cruzamento `cxBlend` (alpha 0,5) com probabilidade 0,7, mutação gaussiana (sigma 1,5, `indpb` 0,2) com probabilidade 0,4 por indivíduo, torneio de 7, substituição integral, aptidão igual à média do RMSE de 3 simulações com *seeds* 42, 43 e 44, genes limitados ao intervalo na avaliação, parâmetros inteiros arredondados.
- Alvo: média da série agregada de 30 simulações (*seeds* 1 a 30) com os parâmetros verdadeiros.
- Rodadas: três, com *seeds* do algoritmo 1, 2 e 3. Geradores globais fixados em 42 antes de cada avaliação, como em `experimentos/scripts/03_calibracao.py`.
- Reavaliação: 30 novas *seeds* (101 a 130), para as soluções encontradas e para os parâmetros verdadeiros. Quantidades: RMSE médio, desvio padrão, e erro padrão da média de 3 repetições (desvio padrão dividido pela raiz de 3).

## Critério de recuperação

Um parâmetro é considerado recuperado em uma rodada quando o valor encontrado difere do verdadeiro em até 20% do valor verdadeiro. Um parâmetro inteiro é comparado depois do arredondamento. A calibração recupera os parâmetros de um simulador quando todos os parâmetros são recuperados nas três rodadas. Os valores encontrados são sempre relatados, qualquer que seja o resultado.

## Critério de defeito

Um achado é defeito apenas quando o código contradiz a documentação do próprio simulador ou uma declaração explícita de intenção no código ou no artigo. Nos demais casos, o achado é registrado como observação.

## Verificações

- Testes de propriedades: regras (transições proibidas, casos degenerados e extremos), conservação da população quando o modelo a prevê, uma chamada de `step()` percorre os agentes uma vez e avança o contador em um, um parâmetro de duração dura o número de passos documentado.
- Repetibilidade: mesma *seed* em duas execuções novas, mesma *seed* com os geradores globais `random` e `numpy` em estados diferentes, e *seeds* diferentes.
- Recuperação de parâmetros: como descrito acima.
