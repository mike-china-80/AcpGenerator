# AcpGenerator — autorité — miroir lisible par un humain (français)

> Derived from old_spec/acpgen_and_monitor.spec — le fichier .spec est l'unique
> autorité ; ce miroir n'énonce aucune règle que le .spec n'énonce pas.

## Ce que c'est

L'autorité de release du dépôt (release v2.5.0). Un seul fichier fusionne quatre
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
  est atteinte en citant le §11.5 plutôt qu'en le réécrivant. §11.6 : la console
  écrit le plan de chaque run dans `docs/plans/run-<RUN_ID>-plan.md` après `plan`
  et `plan-review`, et commite ce seul fichier sur une branche `task/*`. §11.7 :
  une run découpée en incréments continue jusqu'à ce que `validate` n'en liste
  plus aucun, et n'est livrée qu'à ce moment ; un cycle qui ne raccourcit pas la
  liste coûte un retry. §11.8 : en `dev`, le troisième refus de suite de `review`
  ou `validate` est accepté, ses constats étant notés comme réserves. §11.9 : la planification reçoit ce
  qui a été refusé aux runs précédentes.
- **Partie B** — `acpgen`, le générateur de mappings : de la découverte des
  métadonnées CDC_view jusqu'à la génération du modèle Raw Data Vault 2.1 et au
  déploiement ODT.
- **Partie C** — un simple pointeur : le composant de monitoring `achat` vit dans
  [old_spec/monitoring.spec](monitoring.spec) ; la partie C ne porte aucune clause de
  comportement.
- **Partie D** — le composant web de l'orchestrateur (`R-OG-*`), un brouillon
  non en vigueur.

## Comment la lire

- Le tableau d'en-tête porte l'unique ligne `Version` que tout lecteur résout
  (version de release) ; chaque partie porte une ligne `Component version`.
- Les clauses normatives utilisent les mots-clés RFC 2119 et des IDs stables
  (`R-A-nn`, `R-B-nn`) ; chaque clause est accompagnée d'une ligne
  `*Check:*` d'acceptation.
- Le §0 du fichier énonce la porte d'approbation : une proposition du Product
  Designer ou de l'Architecte ne remplace jamais une clause toute seule.
- Les ensembles de clauses de sécurité sont épinglés par blob (sha256 + nombre de
  lignes dans `orchestration/pins.py`) ; une écriture de la spécification déplace
  le blob et invalide les verdicts jusqu'à re-review au nouveau blob.

## Points d'entrée

- Nouvelle demande ? Lire `AGENTS.md` d'abord, puis la partie A §5 (commandes
  de step autorisées) et §16-§19 pour le plan de contrôle, la partie B §5 pour
  l'ensemble des commandes `acpgen`.
- Monitoring d'`achat` ? [old_spec/monitoring.spec](monitoring.spec) pour les
  règles du composant. Le composant web de l'orchestrateur est la partie D de
  [acpgen_and_monitor.spec](acpgen_and_monitor.spec), un brouillon non en
  vigueur ; ses miroirs lisibles sont
  [orchestrator_gui.md](../spec/orchestrator_gui.md) et
  [orchestrator_gui.fr.md](../spec/orchestrator_gui.fr.md).
- Flux de l'équipe et profils de rôles ? [AGENTS.md](../AGENTS.md) « Team
  workflow » et le répertoire `agents/`.
