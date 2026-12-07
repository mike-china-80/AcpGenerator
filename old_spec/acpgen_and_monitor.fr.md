# AcpGenerator — autorité — miroir lisible par un humain (français)

> Derived from spec/acpgen_and_monitor.spec — le fichier .spec est l'unique
> autorité ; ce miroir n'énonce aucune règle que le .spec n'énonce pas.

## Ce que c'est

L'autorité de release du dépôt (release v2.3.0). Un seul fichier fusionne trois
parties, chacune avec sa propre numérotation :

- **Partie A** — le plan de contrôle d'agents local : la console `orchestration`
  (create/start/status/show/stop/resume/retry/approve, détection et contrôle des
  agents, sandboxes, transcripts, serveur MCP, GUI de monitoring), la structure
  des modules, les garde-fous, les tokens à deux phases, les codes de sortie et
  les règles de phase des runs. Le §11.5 enregistre ce qu'on demande à une run
  bloquée et comment : le registre des questions, son bloc à 80 colonnes, le
  masque appliqué à l'écriture et à chaque impression, et l'estampille
  d'identité de l'écrivain. La console n'attend jamais sur stdin : seul
  `start --stdin` pose des questions. Rien
  ne bloque dans une run `dev`.
  `--max-retries` vaut 50 par défaut. La section 20 documente la fin d'une run : le flux
  ACP, les onze profils `agents/` avec la dimension que chacun gate (dont
  `operator_delegate`, qui n'en gate aucune), et la console, dont la présentation
  est atteinte en citant le §11.5 plutôt qu'en le réécrivant.
- **Partie B** — `acpgen`, le générateur de mappings : de la découverte des
  métadonnées CDC_view jusqu'à la génération du modèle Raw Data Vault 2.1 et au
  déploiement ODT.
- **Partie C** — un simple pointeur : le composant de monitoring `achat` vit dans
  [spec/monitoring.spec](monitoring.spec) ; la partie C ne porte aucune clause de
  comportement.

## Comment la lire

- Le tableau d'en-tête porte l'unique ligne `Version` que tout lecteur résout
  (version de release) ; chaque partie porte une ligne `Component version`.
- Les clauses normatives utilisent les mots-clés RFC 2119 et des IDs stables
  (`R-A-nn`, `R-B-nn`) ; chaque clause est accompagnée d'une ligne
  `*Check:*` d'acceptation.
- Le §0 du fichier énonce la porte d'approbation : une proposition du Product
  Designer ou de l'Architecte ne remplace jamais une clause toute seule.
- Les ensembles de clauses de sécurité sont épinglés par blob (sha256 + nombre de
  lignes dans `tests/test_spec_blob_pin.py`) ; une écriture sous `spec/` déplace
  le blob et invalide les verdicts jusqu'à re-review au nouveau blob.

## Points d'entrée

- Nouvelle demande ? Lire `AGENTS.md` d'abord, puis la partie A §5 (commandes
  de step autorisées) et §16-§19 pour le plan de contrôle, la partie B §5 pour
  l'ensemble des commandes `acpgen`.
- Monitoring d'`achat` ? [spec/monitoring.spec](monitoring.spec) pour les
  règles du composant. La spécification `orchestrator_gui` est **retirée** de
  `spec/` et n'est **pas en vigueur** : aucune clause de ce build n'en
  provient. Il reste son miroir lisible par un humain
  [orchestrator_gui.md](../spec/orchestrator_gui.md) (français :
  [orchestrator_gui.fr.md](../spec/orchestrator_gui.fr.md)). Le composant ne revient que
  par la porte d'approbation de l'autorité, comme amendement de la partie A
  section 2 revu au blob qu'il crée (trace :
  [la note de coupe de release v2.3.0](../docs/tasks/acpgen-v2.3.0-release-cut.md)
  section 2.9).
- Flux de l'équipe et profils de rôles ? [AGENTS.md](../AGENTS.md) « Team
  workflow » et le répertoire `agents/`.
