# Addendum to the protocol

> Translation note. This is the English translation of the addendum. The Portuguese text is the file `outros-simuladores/01-adendo-ao-protocolo.md` at commit `804ec5c`. The translation changes no rule.

This addendum was written after the source code of the candidates was read and before any of them was run. It settles cases that the protocol did not foresee.

1. Parameter with a true value equal to zero. The search interval is from 0 to 0.05, the same interval as `p_exit` in EclesiaSim.
2. Simulator with two sets of default values (constructor and graphical interface). The values of the constructor apply.
3. Simulator whose run program defines the number of steps. That number applies (90 steps, 91 points, in Bailey's model).
4. Simulator without a *seed* argument in the constructor. The *seed* is passed by a three-line subclass, which only passes the argument on to the mechanism of the library. The third-party code is not changed. The absence of the argument is recorded as a finding.
5. Version of the example distributed with Mesa. The version analysed is the one of the latest published version of the library (3.5.4). The main branch of the repository is run with the same tests, for comparison.
6. Additional condition for the Mesa example. The default value of the population is 10 nodes. The calibration is run with the default value, as the protocol requires, and also with 1,000 nodes, a population equal to that of EclesiaSim. Both conditions are reported.
7. Tests written from the history of the source repository, and not from the adapted battery, are identified as such and are not counted among the defects revealed by the checks.
8. Tolerance of the statistical tests. A proportion observed in n draws is accepted when it stays within 4 standard errors of the documented value.
