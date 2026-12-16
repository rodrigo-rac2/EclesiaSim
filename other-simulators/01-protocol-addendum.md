# Adendo ao protocolo

Este adendo foi escrito depois da leitura do código-fonte dos candidatos e antes de qualquer execução deles. Ele resolve casos que o protocolo não previa.

1. Parâmetro com valor verdadeiro igual a zero. O intervalo de busca é de 0 a 0,05, o mesmo intervalo de `p_saida` no EclesiaSim.
2. Simulador com dois conjuntos de valores padrão (construtor e interface gráfica). Valem os valores do construtor.
3. Simulador cujo programa de execução define o número de passos. Vale esse número (90 passos, 91 pontos, no modelo de Bailey).
4. Simulador sem argumento de *seed* no construtor. A *seed* é passada por uma subclasse de três linhas, que só repassa o argumento ao mecanismo da biblioteca. O código de terceiros não é alterado. A ausência do argumento é registrada como achado.
5. Versão do exemplo distribuído com o Mesa. A versão analisada é a da última versão publicada da biblioteca (3.5.4). O ramo principal do repositório é executado com os mesmos testes, para comparação.
6. Condição adicional para o exemplo do Mesa. O valor padrão da população é de 10 nós. A calibração é executada com o valor padrão, como manda o protocolo, e também com 1.000 nós, população igual à do EclesiaSim. As duas condições são relatadas.
7. Testes escritos a partir do histórico do repositório de origem, e não da bateria adaptada, são identificados como tais e não entram na contagem de defeitos revelados pelas verificações.
8. Tolerância dos testes estatísticos. Uma proporção observada em n sorteios é aceita quando fica a até 4 erros padrão do valor documentado.
