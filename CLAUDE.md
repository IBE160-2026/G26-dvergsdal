@AGENTS.md

@docs/sensorveiledning/sensorveiledning-del1.md

## Sesjonslogg

Når en oppgave eller økt avsluttes, før sluttoppsummeringen, bruk `sesjonslogg`-skillen: dokumenter Oppgave + Plan + Resultat + åpne punkter i `.logs/<bruker>/`, og før åpne punkter i `.logs/<bruker>/issues.md`. Skillen committer loggfila. Etter loggen pusher du grenen, åpner en pull request og slår den sammen når sjekkene er grønne (Rikke ga denne tillatelsen 2026-11-30, i stedet for at hun pusher selv). Du pusher aldri til `main` direkte, og aldri med `--force`. Gruppens egne regler for commit og språk gjelder foran dette.
