# Orchestrator GUI — miroir lisible par un humain (français)

> **Non en vigueur :** ce miroir n'est pas l'autorité. Le texte de composant qu'il reflète, la partie D de `old_spec/acpgen_and_monitor.spec`, est en **révision v2.1**, un brouillon non en vigueur.
>
> Dérivé de la partie D de `old_spec/acpgen_and_monitor.spec` — cette partie est l'autorité unique ; ce miroir n'énonce aucune règle qu'elle n'énonce pas.
>
> Historique : le texte des versions v1.0 à v1.2 a été retiré de `spec/` à `bf2a923`. Il a été restauré en v2.0 et se trouve désormais en v2.1, toujours à l'état de brouillon, non en vigueur.

## Ce que c'est

Une interface web pour le flux des runs de l'ACP (agent control plane) et les
profils des agents dans `agents/`. Elle remplace l'idée initiale d'une fenêtre
tkinter locale. Ce cycle, la page et le service d'écriture côté hôte tournent
sur l'hôte, en boucle locale uniquement ; la moitié conteneur a été reportée au
cycle suivant (R-OG-14.5).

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
- La console écrit le plan de chaque run dans `docs/plans/run-<RUN_ID>-plan.md`
  (R-A-54). Une run découpée en incréments continue jusqu'au dernier et n'est
  livrée qu'à ce moment (R-A-55).
- `create`, `start <fichier-spec>` et `sandbox run` portent `--phase
  {dev,prod}` : la phase est enregistrée à la création de la run
  (`runs.phase`, provenance `runs.phase_source` — `explicit` avec opérande,
  `default` sinon, valeur par défaut `dev`) et elle est fixée pour toute la
  vie de la run : `start RUN_ID --phase …` sur une run existante est refusé
  (`Error: --phase is set when the run is created; create a new run to change
  it.`). Elle se lit `  phase <valeur>` sur chaque ligne de `list` et en
  ligne 1 de `status`. `issue-token --sandbox NAME sandbox_run` exige
  `--phase` ; toute autre opération `issue-token` l'interdit.
- L'orchestrateur est aussi intégré à l'interface web pour déclencher un flux
  sur les fichiers `.spec` ou `.md`, en français et en anglais (R-OG-11).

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
- **Ollama** : le suivi du trafic Docker et l'inspection ne sont pas livrés —
  un second contrôle dépenserait la seule action mutante de la surface locale
  (élément refusé, voir `docs/tasks/orchestrator-gui.md`).

## Gestion des flux et des profils d'agent

- **Suivre le flux** : liste des runs, statut de chaque étape rafraîchi chaque
  seconde, visionneuse de transcript avec suivi en direct, le tout redacté
  (`***REDACTED***`).
- **Voir les questions en attente** : les décisions opérateur (OD) et les
  questions de clarification ouvertes, chacune avec ses options numérotées et
  l'option `recommended` clairement marquée. La page ne fait que les afficher —
  les réponses passent par l'`operator_delegate` dans le thread primaire.
- **Parcourir les profils** : chaque profil `agents/*.md` avec la dimension de
  qualité qu'il gate. La surface est en lecture seule : aucun contrôle
  d'édition, d'enregistrement, de dépôt ou de brouillon (R-OG-7.5).
- **Piloter le hub** : une API REST (`/api/hub/*`) pour qu'un hub externe lise
  le statut agrégé, récupère les interrogations en attente et surveille les jobs
  (étapes, tentatives, retries, temps écoulé, registre des décisions). Le hub
  lit seulement : aucune route servie ne répond à une question et aucune ne
  frappe ni ne consomme de token (R-OG-6.2, R-OG-10.7) ; chaque appel hub est
  journalisé et redacté (R-OG-10.5).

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
  - **Clé API** : la zone de clé ne porte aucun caractère de clé et aucun
    contrôle — une forme masquée constante (`********`) et, en texte inerte,
    la commande hôte qui pose la clé. La clé reste sur cette machine, dans un
    fichier réservé à ton compte (ou dans le fichier de configuration de la
    CLI) ; elle n'est jamais réaffichée ni partagée avec un projet, et aucun
    secret n'entre dans le conteneur (R-OG-12.3, R-OG-4.3).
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

**Pas dans cette version.** Cinq contrôles fournisseurs sont refusés ce cycle et
affichent une ligne `not in this build` nommant leur clause : les pourcentages
d'utilisation (R-OG-12.4), la mesure propre au hub (R-OG-12.5), le bouton
« Tester » (R-OG-12.6), « Mesurer » / « Télécharger » / « Désinstaller »
(R-OG-13.3) et la sonde d'appel d'outil natif (R-OG-13.4). La règle qui les
affiche est R-OG-13.5 ; les clauses restent dans le texte de composant.

## Comment ça tourne

Ce cycle, la page et le service d'écriture côté hôte tournent sur l'hôte, en
boucle locale uniquement (`127.0.0.1`), et un bind non-loopback est refusé.
Chaque lecture ouvre l'état de la console en lecture seule ; l'unique service
d'écriture est le seul ouvreur en écriture (R-OG-14.1, R-OG-14.4). Aucun secret
n'entre dans une réponse, une ligne de journal, une ligne d'audit ou un fichier
suivi (R-OG-8.7).

La moitié conteneur — `docker build` depuis le Dockerfile à côté de la spec,
`docker run` avec l'état de la console monté en lecture seule et le port publié
sur la boucle locale uniquement, et l'arrêt propre sur SIGTERM — a été reportée
au cycle suivant, qui la rouvre avec une image figée par condensat et son
relevé de vulnérabilités (R-OG-14.5).

## Où sont les règles

Toutes les clauses normatives, tables de routes, IDs d'exigences (`R-OG-*`) et
critères d'acceptation sont dans la partie D de [acpgen_and_monitor.spec](../old_spec/acpgen_and_monitor.spec),
révision v2.1, un brouillon non en vigueur. Le reste de ce fichier est
l'autorité gouvernante, et [AGENTS.md](../AGENTS.md) porte le flux de l'équipe de construction de ce
projet et le pin du blob. On ne construit pas le gui de monitoring.spec.
