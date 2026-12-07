# Orchestrator GUI — miroir lisible par un humain (français)

> **Non en vigueur :** ce miroir n'est pas l'autorité. Le texte gouvernant est `spec/acpgen_and_monitor.spec`, et le composant qu'il décrivait a été retiré à `bf2a923`.
>
> Dérivé de `spec/acpgen_and_monitor.spec` — l'autorité gouvernante ; ce miroir n'énonce aucune règle qu'elle n'énonce pas.

## Ce que c'est

Une interface web, servie depuis un conteneur Docker, pour piloter le flux des
runs de l'ACP (agent control plane) et les profils des agents dans `agents/`.
Elle remplace l'idée initiale d'une fenêtre tkinter locale.

## Ce qu'on peut faire avec

### Orchestrator

- **orchestration** : le plan de contrôle d'agents local : la console `orchestration`
  (create/start/status/show/stop/resume/retry/approve, détection et contrôle des
  agents, sandboxes, transcripts, serveur MCP, GUI de monitoring), la structure
  des modules, les garde-fous, les tokens à deux phases, les codes de sortie et
  les règles de phase des runs.
- La console n'attend jamais sur stdin : quand une étape échoue avec des
  décisions opérateur ouvertes, elles sont imprimées (`The agent needs
  operator decisions …`) et le run sort avec le code 1 en `prod` ; en `dev` rien
  ne bloque et l'étape est relancée. Pour répondre au clavier, il faut le demander avec `start RUN_ID
  --stdin`. `create` ne pose pas de question. Une étape en échec est
  relancée jusqu'à 50 fois par défaut (`--max-retries`). Aucun journal de
  questions n'est écrit sous `/docs/<spec_name>.spec` : les décisions ouvertes
  sont persistées dans le registre des questions du magasin de la console
  (voir `docs/tasks/orchestrator-gui.md`).
- `create`, `start <fichier-spec>` et `sandbox run` portent `--phase
  {dev,prod}` : la phase est enregistrée à la création de la run
  (`runs.phase`, provenance `runs.phase_source` — `explicit` avec opérande,
  `default` sinon, valeur par défaut `dev`) et elle est fixée pour toute la
  vie de la run : `start RUN_ID --phase …` sur une run existante est refusé
  (`Error: --phase is set when the run is created; create a new run to change
  it.`). Elle se lit `  phase <valeur>` sur chaque ligne de `list` et en
  ligne 1 de `status`. `issue-token --sandbox NAME sandbox_run` exige
  `--phase` ; toute autre opération `issue-token` l'interdit.
- L'orchestrator est aussi intégrer dans gui pour pouvoir déclenché un flux sur les .spec ou .md en francais et anglais 

### Monitoring

- **Surveiller** : `achat runs list`, `achat status RUN_ID [--watch]`,
  `achat show RUN_ID STEP`, `achat transcript RUN_ID [--raw] [--last N]`.
- **Contrôler** (mutant, protégé par token) : `achat issue-token RUN_ID
  {stop,resume,retry}` puis `achat stop|resume|retry RUN_ID --token …`. Sans
  token valide, inutilisé et non expiré, l'action est refusée.
- **Maintenir** : `achat rotate-transcripts [--max-bytes N] [--dry-run]` gzippe
  les transcripts trop gros.
- **GUI** : `achat monitor` — fenêtre tkinter locale (polling lecture seule,
  suivi en direct, WSL/SSH-X11/Windows natif, modale
  `default="no"` pour la seule action mutante).
- **MCP** : `mcp` — serveur stdio JSON-RPC, outils lecture seule
  (`runs_list`, `status`, `show`, `transcript`) ; les outils mutants exigent un
  token.
- **Olloma** : le suivi du trafic Docker et l'inspection ne sont pas livrés —
  un second contrôle dépenserait la seule action mutante de la surface locale
  (élément refusé, voir `docs/tasks/orchestrator-gui.md`).

## Gestion des Flux et Pofile agent

- **Suivre le flux** : liste des runs, statut de chaque étape rafraîchi chaque
  seconde, visionneuse de transcript avec suivi en direct, le tout redacté
  (`***REDACTED***`).
- **Voir les questions en attente** : les décisions opérateur (OD) et les
  questions de clarification ouvertes, chacune avec ses options numérotées et
  l'option `recommended` clairement marquée. La page ne fait que les afficher —
  les réponses passent par l'`operator_delegate` dans le thread primaire.
- **Parcourir les profils** : chaque profil `agents/*.md` avec la dimension de
  qualité qu'il gate ; une édition de profil ne passe que par un brouillon
  derrière une confirmation explicite.
- **Piloter le hub** : une API REST (`/api/hub/*`) pour qu'un hub externe lise
  le statut agrégé, récupère les interrogations en attente, délivre leurs
  réponses sous un token hub à usage unique, et monitore les jobs (étapes,
  tentatives, retries, temps écoulé, registre des décisions). Chaque appel hub
  est journalisé et redacté.

## Gestion des abonnements et clés agent

Une page **Fournisseurs IA** affiche chaque fournisseur d'agents présent sur
la machine. Propre à cette machine : tes abonnements et tes clés ne sont
jamais partagés avec un projet commun.

- **Une carte par fournisseur** — Anthropic (Claude Code), Google
  (Antigravity), OpenAI (Codex CLI), Mistral (Vibe CLI), OpenRouter (par
  OpenCode), Qwen Code (Alibaba), Kimi Code (Moonshot AI) : bouton
  « Utiliser ce fournisseur », version installée, état « Connecté » ou
  « Prêt pour les agents ».
- **Deux modes d'authentification** :
  - **Abonnement** : aucun champ de clé — la CLI Codex est « sur abonnement
    uniquement », elle ne prend pas de clé API.
  - **Clé API** : champ masqué (`…FwAA`) avec « Remplacer la clé »,
    « Enregistrer », « Retirer la clé ». La clé reste sur cette machine, dans
    un fichier réservé à ton compte (ou dans le fichier de configuration de la
    CLI) ; elle n'est jamais réaffichée ni partagée avec un projet, et aucun
    secret n'entre dans le conteneur (R-OG-4.3).
- **Suivi d'utilisation** : pourcentage consommé et remise à zéro (session,
  `weekly_all`, fenêtre de 7 jours, abonnement mensuel) ; quota épuisé avec
  la date de refus et le relevé au dernier appel de la CLI ; quand le
  fournisseur ne publie pas de pourcentage (Antigravity), la mesure du hub :
  jetons consommés sur la fenêtre en cours, estimation tirée des fenêtres
  épuisées, avec le détail des runs.
- **Bouton « Tester »** : nombre de modèles détectés (0 modèle quand rien
  n'est branché).
- **Agents pas encore branchés** (Qwen Code, Kimi Code) : connexion dans un
  terminal WSL avec vos propres CLI de fournisseur (ou un script d'assistance
  côté hôte nommé `./host_bridge/agent_clis_setup.sh` si vous en gardez un sur
  la machine — ce dépôt ne le porte pas, donc son absence est un prérequis côté
  hôte et non un livrable manquant), ou directement `qwen`, puis
  `kimi login --region global` ; une fois connectés, le hub peut s'en
  servir comme les autres. Pour Kimi, l'abonnement Kimi for Coding
  (kimi.com) n'est pas lu ici ; le mode clé API montrerait le solde Moonshot.
- **Ollama (modèle local)** : carte « Activé » — image
  `ollama/ollama:0.40.21`, version démarrée, GPU NVIDIA, bouton « Arrêter »,
  API compatible OpenAI sur `http://127.0.0.1:11434/v1` (boucle locale
  uniquement : Ollama n'a pas d'authentification ; arrêter garde les modèles).
  Liste des modèles avec taille et quantification ; « Mesurer » sonde les
  outils natifs (appel d'outil natif → le modèle peut faire un run d'agent ;
  réponse en texte → réservé aux Discussions), « Télécharger » /
  « Désinstaller » rendent ou récupèrent ses gigaoctets. Ses modèles servent
  les Discussions et, avec outils natifs mesurés, les runs d'agents par
  OpenCode — plus lent et moins capable qu'un modèle en ligne, à réserver aux
  tâches simples.

## Comment ça tourne

`docker build` depuis le Dockerfile à côté de la spec, puis `docker run` avec
l'état de la console monté en lecture seule et le port publié sur la boucle
locale uniquement (`127.0.0.1`). Un bind non-loopback est refusé. Aucun secret
n'entre dans l'image ni dans son environnement. Arrêt propre sur SIGTERM.


## Où sont les règles

Toutes les clauses normatives, tables de routes, IDs d'exigences (`R-OG-*`) et
critères d'acceptation sont dans [spec/acpgen_and_monitor.spec](../old_spec/acpgen_and_monitor.spec)
[AGENTS.md](../AGENTS.md) pour le flux de l'équipe de construction de se projet et le pin du blob. On ne construit pas le gui de monitoring.spec
