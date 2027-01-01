# Orchestrator GUI — spécification de travail (français)

> Version française de [orchestrator_gui.md](orchestrator_gui.md), la
> spécification de travail de l'interface web. Elle reprend les clauses
> `R-OG-*` de la partie D de `old_spec/acpgen_and_monitor.spec`, amendées ici pour la v2.5.0.
> Les règles propres à la console (partie A) s'appliquent toujours.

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

- **Surveiller** : la liste des runs, l'état de chaque étape, l'historique des
  tentatives et le transcript redacté avec suivi en direct.
- **Contrôler** (mutant, confirmé) : stop, resume et retry.
- **Maintenir** : rotation et compression des transcripts trop gros.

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

**Nouveau en v2.5.** Les cinq contrôles fournisseurs refusés auparavant
agissent (R-OG-12.4 à 12.6, 13.3, 13.4), les actions de la page fonctionnent sur
cet hôte (R-OG-16), l'utilisation est lue selon R-OG-17, et dix thèmes sont
proposés (R-OG-18). La page d'un run montre ses étapes,
le transcript lisible de chacune et le plan (R-OG-19). Une fenêtre de lancement
choisit un agent et un modèle par étape (R-OG-20).

## Version et journal des changements

| Version | Date | Changement |
| --- | --- | --- |
| `v2.9.12` | 2027-01-01 | La demande de la version v2.9.12 : les délégations d'un run vibe sont enregistrées en direct depuis ses notifications ACP et reconstituées depuis ses transcripts de forme ACP, puis rapportées sur chaque surface servie — carte 2D, vue 3D, liste et analyse du run (R-OG-100, R-OG-64.6, R-OG-64.7, R-OG-64.8) ; le drapeau `reported`, la cascade de phrases et le cas 5 sont indexés sur l'ensemble déclaré `REPORTING_KINDS` plutôt que sur `claude` seul (R-OG-64.5, R-OG-68.6, R-OG-70.5, R-OG-77.2, R-OG-82.6, R-OG-86.4). |
| `v2.9.11` | 2027-01-01 | Correctifs trouvés à l'usage de v2.9.10 : l'usage de Vibe est lu avec le plan connecté (R-OG-96.4), un fichier `VERSION` absent est créé (R-OG-24.5), un titre à trait d'union n'est pas un increment (R-OG-81.2), les étapes en lecture seule peuvent lire les profils de rôle (R-OG-24.4), et le fichier de décisions ne bloque jamais une livraison (R-OG-98.1). |
| `v2.9.10` | 2026-12-31 | La demande de la version v2.9.10 : le bloc `acp-tasks` est décrit une fois avec un exemple littéral, la porte du plan-review lance l'analyseur et une étape s'arrête après 3 échecs identiques (R-OG-95, amende R-OG-81), l'usage vient d'une seule fonction avec une valeur ou une raison fermée partout (R-OG-96, amende R-OG-89), une livraison faite à la main est enregistrée (R-OG-97, amende R-OG-85), une étape en lecture seule ne bloque jamais la livraison (R-OG-98, amende R-OG-83), et une étape incertaine peut changer de modèle avec accusé (R-OG-99, amende R-OG-91.2). |
| `v2.9.9` | 2026-12-31 | La demande de la version v2.9.9 : l'utilisation de Vibe est lue depuis le `/usage` de son propre CLI dans la forme non interactive mesurée d'abord, avec le `account/read` du serveur d'application comme repli dans la source, et la phrase de l'absence de lecture ne blame plus le CLI quand il porte `/usage` (amende R-OG-52.3, R-OG-89.1), les pages sondées portent une bannière d'attention quand le nombre de questions ouvertes d'un run passe de zéro (R-OG-92), et une carte Alertes par événement règle écran et son pour chacun des quatre événements (R-OG-93) ; les personas de mascotte et les actions distantes façon Telegram des forks WaveMascot ne sont délibérément pas portés (R-OG-94). |
| `v2.9.8` | 2026-12-28 | La demande de la version v2.9.8 : le processus git de la livraison reçoit les variables Windows dont git a besoin et un run dont la livraison a échoué se lit `completed, delivery failed` (R-OG-85), Lecture rejoue tout le run dans la vue 3D (R-OG-86), la page d'une étape pagine ses transcriptions côté serveur (R-OG-87), la console est prouvée sur un autre projet git (R-OG-88), l'utilisation n'est jamais affichée vide (R-OG-89), un plan ne donne jamais à une tâche un fichier que la console ne fusionne pas (R-OG-90), et l'agent et le modèle d'une étape qui n'a pas tourné se changent par une commande auditée (R-OG-91). Amende R-OG-20.3, 29.2, 52, 57, 63.4, 69, 81 et 83. |
| `v2.9.7` | 2026-12-28 | La demande de la version v2.9.7 : le plan déclare ses tâches dans un bloc `acp-tasks` et plan-review rejette un plan à plusieurs increments qui ne déclare ni bloc ni fichier série partagé (R-OG-81), une délégation helper est étiquetée `helper (<type>)` au lieu de `unidentified` (R-OG-82), une livraison échouée marque le run `delivery failed` et affiche la commande de nouvelle tentative et le commit en attente (R-OG-83), et la vue 3D est une vraie scène WebGL2 avec la vue SVG en repli (R-OG-84). Amende R-OG-19.4, 23.1, 29.2, 57, 63.4, 64.1, 68, 76 et 77. |
| `v2.9.6` | 2026-12-27 | La demande de la version v2.9.6 : une interruption de l'opérateur arrête le run et n'est jamais relancée (R-OG-74), « Mesurer » dit si un modèle local peut tenir une étape (R-OG-75), la vue 3D est un graphique en trois dimensions (R-OG-76), chaque étape ou lien omis dit pourquoi, avec sa preuve (R-OG-77), « Tester » lit et enregistre les modèles et l'utilisation de chaque fournisseur (R-OG-78) et peut mettre à jour le client (R-OG-79), et un modèle que le catalogue enregistré ne connaît pas ne fait plus échouer un run avant une actualisation (R-OG-80). Amende R-OG-8.1, 12.6, 13.4, 20.5, 35.2, 46.1, 63.4, 67.1, 67.3, 69.2, 69.7, 70.1, 70.2, 70.3, 73 et 73.2. La revue ajoute R-OG-73.9 : une étape qui n'écrit pas refuse toute demande de permission d'un client ACP. |
| `v2.9.5` | 2026-12-17 | La demande de l'opérateur après la v2.9.4 : un modèle de l'Ollama de cette machine est un agent de la console, dans Consulter et dans les runs, et les actions de la page Ollama agissent sur les grands modèles (R-OG-73). |
| `v2.9.4` | 2026-12-17 | La demande de la version v2.9.4 : un modèle par défaut pour le fournisseur choisi, et chaque modèle choisi dans une liste (R-OG-67), l'analyse d'un run montrant qui a été sollicité (R-OG-68), la vue 3D rejouant un run réel contre le flux déclaré (R-OG-69), une lecture du pourquoi un run a différé du flux déclaré (R-OG-70), choisir et ajouter un projet git cible depuis la page Lancer (R-OG-71), et la liste de modèles de Consulter avec un lien Consulter dans le menu de chaque page (R-OG-72). L'en-tête reste inchangé (R-OG-58.6). |
| `v2.9.3` | 2026-12-16 | La demande de la version v2.9.3 : consulter n'importe quel modèle depuis la console et garder ce qui est retenu pour la prochaine spécification (R-OG-59), les points retenus de la revue Gemini des autres écrans (R-OG-60), `agy` comme agent de la console via ACP (R-OG-61), une page Lancer qui montre ses valeurs par défaut et offre un seul agent et modèle pour toutes les étapes (R-OG-62), la carte de qui parle à qui dans quelle phase, en 2D puis en 3D (R-OG-63), l'enregistrement de qui a réellement parlé à qui dans chaque run (R-OG-64), les runs triés par colonne, le plus récent d'abord (R-OG-65) et la version affichée dans le pied de page de chaque page (R-OG-66). L'amendement de cette version est `S1-65` de `old_spec/acpgen_and_monitor.spec`. |
| `v2.9.2` | 2026-12-14 | La demande de la version v2.9.2 : la page Runs montre les runs et aucune question (R-OG-54), la page Questions ne garde que les questions ouvertes (R-OG-55), une question reçoit sa réponse depuis la page et les réponses lancent un run de correction (R-OG-56, qui amende la règle selon laquelle rien n'est répondu depuis la page), un run est marqué en échec (R-OG-57), et les points retenus de la revue Gemini des pages Runs et Fournisseurs (R-OG-58). L'amendement de cette version est `S1-64` de `old_spec/acpgen_and_monitor.spec`. |
| `v2.9.1` | 2026-12-14 | La demande de la version v2.9.1 : le sélecteur de thème passe dans l'en-tête de chaque page (R-OG-51), des barres d'usage pour Claude, Antigravity, Codex et Vibe avec un rafraîchissement automatique de la page Fournisseurs (R-OG-52, qui amende R-OG-39), et une seule console par port avec une page qui correspond à son serveur (R-OG-53). L'amendement de cette version est `S1-63` de `old_spec/acpgen_and_monitor.spec`. |
| `v2.9.0` | 2026-12-14 | La demande de la version v2.9.0 : une identité de centre de contrôle pour toute la console, une navigation persistante et un seul système de design révisé sur place (R-OG-47), une page Runs qui s'ouvre sur l'état de l'environnement avec une carte d'activité des agents, une page de run, une page Lancement et quatre pages refaites dans le même langage (R-OG-48), une critique de design indépendante et une assurance qualité (R-OG-49) et un run qui reprend de lui-même après une limite d'usage (R-OG-50, qui amende R-OG-37.1). L'amendement de cette version est `S1-62` de `old_spec/acpgen_and_monitor.spec`. |
| `v2.8.0` | 2026-12-13 | La demande de la version v2.8.0 : une refonte visuelle des pages Lancement, Runs et Fournisseurs que l'opérateur peut juger (R-OG-38), l'utilisation de la page Fournisseurs lue pour toute la page à chaque chargement et dessinée en barres (R-OG-39), l'agent et le modèle de chaque étape (R-OG-40), des pages qui se rafraîchissent seules (R-OG-41), un test plus exigeant de l'UX et de l'UI avec au moins trois tours de design (R-OG-42), l'avis sur l'interpréteur mesuré à nouveau sur CPython 3.14.8 ou plus avec SQLite 3.54.0 ou plus (R-OG-43), l'UTF-8 maintenu comme norme (R-OG-44), une suite de tests plus courte qui passe quel que soit celui qui la lance (R-OG-45) et une étape qui attend sans rien faire, terminée et relancée (R-OG-46). L'amendement de cette version est `S1-61` de `old_spec/acpgen_and_monitor.spec`. |
| `v2.7.2` | 2026-12-10 | Une correction de la version v2.7.1 : une étape qui signale une limite d'usage arrête le run sans consommer de reprise et n'écrase jamais le plan (R-OG-37), les prompts de planification portent les règles de coût, et le brief visuel, l'outil de rendu et les budgets de tâche de R-OG-38 sont spécifiés pour la prochaine refonte. L'amendement de cette version est `S1-60` de `old_spec/acpgen_and_monitor.spec`. |
| `v2.7.1` | 2026-12-10 | La demande de la version v2.7.1 : une révision des thèmes (R-OG-34), une carte Ollama utilisable (R-OG-35) et des jauges d'usage qui lisent (R-OG-36). Les dix thèmes sont mesurés, chaque paire en échec est réparée, les jetons sont définis une seule fois, la page reçoit un favicon, et des thèmes candidats (certains tirés du contexte du projet) sont proposés à l'opérateur. Rien d'autre ne change : aucune route autre que la route de favicon de `R-OG-34.5`, et aucun contrôle autre que le sélecteur de thème et ceux de la carte Ollama. L'amendement de cette version est `S1-59` de `old_spec/acpgen_and_monitor.spec`. |
| `v2.7.0` | 2026-12-09 | La demande de la version v2.7.0 : l'étape d'implémentation exécute les tâches indépendantes en parallèle, un agent développeur par tâche dans son propre worktree et sa sous-branche, jusqu'à une limite par run (20 par défaut), fusionnées une à une dans la branche de tâche, le Project Lead résolvant les conflits (R-OG-23), et un run peut cibler un autre projet git enregistré, avec les profils de la console surchargeables et la version lue dans le fichier `VERSION` du projet (R-OG-24), l'autorité de version passe à cette spécification (R-OG-25) et la vérification est plus rapide : contrôles par tâche, suite répartie par tranches et revues en parallèle (R-OG-26), et toute heure affichée par les pages est dans le fuseau du système du lecteur (R-OG-27) et la transcription lisible ne montre aucune ligne d'attente (R-OG-28), et la fenêtre de lancement peut livrer à la fin, par défaut (R-OG-29), l'UTF-8 est la norme partout (R-OG-30), et la page de lancement n'a rien de désactivé faute de preuve (R-OG-31), Claude peut exécuter des étapes comme agent (R-OG-32), et deux spécialistes du design, un analyste UX et un designer UI, remplacent le product designer (R-OG-33). L'autorité de version passe à ce fichier avec l'amendement `S1-57` de `old_spec/acpgen_and_monitor.spec`, et la norme UTF-8 sans repli ASCII est inscrite avec `S1-58` (`R-OG-25`, `R-OG-30`). |
| `v2.6.0` | 2026-12-09 | La demande de la version v2.6.0 : chaque champ de modèle est une liste déroulante alimentée par le catalogue de l'agent (R-OG-20.5), une section repliée donne à chaque rôle son agent et son modèle (R-OG-20.6, R-OG-20.7), toute nouvelle demande commence par créer sa branche de tâche (R-OG-21), les contrôles marchent et les pages tiennent (R-OG-22, `S1-56`), la lecture d'utilisation se fait à chaque chargement de la page Fournisseurs (R-OG-17.1), Claude est toujours listé (R-OG-12.8) et une demande d'arrêt ferme toujours le run (R-OG-16.5). Le profil du product designer est réécrit sur autorisation de l'opérateur. |
| `v2.5.0` | 2026-12-08 | La demande de la version v2.5.0 : les actions de la page marchent sur cet hôte (R-OG-16), l'utilisation est lue d'abord dans la CLI du fournisseur (R-OG-17), « Test » et les actions de modèle Ollama agissent (R-OG-12.4-12.6, R-OG-13.3-13.5), dix thèmes sont proposés (R-OG-18), la page d'un run montre ses étapes, un transcript lisible et son plan (R-OG-19), et une fenêtre de lancement choisit un agent et un modèle par étape (R-OG-20). Le jeu d'amendements de l'autorité est `S1-42` à `S1-48`, en trois écritures : `S1-42` à `S1-46` au premier incrément, `S1-47` quand `orchestration/web/document.py` est arrivé, et `S1-48` à la fin ; le texte de travail précise aussi qu'une étape est une ligne de la table `steps` et qu'une phase est le `dev` ou le `prod` du run. |
| `v2.4.0` | 2026-12-06 | Le premier cycle servi du composant : la page de boucle locale, les vues en lecture, le service d'écriture côté hôte et les trois actions exécutables. |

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

## Décisions de l'opérateur pour cette version

Prises le 2026-12-09 pour les questions ouvertes des runs `4bd0ee82e6c9` et
`30ab5bcbe71e`. Ce sont des décisions, pas des exigences : le run les applique et
note chaque amendement qu'il fait.

- **CISA KEV** (`4bd0ee82e6c9`, Q1) : répondu dans cette spécification plutôt que
  par une consultation manuelle. Le trou reste noté ; il se rouvre à la prochaine
  version ou dès qu'un des identifiants y figure. Aucun comportement d'ACP ne
  change.
- **CPython 3.14.7** (`4bd0ee82e6c9` Q2, `30ab5bcbe71e` Q2) : reporté.
  L'interpréteur Windows est en 3.14.10, qui porte les deux correctifs. WSL garde
  `python` 3.11.16 et `python3.14` 3.14.4, inchangés.
- **Fin de run déduite de lignes absentes** (`4bd0ee82e6c9` Q3) : laissé tel quel.
  Le constat reste noté, le développeur en est le responsable ; pas de garde dans
  cette version.
- **SQLite 3.50.4** (`4bd0ee82e6c9` Q4) : passer à la 3.54.0 ou plus, puis
  re-mesurer. C'est une action de l'opérateur sur l'hôte : installer un
  interpréteur qui l'embarque ; `python -c "import sqlite3;
  print(sqlite3.sqlite_version)"` donne la version. La console ne change pas pour
  cela.
- **Accents** (`4bd0ee82e6c9` Q5) : le bloc de questions affiche l'UTF-8, donc les
  accents français. Le run amende la section 5.2 point 8 et `R-A-24` de l'autorité
  par un item `S1`.
- **Approbation d'un plan antérieur** (`4bd0ee82e6c9`) : sans objet, ce plan a été
  livré en `v2.4.0`.
- **Moitié conteneur** (`30ab5bcbe71e` Q1) : reporté. Hors cycle : UI et service sur
  l'hôte, boucle locale seulement (`RS-01`).
- **Opt-in du store dégradé** (`30ab5bcbe71e` Q3) : reporté. Maintenu comme l'ITSO
  l'admet : hôte seulement, éteint par défaut, une ligne WARNING, refusé hors
  boucle locale.

## Exigences

Les mots-clés RFC 2119 sont écrits en anglais (SHALL = doit, SHALL NOT = ne doit
pas, MAY = peut). Chaque clause porte son critère d'acceptation *Check*. En cas
d'écart avec le fichier anglais, le fichier anglais gagne.

### 1. Portée

**Dans la portée.** La console `orchestration` vue du web (runs, étapes, phase,
décisions ouvertes, lancement d'un flux sur un fichier `.spec` ou `.md`, en
français ou en anglais, R-OG-11) ; le monitoring des runs exposé en
HTTP (R-OG-5) ; les profils `agents/` en lecture seule (R-OG-7) ; les lectures
REST du hub (R-OG-10) ; la page des fournisseurs IA avec abonnements et
utilisation, sans aucun caractère de clé ni contrôle (R-OG-12) ; le modèle local
Ollama (R-OG-13) ; l'accès au magasin et le service d'écriture côté hôte, qui
portent toutes les lectures et les trois actions exécutables (R-OG-14).

**Hors portée.** La surveillance du trafic Docker d'Ollama ;
un journal de questions écrit sous `docs/` ; toute écriture sous `spec/` depuis
l'interface ; tout paiement, panier ou action e-commerce réelle ; les caractères
de clé et les contrôles `Replace`, `Save`, `Remove` (R-OG-12.3) ; l'émission ou
la consommation de token servie et la route de réponse du hub (R-OG-10.7,
R-OG-6.2) ; l'édition des profils (R-OG-7.5) ; l'image, le fichier compose, le
healthcheck et le SIGTERM, reportés (R-OG-14.5).

### 2. Identifiants retirés

Ces quatre identifiants ne demandent rien et leurs numéros ne sont jamais
réutilisés : `R-OG-5.5` (`POST /api/tokens`, remplacé par R-OG-14.3),
`R-OG-5.6` (routes stop/resume/retry avec token servi, remplacées par R-OG-14.3
et R-OG-8.1), `R-OG-7.3` (édition d'un profil, remplacé par R-OG-7.5),
`R-OG-10.3` (réponse à une question par le hub, remplacé par R-OG-6.2 et
R-OG-10.7).

### 3. Glossaire

- **ACP** : le plan de contrôle d'agents, la console `orchestration`.
- **Run** : une exécution suivie, avec des étapes nommées.
- **OD** : décision opérateur, question à choix multiples.
- **Profil** : un fichier de rôle `agents/<id>.md`.
- **Fournisseur** : un éditeur dont la CLI d'agent tourne sur cette machine.
- **Bind loopback** : l'adresse d'écoute `127.0.0.1`.
- **Ouvreur en lecture seule** : l'unique chemin d'accès qui ouvre l'état de la
  console en `mode=ro` et n'écrit jamais (R-OG-14.4).
- **Contrôle du magasin** : le verdict au démarrage sur l'état de la console,
  `ENFORCED`, `DEGRADED` ou `UNMEASURED` (R-OG-4.9).
- **Service d'écriture côté hôte** : l'unique processus qui ouvre l'état en
  écriture, joint par son socket local déclaré (R-OG-14.1).
- **Token de service** : valeur à usage unique que le service frappe, garde et
  dépense ; jamais affichée (R-OG-14.3).
- **Refusé dans cette version** : prévu ici, non livré, affiché par une ligne
  `not in this build` nommant sa clause (R-OG-13.5).

### 4. Contraintes de plateforme (R-OG-4)

- R-OG-4.1 Le composant SHALL être livré en image Docker construite par
  `docker build` depuis un `Dockerfile` à côté de la spec : `FROM
  python:3.14-slim`, utilisateur non root, application copiée en lecture seule,
  `HEALTHCHECK` sur la route de statut loopback. Reporté avec R-OG-14.5.
  *Check* : le build réussit et le healthcheck devient sain.
- R-OG-4.2 Le port SHALL être publié sur `127.0.0.1` seulement ; un bind
  non-loopback SHALL être refusé par une ligne `Error: ` et le code 1, sans
  réafficher la valeur. La moitié « publication » est reportée (R-OG-14.5).
  *Check* : `ORCHESTRATOR_GUI_BIND=0.0.0.0` est refusé sans socket, le démarrage
  loopback équivalent ouvre son écoute.
- R-OG-4.3 L'état de la console SHALL être monté en lecture seule, et aucun
  secret SHALL NOT entrer dans le conteneur (image, environnement, requête
  servie). La moitié conteneur est reportée (R-OG-14.5) ; sa partie « ouvreur »
  est R-OG-4.7. *Check* : `docker inspect` ne montre aucun secret et une clé
  plantée n'est trouvée nulle part.
- R-OG-4.4 Le serveur SHALL s'arrêter proprement sur SIGTERM. Reporté
  (R-OG-14.5). *Check* : `docker stop` sort avec 0 dans le délai de grâce.
- R-OG-4.5 L'interface SHALL respecter WCAG 2.2 AA : utilisable au clavier,
  aucun sens porté par la couleur seule, focus visible. Le rendu pixel est hors
  d'atteinte sur cet hôte ; la partie en processus est vérifiée. *Check* : un
  passage au clavier est noté dans la note de tâche, et le test vérifie une
  région `aria-live`, un `<button aria-pressed>`, des styles de focus visibles
  et un `<h1>` par page.
- R-OG-4.6 Les pages SHALL être du HTML statique avec un JavaScript minimal de
  même origine, sans URL externe ni CDN. *Check* : aucune occurrence
  `https?://` hors commentaire ; une page avec un `<script src>` externe fait
  échouer le même scan.
- R-OG-4.7 La lecture SHALL passer par un unique ouvreur en lecture seule : URI
  `file:` en `mode=ro`, `PRAGMA query_only=1` sur chaque connexion,
  `busy_timeout` 250 ms, aucune création de fichier manquant, aucun verrou ni
  récupération, `application_id` vérifié avant la première requête. *Check* :
  `CREATE TABLE` lève `OperationalError` ; un dossier sans `state.sqlite3` ou
  avec un autre `application_id` est refusé ; journal chaud, magasin non
  estampillé, écrivain concurrent et fichier absent échouent en mode fermé.
- R-OG-4.8 Chaque page et ressource SHALL venir de la propre origine : aucune
  URL externe, aucun CDN, aucune police distante, aucun `<script src>`,
  `<link href>` ou `@import` hors de l'autorité loopback. Partie conteneur
  reportée. *Check* : un parcours de toutes les pages résout tout sur le
  loopback ; la page témoin avec script externe fait échouer le parcours.
- R-OG-4.9 Le démarrage SHALL appliquer un contrôle du magasin à trois verdicts
  (`ENFORCED`, `DEGRADED`, `UNMEASURED`), la présence étant testée avant le
  verdict, et SHALL échouer en mode fermé.
  `ORCHESTRATOR_GUI_ALLOW_DEGRADED_STORE` SHALL n'admettre que `1` et ne lever
  que `DEGRADED`. Un refus SHALL précéder le bind et écrire exactement une ligne
  `WARNING`. *Check* : `UNMEASURED` avec opt-in sort 1 sans `WARNING` ni
  socket ; `DEGRADED` sans opt-in sort 1 ; `DEGRADED` avec `1` sort 0 avec un
  `WARNING` et sert ; `ENFORCED` sort 0 sans `WARNING`.
- R-OG-4.10 Chaque requête SHALL porter un `Host` égal à l'autorité loopback
  liée ; sinon refus avant routage. `Origin`, s'il est présent, SHALL égaler
  l'origine de la page, et SHALL être exigé hors `GET` et `HEAD`. Une mauvaise
  méthode SHALL répondre `405` avec l'`Allow` du chemin. Chaque connexion SHALL
  avoir un délai de lecture et une limite d'en-têtes. *Check* : `Host` d'un autre
  port → `403` ; `POST` sur un chemin `GET` → `405` (ou `403` sans `Origin`) ;
  `GET /` sans `Origin` → `200` ; en-têtes trop gros → `400` ou `431` sans trace
  d'erreur ; connexion muette fermée au délai.

### 5. Monitoring en HTTP (R-OG-5)

Les routes de lecture sont des GET sans effet de bord (R-OG-5.10), servies par
l'ouvreur de R-OG-14.4.

- R-OG-5.1 `GET /api/runs` SHALL lister chaque run avec id, type, intention,
  phase et date de création. *Check* : les lignes
  correspondent à la commande.
- R-OG-5.2 `GET /api/runs/{id}` SHALL renvoyer le statut du run et de chaque
  étape, rafraîchi chaque seconde côté client. *Check* : les
  champs correspondent.
- R-OG-5.3 `GET /api/runs/{id}/steps/{step}` SHALL renvoyer l'historique des
  tentatives d'une étape. *Check* : les tentatives correspondent.
- R-OG-5.4 `GET /api/runs/{id}/transcript?raw=&last=` SHALL renvoyer le
  transcript redacté avec suivi en direct. *Check* : un
  secret planté s'affiche `***REDACTED***`, même en `raw`, à côté d'un repère
  bénin.
- R-OG-5.7 `POST /api/transcripts/rotate?max_bytes=&dry_run=` SHALL gzipper les
  transcripts trop gros, selon R-OG-14.2. *Check* : un essai à blanc avec
  `max_bytes` 1 ne change aucun octet ; la rotation réelle gzippe le fichier.
- R-OG-5.8 `GET /api/mcp/{runs_list|status|show|transcript}` SHALL refléter les
  outils MCP en lecture seule avec la même redaction (R-OG-14.4). *Check* : les
  quatre répondent `200`, les dix autres noms d'outils répondent `404`.
- R-OG-5.9 Les lectures REST SHALL servir les mêmes lignes que les commandes de
  la console : mêmes ids et mêmes comptes. Chaque appel SHALL écrire une ligne
  masquée sur stderr. Une lecture SHALL NOT écrire de ligne `audit`. *Check* :
  comparaison avec la console sur le même jeu de données ; une ligne stderr par
  appel ; nombre de lignes `audit` inchangé ; aucun corps ne contient
  `[0-9a-f]{64}`.
- R-OG-5.10 Toute route de lecture SHALL être sans effet de bord : un parcours
  complet laisse magasin, transcripts et fichiers `.lock` identiques à l'octet.
  *Check* : empreintes identiques avant et après ; la lecture témoin
  `recover=True` crée un `.lock` sur une copie.

### 6. Flux et questions ouvertes (R-OG-6)

- R-OG-6.1 La page principale SHALL montrer les runs, le statut de chaque étape
  rafraîchi chaque seconde, et chaque OD ou question ouverte avec ses options
  numérotées et l'option `recommended` marquée. *Check* : une OD de test porte la
  marque sur une seule option.
- R-OG-6.2 La page SHALL NOT répondre à une question : les réponses passent par
  l'`operator_delegate` dans le thread primaire. *Check* : aucun contrôle de
  réponse, aucune route n'en accepte.
- R-OG-6.3 `GET /api/od-report` SHALL afficher le rapport de suivi des OD en
  lecture seule. *Check* : une ligne par OD.
- R-OG-6.4 Les questions ouvertes SHALL être lues dans le registre des questions
  de la console, et la phase SHALL être celle enregistrée à la création.
  *Check* : la page et `orchestration questions RUN_ID` listent les mêmes
  questions et la même phase.
- R-OG-6.5 La phase du run SHALL être affichée telle qu'enregistrée et SHALL NOT
  être modifiable. *Check* : identique à la ligne 1 de `status`, aucun contrôle.

### 7. Profils d'agents (R-OG-7)

- R-OG-7.1 `GET /api/profiles` SHALL lister chaque `agents/*.md` avec la
  dimension de qualité qu'il gate. *Check* : les ids égalent les fichiers.
- R-OG-7.2 `GET /api/profiles/{id}` SHALL renvoyer le texte complet. *Check* :
  le corps égale le fichier.
- R-OG-7.4 Si le pin de l'autorité a bougé sur disque, l'interface SHALL afficher
  `pin: moved (re-pin required)` en lecture seule. *Check* : une copie modifiée
  l'affiche, le fichier intact non.
- R-OG-7.5 Les profils SHALL être en lecture seule : aucune route `POST`, `PUT`,
  `PATCH` ou `DELETE` sous `/api/profiles`, aucun contrôle d'édition,
  d'enregistrement, de dépôt ou de brouillon. *Check* : ces méthodes répondent
  `405` ; un parcours laisse `agents/` identique.

### 8. Sécurité et garde-fous (R-OG-8)

- R-OG-8.1 Toute action mutante ou sortante SHALL passer par le service
  d'écriture (§14) après une confirmation explicite : contrôle des runs, rotation,
  lancement de flux, lecture d'utilisation et « Tester » chez un fournisseur
  (R-OG-17), actions sur les modèles (R-OG-13.3, 13.4). *Check* : chacune est
  refusée sans token et si la confirmation est déclinée, et agit une seule fois
  avec les deux.
  Amendé en v2.9.6 : la mise à jour d'un client est une telle action (R-OG-79). L'actualisation
  automatique du catalogue de R-OG-80.6 passe par le service d'écriture et est la seule exception à
  la confirmation.
- R-OG-8.2 L'interface SHALL NOT tuer un processus ni arrêter un run d'elle-même.
  *Check* : aucun `os.kill`, `signal.` ou `control.` dans `orchestration/web/`,
  et le scan trouve un `os.kill(` planté dans une copie.
- R-OG-8.3 Les transcripts SHALL être redactés à l'écriture et à la lecture,
  avec les droits `0600` ; la partie droits est bloquée sur cet hôte et n'est
  jamais déclarée verte. *Check* : aucun secret planté dans les réponses ; un
  `stat` planté avec des droits élargis fait échouer le contrôle.
- R-OG-8.4 Les réponses d'erreur SHALL NOT contenir de chemin local, d'identifiant
  secret ou de valeur d'environnement. *Check* : une erreur forcée donne une
  seule ligne `Error: ` assainie.
- R-OG-8.5 Les routes qui changent l'état SHALL exiger la même origine. *Check* :
  token valide mais `Origin` étranger → `403` ; avec la bonne origine, l'action
  passe.
- R-OG-8.6 Si le service d'écriture est absent, toute route mutante SHALL répondre
  `503`, écrire une ligne `Error: ` et laisser le magasin identique. *Check* :
  vérifié sans puis avec le service.
- R-OG-8.7 Aucun caractère de clé ni suffixe de 4 caractères ou plus SHALL NOT
  apparaître dans une réponse, un journal, une ligne d'audit, le magasin ou un
  fichier suivi, et aucun des neuf noms de fichiers de clé n'est suivi par git.
  *Check* : scan de tous ces supports ; la clé témoin plantée dans une réponse
  est trouvée ; `git check-ignore` confirme que le fichier de clé est ignoré.

### 9. Journaux et codes de sortie (R-OG-9)

- R-OG-9.1 Le serveur SHALL journaliser sur stdout en INFO (DEBUG avec
  `ORCHESTRATOR_GUI_VERBOSE=1`) et sur stderr à partir de WARNING. Exactement
  trois variables SHALL être lues : `ORCHESTRATOR_GUI_BIND`,
  `ORCHESTRATOR_GUI_ALLOW_DEGRADED_STORE`, `ORCHESTRATOR_GUI_VERBOSE`, chacune
  n'admettant que `1`, tout mauvais usage étant une erreur avant le bind.
  *Check* : une mutation refusée écrit un WARNING ; `VERBOSE=2` sort 1 avant le
  bind ; une quatrième variable ne change rien.
- R-OG-9.2 Le code de sortie SHALL être `0` à l'arrêt propre et `1` avec une
  ligne `Error: ` si le bind est refusé ou l'état absent. *Check* : un démarrage
  sans l'état sort 1.

### 10. API REST du hub (R-OG-10)

- R-OG-10.1 `GET /api/hub/status` SHALL renvoyer le statut agrégé du projet.
  *Check* : les comptes égalent la console.
- R-OG-10.2 `GET /api/hub/questions` SHALL renvoyer chaque question en attente
  avec ses options et la `recommended`. *Check* : une OD de test apparaît
  entière.
- R-OG-10.4 `GET /api/hub/jobs` SHALL renvoyer par run les étapes, tentatives,
  retries, temps écoulé et registre des décisions. *Check* : égal à
  `status`/`show`.
- R-OG-10.5 Chaque appel hub SHALL être journalisé avec secrets masqués ; une
  lecture SHALL NOT écrire de ligne `audit`. *Check* : une ligne masquée par
  appel, aucun secret.
- R-OG-10.6 Aucune route hub SHALL NOT muter : les seules routes mutantes sont
  les actions de R-OG-8.1. *Check* : table des routes vérifiée, autres méthodes
  → `405`.
- R-OG-10.7 Toute lecture hub SHALL être un GET et aucune route servie SHALL NOT
  frapper ni consommer de token hub. *Check* : `POST /api/hub/tokens` et
  `POST /api/tokens` → `404`, `GET /api/hub/status` → `200`, aucun mint dans
  `orchestration/web/`.

### 11. Lancement d'un flux (R-OG-11)

- R-OG-11.1 L'interface SHALL permettre de lancer, après confirmation, un flux
  sur un fichier `.spec` ou `.md` de `spec/`, en français ou en anglais.
  *Check* : un run créé depuis le contenu ; confirmation déclinée, aucun run.
- R-OG-11.2 Le run lancé SHALL suivre les règles de la console : aucune lecture
  de stdin, `--max-retries` 50, phase `dev` ou `prod` choisie à la création.
  *Check* : identique à `start <fichier>` en terminal.
- R-OG-11.3 Le lancement SHALL créer le processus `[sys.executable, "-m",
  "orchestration", "start", <chemin absolu>, "--phase", <dev ou prod>,
  "--no-deliver"]` avec `cwd` le workspace, `stdin` `DEVNULL`, un environnement
  minimal et `stdout` vidé jusqu'à EOF ; la requête SHALL NOT attendre le
  processus. *Check* : un interpréteur bouchon enregistre exactement cela, l'id
  est lu sur la première ligne, la requête rend la main avant la fin.
- R-OG-11.4 Un chemin hors de `spec/` SHALL être refusé : une ligne `Error: `,
  aucun run. *Check* : `..`, chemin absolu extérieur et lien symbolique sortant
  sont refusés ; `spec/orchestrator_gui.md` crée un seul run.

### 12. Fournisseurs IA (R-OG-12) et modèle local (R-OG-13)

Tout est local à cette machine : abonnements et clés SHALL NOT être partagés avec
un projet commun.

- R-OG-12.1 La page SHALL montrer une carte par fournisseur : Anthropic (Claude
  Code), Google (Antigravity), OpenAI (Codex CLI), Mistral (Vibe CLI), OpenRouter
  (par OpenCode), Qwen Code (Alibaba), Kimi Code (Moonshot AI), avec le bouton
  « Utiliser ce fournisseur », la version installée et l'état. *Check* : sept
  cartes.
- R-OG-12.2 Une carte SHALL proposer le mode abonnement (sans champ de clé) ou
  clé API. La CLI Codex SHALL être sur abonnement seulement. *Check* : pas de
  champ de clé sur la carte Codex.
- R-OG-12.3 En mode clé API la carte SHALL NOT porter de contrôle de clé : zéro
  caractère de clé, une forme masquée constante `********`, aucun `Replace`,
  `Save` ou `Remove` ; la commande hôte qui pose la clé apparaît en texte inerte.
  *Check* : scan des pages, aucun `type="password"`.
- R-OG-12.4 Chaque carte SHALL montrer une jauge d'utilisation : pourcentage,
  remise à zéro (session, `weekly_all`, 7 jours, mensuel), source et heure du
  relevé ; un quota épuisé montre la date de refus. *Check* : des relevés de test
  affichent jauge, valeur texte, source et heure pour chaque fenêtre.
- R-OG-12.5 Sans pourcentage publié, la carte SHALL montrer la mesure du hub
  (jetons de la fenêtre, estimation, runs), marquée comme estimation. *Check* :
  les trois valeurs et la mention s'affichent.
- R-OG-12.6 Un bouton « Tester » SHALL indiquer le nombre de modèles détectés,
  via le service d'écriture. *Check* : un bouchon à trois modèles affiche `3` ;
  un fournisseur injoignable affiche son état et une ligne `Error: `.
  Amendé en v2.9.6 par R-OG-78 : « Tester » lit aussi les modèles et les enregistre.
- R-OG-12.7 Pour un agent non connecté (Qwen Code, Kimi Code), la page SHALL
  montrer comment se connecter depuis un terminal WSL : `qwen`, puis `kimi login
  --region global`, ou le script hôte `./host_bridge/agent_clis_setup.sh`
  (absent de ce dépôt, prérequis hôte). L'abonnement Kimi for Coding n'est pas
  lu ; le mode clé API montre le solde Moonshot. *Check* : les instructions
  s'affichent sur une carte déconnectée.
- R-OG-13.1 La carte Ollama SHALL montrer si elle est activée, l'image
  `ollama/ollama:0.40.21`, la version démarrée, le GPU NVIDIA et un bouton
  « Arrêter ». Arrêter SHALL garder les modèles ; cette partie est reportée avec
  R-OG-14.5. *Check* : état affiché depuis des données de test, même liste de
  modèles avant et après.
- R-OG-13.2 L'API compatible OpenAI SHALL écouter sur
  `http://127.0.0.1:11434/v1` seulement. *Check* : port injoignable ailleurs.
- R-OG-13.3 La carte SHALL lister les modèles avec taille et quantification, avec
  « Mesurer », « Télécharger » et « Désinstaller » qui agissent après une
  confirmation nommant le modèle et, pour « Télécharger », la taille en Go ; un
  téléchargement SHALL montrer sa progression. *Check* : avec un Ollama bouchon,
  chaque action a lieu une fois après confirmation, aucune après un refus.
- R-OG-13.4 « Mesurer » SHALL sonder les appels d'outils natifs : un appel natif
  MAY servir les runs d'agent via OpenCode ; une réponse texte SHALL limiter aux
  Discussions. *Check* : deux bouchons donnent les deux verdicts, et le modèle
  texte ne peut pas être choisi pour un run.
  Amendé en v2.9.6 par R-OG-75 : la voie OpenCode et la règle à deux verdicts sont remplacées.
  Seul « Discussions only » interdit un modèle dans un run.
- R-OG-13.5 Un contrôle qui ne peut pas agir sur cet hôte SHALL être désactivé,
  avec la raison en texte, et SHALL NOT paraître utilisable. *Check* : service
  injoignable, chaque contrôle est désactivé et dit pourquoi ; plus aucune ligne
  `not in this build` pour 12.4, 12.5, 12.6, 13.3, 13.4.


### 13. Points ouverts (décidés)

1. **Chemin d'écriture** : le service d'écriture côté hôte du §14 ; aucune page
   ni route n'ouvre le magasin en écriture.
2. **Autorité** : la surface web est admise par la partie A §22 de l'autorité.
3. **Indice de clé** : refusé ; aucun caractère de clé, aucun contrôle.

### 14. Accès au magasin et service d'écriture côté hôte

- R-OG-14.1 Un unique service d'écriture côté hôte SHALL être le seul ouvreur en
  écriture : un `Store` par mutation dans un `try`/`finally`, sous
  `worker_lock(run_id)`, sans signal ni `os.kill`. La table `audit` SHALL être
  écrite seulement dans la transaction de mutation de ce service, avec la
  mutation et la dépense du token ; une lecture hub journalise seulement.
  *Check* : scan de `orchestration/web/` sans `Store(`, `worker_lock`, `os.kill`,
  `signal.` ; un échec injecté ne laisse ni audit, ni mutation, ni token
  dépensé ; un succès laisse les trois.
- R-OG-14.2 La rotation SHALL être une mutation de ce service : l'essai à blanc
  SHALL être le défaut et ne déplacer aucun octet, répondre `409` tant que
  `Store.running_attempt_ids()` n'est pas vide (et non selon `runs.paused`), un
  transcript archivé reste lisible, une seconde rotation SHALL NOT écraser une
  archive, aucune route ne supprime ni ne purge. *Check* : chacun de ces points,
  plus un lien symbolique planté → `404`.
- R-OG-14.3 Le contrôle des runs SHALL suivre la discipline de token de la
  console : le service frappe, garde et dépense le token, qui SHALL NOT être
  affiché, journalisé ou renvoyé. *Check* : stop, resume et retry agissent une
  fois avec un token neuf, sont refusés sans token, expiré ou réutilisé ; aucune
  valeur de token nulle part.
- R-OG-14.4 Toute lecture SHALL passer par un ouvreur exposant exactement
  `directory`, `run`, `list_runs`, `steps`, `current`, `history`, `attempt`,
  `questions`, `list_agents` et `transcript_path` ; `lock`, `recover` et `write`
  SHALL lever `WorkflowError` ; chaque appel passe `recover=False` ; aucun module
  de `orchestration/web/` SHALL NOT importer `state.Store`. *Check* : ensemble
  d'attributs exact, levées d'erreur, scan sans import ni `recover=True`.
- R-OG-14.5 La partie conteneur SHALL être reportée au cycle suivant : R-OG-4.1,
  la moitié conteneur de R-OG-4.3, R-OG-4.4, la publication de R-OG-4.2, les
  parties conteneur de R-OG-4.8 et R-OG-4.10 et de cette section. L'interface et
  le service tournent sur l'hôte en loopback. Elle rouvre avec une image figée
  par condensat et son relevé de vulnérabilités. *Check* : aucun test ne lance
  `docker build`, `stop`, `inspect` ou un pull d'image.

### 15. Tests (sans authentification, sans réseau externe)

- Chaque *Check* tourne hors ligne sur un magasin de test et des données
  fournisseurs synthétiques (`tests/support/seed_orchestration.py`) : ni
  navigateur, ni image, ni réseau.
- Tout test qui pourrait passer à vide porte un témoin qui le fait échouer.
- Refus à couvrir : token absent, expiré, réutilisé ; POST d'une autre origine ;
  bind non-loopback ; chemin hors `spec/` ; `Host` étranger ; mauvaise méthode ;
  magasin refusé au contrôle.
- Redaction à l'écriture et à la lecture, droits `0600`, essai à blanc de la
  rotation, absence de clé dans tous les supports.
- Aucune authentification : un seul opérateur, loopback seulement. Aucune requête
  ne quitte la machine et aucun test n'ouvre `.acp-orchestrator/` réel en
  écriture.

### 16. Des actions qui marchent sur cet hôte (R-OG-16)

- R-OG-16.1 `python -m orchestration web` SHALL démarrer lui-même le service
  d'écriture : une seule commande. *Check* : après elle, une action confirmée
  réussit sans second processus lancé par l'opérateur.
- R-OG-16.2 Le socket du service SHALL être sur un système de fichiers qui le
  permet, dans un dossier réservé à l'opérateur, jamais sous un montage Windows
  comme `/mnt/c`. *Check* : workspace sous `/mnt/c`, « Stop » réussit.
- R-OG-16.3 « Stop », « Resume », « Retry », rotation et lancement SHALL agir sur
  l'état réel depuis la page, qui montre le résultat et le nouvel état ; « Stop »
  SHALL aussi clore un run resté `running` sans processus. *Check* : test de bout
  en bout sur un vrai socket, état relu.
- R-OG-16.4 Une commande lancée depuis l'autre système sur le même dossier
  (Windows à côté de WSL) SHALL NOT déclarer mort un processus vivant ni mettre
  son run en pause. *Check* : la tentative reste `running`.

### 17. Lecture de l'utilisation (R-OG-17)

- R-OG-17.1 La première source d'une jauge SHALL être ce que la CLI du
  fournisseur indique dans sa commande d'état (`/status`, ou `/usage` quand c'est
  elle qui donne les limites), obtenu sans terminal interactif ; ensuite les
  données locales de la CLI ; enfin l'interface documentée du fournisseur. Le
  développeur SHALL vérifier chaque forme avec la version installée et noter, par
  fournisseur, laquelle fonctionne. Les deux premières sources SHALL s'exécuter
  automatiquement à chaque chargement ou actualisation de la page Fournisseurs,
  une fois par fournisseur, en parallèle, avec une durée limite, en montrant le
  dernier relevé et son heure pendant ce temps ; aucune minuterie. La troisième
  source, qui appelle directement le fournisseur avec un identifiant, SHALL
  attendre un clic confirmé. *Check* : un rapport d'état bouchon affiche ses
  pourcentages et dates après un chargement sans clic ; deux chargements dans
  l'intervalle déclaré lancent une lecture par fournisseur et affichent la valeur
  mémorisée avec son heure, tandis que deux chargements espacés en lancent deux ;
  aucune minuterie ; la troisième source n'appelle rien sans clic.
- R-OG-17.2 L'identifiant utilisé SHALL être celui déjà configuré sur la machine,
  employé par le seul service d'écriture, et SHALL NOT apparaître dans une page,
  réponse, journal, ligne d'audit ou fichier suivi ; les tests en utilisent de
  synthétiques. *Check* : le scan de R-OG-8.7 ne trouve rien.
- R-OG-17.3 Si aucune source ne donne de valeur, la carte SHALL le dire avec la
  raison et SHALL NOT dessiner de jauge ni inventer un chiffre. *Check* : raison
  affichée, aucune jauge.

### 18. Thèmes (R-OG-18)

- R-OG-18.1 La page SHALL offrir dix thèmes, choisis depuis toute page : Clair,
  Sombre, Clair à fort contraste, Sombre à fort contraste, Sable, Ardoise, Forêt,
  Océan, Prune et Braise. *Check* : dix options, chacune change les couleurs.
- R-OG-18.2 Le choix SHALL persister dans le navigateur ; sans choix, la page suit
  le réglage clair ou sombre du système. *Check* : rechargement et stockage vidé.
- R-OG-18.3 Chaque thème SHALL respecter le contraste WCAG 2.2 AA (texte,
  contrôles, focus, jauges), sans ressource externe ni style ou script en ligne.
  *Check* : les paires calculées passent pour les dix ; une paire plantée échoue.

### 19. Étapes d'un run et transcript lisible (R-OG-19)

Une **étape** est ici une ligne de la table `steps` du run - plan, plan-review,
approval, implement, review, validate, dans l'ordre où la console les consigne -
et une **phase** est la colonne `phase` du run, `dev` ou `prod`.

- R-OG-19.1 La page d'un run SHALL montrer ses étapes dans l'ordre (plan,
  plan-review, approval, implement, review, validate), chacune avec son état,
  son nombre de tentatives et sa durée, l'étape en cours étant marquée, en texte
  et pas seulement en couleur. *Check* : un run de test à états variés affiche les
  six étapes avec les valeurs du magasin.
- R-OG-19.2 Choisir une étape, ou une de ses tentatives, SHALL ouvrir le
  transcript de cette seule action, lisible par un humain : dans l'ordre, avec qui
  parle (agent, outil, console), les messages de l'agent en texte continu (les
  fragments recollés), chaque appel d'outil sur une ligne avec son résultat et un
  détail dépliable, les réflexions repliées, les erreurs mises en évidence, aucun
  JSON brut ; la vue brute reste à un clic. *Check* : un message en trois
  fragments s'affiche comme un paragraphe, aucune accolade JSON n'apparaît, et
  aucune ligne d'une autre étape n'est présente.
- R-OG-19.3 La vue d'une étape en cours SHALL suivre en direct, et le masquage des
  secrets s'applique comme à R-OG-5.4. *Check* : un enregistrement ajouté apparaît
  sans rechargement, et un secret planté est masqué dans les deux vues.
- R-OG-19.4 La page d'un run SHALL permettre de lire son plan, le fichier que la
  console écrit dans `docs/plans/run-<RUN_ID>-plan.md` (R-A-54), mis en forme
  (titres, listes, tableaux) dès l'étape plan ; tant qu'il n'existe pas, la page
  SHALL le dire. Les secrets sont masqués et aucun HTML du fichier n'est exécuté.
  *Check* : un plan de test affiche titres et tableau ; un run sans plan le dit ;
  une balise plantée s'affiche en texte.

### 20. Fenêtre de lancement et un agent et un modèle par étape (R-OG-20)

- R-OG-20.1 Un bouton « Nouveau run » SHALL ouvrir une fenêtre de navigateur à part
  avec le formulaire (un fichier spec de R-OG-11 ou une demande saisie, la phase
  `dev` ou `prod`, un agent et un modèle pour chaque étape). Après le lancement
  confirmé, la même fenêtre SHALL suivre le run : étapes, transcripts et plan
  (R-OG-19). *Check* : une fenêtre s'ouvre, un lancement confirmé crée un run, la
  fenêtre l'affiche.
- R-OG-20.2 Le formulaire SHALL permettre de choisir, pour plan, plan-review,
  implement, review et validate, un agent et un modèle, par exemple un grand
  modèle pour planifier et un modèle rapide (comme un GLM « flash ») pour
  construire, avec un « appliquer à toutes ». Les contrôles d'agent et de modèle
  sont ceux de R-OG-20.5. *Check* : deux choix différents sont tous deux
  enregistrés.
- R-OG-20.3 La console SHALL accepter le même choix en ligne de commande, le garder
  avec le run, l'utiliser à chaque tentative de l'étape, y compris après resume
  ou retry, et montrer sur la page quel agent et quel modèle ont produit chaque
  tentative. *Check* : avec des agents bouchons, chaque étape reçoit son modèle et
  le garde après retry.
- R-OG-20.4 Seuls les agents et modèles utilisables sur la machine SHALL être
  sélectionnables ; les autres sont désactivés avec la raison (R-OG-13.5). Un
  modèle accessible seulement via un autre client (modèles OpenRouter via OpenCode
  en ACP, modèles locaux avec outils natifs, R-OG-13.4) SHALL être pris en charge
  par la console quand ce client est installé. Le développeur SHALL vérifier avec
  les versions installées comment chaque agent liste et choisit un modèle. Un
  choix devenu indisponible SHALL faire échouer l'étape en le nommant, sans
  bascule silencieuse. *Check* : un modèle indisponible n'est pas sélectionnable,
  un modèle disparu échoue avec son nom.
- R-OG-20.5 Chaque champ de modèle SHALL être une liste déroulante avec filtre à
  la frappe, dont les entrées sont les modèles que l'agent choisi offre sur cette
  machine, lus par le service côté hôte dans le catalogue de cet agent (sa
  configuration ou sa commande de liste), avec l'heure du relevé et un contrôle
  « Actualiser ». Changer d'agent SHALL recharger la liste. Le champ SHALL refuser
  toute valeur hors liste. Quand le catalogue d'un agent est illisible, le champ
  SHALL en dire la raison et ne proposer que le modèle par défaut de l'agent. Le
  catalogue mesuré remplace la raison « catalogue non mesuré » de la version
  précédente. *Check* : un agent bouchon à trois modèles remplit la liste de
  trois entrées, la frappe les filtre, une valeur hors liste est refusée, et un
  agent au catalogue illisible montre sa raison et son modèle par défaut seul.
  Amendé en v2.9.6 par R-OG-80 : un modèle absent du catalogue enregistré est jugé à nouveau
  après une actualisation avant d'être refusé.
- R-OG-20.6 Sous les cinq étapes, une section « Modèles par rôle », **fermée par
  défaut** et accessible au clavier, SHALL permettre de donner à chaque rôle de
  `agents/` son agent et son modèle, par exemple un GLM pour le product designer
  et un grand modèle pour l'architecte. Un rôle laissé vide prend le choix de
  l'étape, qui retombe sur « appliquer à toutes ». Le choix d'un rôle vaut partout
  où ce rôle est consulté dans le run, à chaque étape. Aucun choix n'est
  obligatoire : lancer sans ouvrir la section est un lancement complet. *Check* :
  section fermée au chargement, un lancement sans l'ouvrir n'enregistre aucun
  choix de rôle, deux rôles de paires différentes sont enregistrés, un rôle vide
  prend la paire de l'étape.
- R-OG-20.7 La console SHALL accepter le choix par rôle en ligne de commande, le
  garder avec le run, exécuter chaque rôle délégué avec sa paire, et montrer sur
  la page la paire utilisée par chaque rôle. Quand un client d'agent ne sait pas
  exécuter un rôle sur un autre modèle que celui de sa session (le développeur le
  vérifie pour chaque client installé), les contrôles de ce rôle SHALL être
  désactivés avec la raison, et la console SHALL refuser un choix en ligne de
  commande pour lui par une ligne `Error: `, sans jamais l'ignorer. *Check* : avec
  des clients bouchons, le choix atteint le rôle délégué ; pour un client qui ne
  sait pas, le formulaire est désactivé et la ligne de commande refuse.

### 21. Une branche de tâche pour chaque nouvelle demande (R-OG-21)

- R-OG-21.1 Toute nouvelle demande, lancée depuis la fenêtre ou en ligne de
  commande, SHALL commencer par créer sa branche de tâche, avant la première
  étape : la console fait un fetch d'`origin`, crée `task/<id>` depuis le dernier
  `origin/<défaut>` (branche par défaut résolue comme dans `AGENTS.md`,
  « Integration branch »), l'extrait dans son dossier et l'enregistre avec le run.
  `<id>` vient de la demande (son jeton de release, sinon un court identifiant) ;
  un nom déjà pris, en local ou sur `origin`, reçoit l'id du run en suffixe, et
  aucune branche existante n'est réutilisée ni déplacée. Un nom explicite
  (`--branch` ou un champ « Branche ») remplace le nom dérivé. *Check* : un
  lancement sur un dépôt bouchon crée la branche depuis la pointe de la branche
  par défaut avant `plan`, l'enregistre, suffixe un nom pris et laisse toutes les
  branches existantes en place.
- R-OG-21.2 La création SHALL refuser, par une ligne `Error: `, sans run ni
  branche créés, quand l'arbre de travail a des modifications non validées, quand
  un autre run est `running` sur le même dossier, ou quand `origin` est
  injoignable ; la fenêtre SHALL montrer le refus. *Check* : chacune des trois
  conditions ne laisse ni run ni branche et imprime une ligne.
- R-OG-21.3 Un resume ou un retry reste sur la branche du run ; si le dossier est
  sur une autre branche, la console SHALL refuser en nommant les deux. La page
  montre la branche. *Check* : un resume depuis une autre branche est refusé avec
  les deux noms, et la page montre la branche enregistrée.

### 22. Des contrôles qui marchent, et des pages qui tiennent (R-OG-22)

- R-OG-22.1 Tout contrôle de toute page (bouton, lien qui agit, sélecteur, champ
  qui envoie) SHALL avoir un effet : il agit avec un résultat visible (changement
  d'état, message, navigation) ou il est désactivé avec sa raison en texte
  (R-OG-13.5). Les boutons de la page Fournisseurs (« Utiliser ce fournisseur », le
  choix du mode, « Tester », « Actualiser », les actions de modèle) ne font rien
  aujourd'hui et sont corrigés en premier. *Check* : les contrôles sont listés
  depuis le HTML servi de chaque page, et chacun est relié à un gestionnaire et une
  route déclarés ou désactivé avec une raison ; un contrôle inerte planté fait
  échouer la liste ; chaque bouton de carte, cliqué contre un service bouchon,
  envoie la requête attendue et change la page comme prévu.
- R-OG-22.2 Une action qui échoue SHALL montrer son résultat sur la page (la ligne
  `Error: ` nettoyée, ou la raison de l'indisponibilité du service d'écriture) et
  ne jamais échouer en silence. *Check* : service injoignable, chaque clic montre
  un message visible, aucun n'est silencieux.
- R-OG-22.3 Toute page SHALL être sans ascenseur horizontal dès 320 px CSS, profils
  d'agents affichés compris : lignes longues, blocs de code et tableaux d'un
  profil passent à la ligne ou se réorganisent dans la fenêtre sans être coupés.
  *Check* : les styles portent les règles de retour à la ligne pour le texte, les
  blocs préformatés et les tableaux, aucune règle ne fixe une largeur supérieure à
  la fenêtre ni n'interdit le retour à la ligne, et un `white-space: nowrap` planté
  sur le texte d'un profil fait échouer la vérification. Le rendu est vérifié par
  l'aperçu manuel de l'opérateur aux cinq tailles 320, 768, 1024, 1440 et 2560 px.
- R-OG-22.4 Le recensement du testeur de R-OG-22.1 SHALL faire partie de la suite :
  il tourne avec le reste et échoue quand un contrôle est ajouté sans gestionnaire,
  sans route ni raison. *Check* : ajouter un bouton sans les trois fait échouer la
  suite.
- R-OG-16.5 Une demande d'arrêt SHALL ne jamais rester en attente. Arrêter un run
  qu'aucun processus ne porte SHALL le clore en `stopped` dans la même requête, et
  un run trouvé en « stop requested » dont le processus a disparu SHALL être clos
  en `stopped` à la lecture suivante : la page ne montre jamais « stop requested »
  pour un run que rien n'arrêtera. *Check* : un run `running` sans processus est
  `stopped` après un Stop ; un run « stop requested » au processus mort se lit
  `stopped` ; un run au processus vivant reste « stop requested » jusqu'à son arrêt.
- R-OG-12.8 Les sept cartes de R-OG-12.1 SHALL toujours être listées, Claude Code
  compris, que la CLI du fournisseur soit trouvée ou non ; une carte non trouvée
  indique « Non installé », où la CLI a été cherchée et comment l'installer, et
  garde sa zone d'utilisation honnête (R-OG-17.3). La détection SHALL chercher dans
  le PATH de l'environnement du service et dans les dossiers d'installation
  habituels de l'utilisateur (comme `~/.local/bin`), car le service ne tourne pas
  dans un shell interactif. *Check* : sans aucune CLI, sept cartes s'affichent ; une
  CLI bouchon placée seulement sous `~/.local/bin` est détectée ; une carte ne
  disparaît jamais faute de CLI.

### 23. Implémentation en parallèle (R-OG-23)

- R-OG-23.1 Le plan SHALL déclarer, pour chaque tâche d'implémentation, son
  identifiant, les tâches dont elle dépend et les fichiers dont elle est
  propriétaire. La console SHALL en déduire les vagues de tâches sans dépendance
  non satisfaite et SHALL exécuter les tâches d'une vague en même temps, un agent
  développeur par tâche, dans la limite de R-OG-23.2. Deux tâches dont les fichiers
  possédés se recouvrent ne SHALL jamais tourner ensemble (elles sont sérialisées
  dans l'ordre du plan) ; un plan à cycle de dépendances ou une tâche sans fichier
  possédé SHALL être refusé par une ligne `Error: ` qui nomme la tâche. *Check* :
  sur un backend bouchon, un plan de trois tâches indépendantes les démarre toutes
  ensemble, une tâche chaînée ne démarre qu'après la fusion de sa dépendance, deux
  tâches possédant le même fichier tournent l'une après l'autre, et un cycle est
  refusé.
- R-OG-23.2 Le nombre de développeurs au travail en même temps SHALL être un
  paramètre par run, `--max-parallel N` en ligne de commande et un champ
  « Développeurs en parallèle » dans la fenêtre de lancement (dans la section
  repliée de R-OG-20.6), **20** par défaut. `N` est un entier d'au moins 1 ; `1`
  donne le comportement séquentiel de la v2.6.0. Une valeur qui n'est pas un tel
  entier SHALL être refusée par une ligne `Error: `, sans run créé. La valeur est
  enregistrée avec le run et affichée sur sa page. *Check* : le défaut est 20 ; le
  nombre de tâches simultanées ne dépasse jamais `N` sur un plan de 30 tâches
  indépendantes ; `0`, `-3` et `abc` sont refusés ; `1` exécute les tâches une à
  une.
- R-OG-23.3 Chaque tâche SHALL tourner dans son propre worktree git, sous
  `.acp-orchestrator/worktrees/<run>/<task>`, sur sa propre sous-branche
  `task/<id>/<task>` créée depuis la pointe de la branche de tâche du run
  (R-OG-21). Aucun agent n'écrit dans le checkout principal, la délégation ne
  descend que d'un niveau (un agent de tâche ne délègue pas) et chaque agent lit
  `AGENTS.md` et son profil de rôle depuis son worktree. *Check* : le worktree et
  la sous-branche d'une tâche existent pendant son exécution, l'arbre de travail du
  checkout principal n'est pas modifié par une tâche, et un agent bouchon qui
  demande à déléguer est refusé.
- R-OG-23.4 Quand une tâche se termine avec succès, la console SHALL fusionner sa
  sous-branche dans la branche de tâche, une fusion à la fois, avec `--no-ff`.
  Quand une fusion est en conflit, la console SHALL confier le conflit à l'agent
  Project Lead, qui le résout dans la branche de tâche ; la résolution et les
  fichiers concernés sont consignés dans le fichier de décisions du run. Quand le
  Project Lead ne peut pas le résoudre, la tâche est marquée `failed` et la fusion
  est abandonnée, laissant la branche de tâche propre. *Check* : deux tâches
  bouchons qui modifient la même ligne produisent un conflit qui atteint le Project
  Lead bouchon ; une résolution est commitée et consignée ; un refus marque la
  tâche `failed` et ne laisse aucun marqueur de conflit dans la branche de tâche.
- R-OG-23.5 Une tâche en échec SHALL n'arrêter que les tâches qui en dépendent
  (marquées `blocked`) ; les tâches indépendantes continuent et se terminent.
  L'étape se termine en échec et son message liste chaque tâche `failed` et
  `blocked`. *Check* : dans un plan où une des trois tâches indépendantes échoue,
  les deux autres sont fusionnées, un dépendant de la tâche en échec est `blocked`,
  et l'étape se lit en échec avec les trois nommées.
- R-OG-23.6 L'état du run SHALL enregistrer, par tâche, son statut (`queued`,
  `running`, `done`, `merged`, `failed`, `blocked`), son worktree, sa sous-branche
  et son agent. Une reprise, ou `start` avec `--acknowledge-uncertain`, SHALL
  n'exécuter que les tâches non `merged` ; une tâche fusionnée n'est jamais
  rejouée. Le worktree d'une tâche fusionnée est supprimé, celui d'une tâche en
  échec est conservé pour inspection. *Check* : un run interrompu avec deux tâches
  fusionnées et deux en cours reprend en n'exécutant que les deux inachevées ; les
  worktrees fusionnés ont disparu, ceux en échec restent.
- R-OG-23.7 La page du run SHALL lister les tâches avec leur statut, leur agent et
  leur worktree et afficher la limite de R-OG-23.2 ; la liste est en lecture seule
  et obéit à R-OG-22.1 et R-OG-22.3 (aucun contrôle inerte, aucune barre de
  défilement horizontale dès 320 px CSS). Un tour de n'importe quelle tâche
  imprime la ligne de battement de `AGENTS.md`, préfixée de l'identifiant de la
  tâche. *Check* : la page servie liste les tâches du plan bouchon avec leurs
  états et la limite, et le recensement de R-OG-22.4 reste vert.
- R-OG-23.8 Le comportement SHALL être couvert hors ligne, avec des backends
  bouchons et un dépôt jetable, sans aucun fournisseur. La suite SHALL contenir une
  plante qui fait dépasser `N` à la concurrence et une qui fusionne deux tâches
  ensemble, chacune faisant rougir un contrôle. *Check* : les deux plantes
  échouent la suite.

### 24. Un autre projet comme cible (R-OG-24)

- R-OG-24.1 Un run SHALL pouvoir travailler sur un autre dépôt git, le **projet
  cible** : `--project CHEMIN` à la création en ligne de commande et un champ
  « Projet » dans la fenêtre de lancement (dans la section repliée de R-OG-20.6) ;
  sans lui la cible est le checkout propre de la console, comme avant. Le chemin
  SHALL être un dépôt git existant, à arbre de travail propre et dont l'`origin`
  est joignable ; sinon la création est refusée par une ligne `Error: `, sans run
  ni branche créés. *Check* : un dépôt jetable est accepté ; un dossier simple, un
  dépôt sale et un dépôt sans `origin` sont refusés chacun par une ligne et ne
  laissent rien.
- R-OG-24.2 L'espace de travail du run SHALL être le projet cible, et la console
  SHALL en garder ses propres fichiers à l'écart : l'état du run, ses journaux et
  ses worktrees (R-OG-23) vivent dans le stockage propre de la console
  (`.acp-orchestrator/projects/<id>/`), jamais dans la cible. Ce que le run écrit
  dans la cible est uniquement le travail du projet : la branche de tâche
  (R-OG-21), les commits des changements des développeurs et les fichiers `docs/`
  de R-OG-24.6. Le chemin du projet est enregistré avec le run ; une reprise ou un
  retry lancé depuis n'importe quel dossier utilise le chemin enregistré et est
  refusé, en le nommant, quand ce chemin n'est plus un dépôt git. *Check* : un run
  sur un projet bouchon laisse le checkout de la console identique à l'octet et
  l'arbre de travail de la cible sans aucun contenu `.acp-orchestrator/` ; une
  reprise depuis un autre dossier agit sur le projet ; un projet supprimé est
  refusé en nommant le chemin.
- R-OG-24.3 Seuls les projets enregistrés SHALL être acceptés. La console tient une
  liste de projets autorisés : `projects add CHEMIN`, `projects list` et `projects
  remove CHEMIN` en ligne de commande, et la fenêtre propose cette liste dans un
  sélecteur, jamais un chemin libre. Un chemin non listé, qui est un lien
  symbolique sortant de son emplacement, ou qui contient `..` SHALL être refusé par
  une ligne `Error: `. *Check* : un chemin non listé, un lien symbolique sortant
  d'un chemin listé et un chemin avec `..` sont refusés chacun ; un chemin listé
  est accepté.
- R-OG-24.4 Les profils de rôle SHALL venir de `agents/` et `AGENTS.md` de la
  console, et le projet cible PEUT les surcharger : un fichier `agents/<id>.md` ou
  un `AGENTS.md` à la racine du projet l'emporte sur la copie de la console pour ce
  rôle ou ce fichier. Le run enregistre, par rôle, la source utilisée et la page du
  run l'affiche. *Check* : sans surcharge chaque rôle lit le profil de la console ;
  un `agents/tester.md` du projet ne remplace que celui du tester ; la page nomme
  la source de chaque rôle.
- R-OG-24.4 (complément) Une étape qui n'écrit pas SHALL tout de même autoriser, une fois par
  demande, la lecture des fichiers `AGENTS.md` et `agents/*.md` de la console, et rien d'autre hors
  de son worktree. *Check* : cette lecture est autorisée ; une commande shell, un autre fichier et
  un chemin qui sort de `agents/` sont refusés.
- R-OG-24.5 Pour un projet cible autre que celui de la console, la version de
  livraison SHALL être lue dans un fichier `VERSION` à la racine du projet
  (`vX.Y.Z` ou `X.Y.Z`), et un fichier mal formé SHALL arrêter la livraison avant
  toute fusion par une erreur codée qui nomme le fichier. Un fichier absent SHALL
  être créé et commité seul sur la branche de tâche avant la fusion, sa version
  prise du `release vX.Y.Z` de la demande, sinon du nom de la branche, sinon du
  correctif suivant le plus haut tag `vX.Y.Z`, sinon `v0.1.0`. L'autorité
  de R-OG-25, son blob pin et la barrière de spécification ne s'appliquent qu'au
  dépôt de la console et ne sont jamais exigés d'un projet cible. *Check* : un
  projet avec `VERSION` livre cette version ; un projet sans elle reçoit le fichier,
  dans chacun des quatre cas ; un projet avec `latest` s'arrête avant la fusion ; le test du pin est inchangé pour le dépôt de
  la console.
- R-OG-24.6 La note de tâche, le plan et la note de version d'un run sur un projet
  cible SHALL être écrits dans ce projet, sous `docs/tasks/`, `docs/plans/` et
  `docs/releases/`, créés s'ils manquent, et jamais dans le dépôt de la console ;
  la livraison résout la branche par défaut depuis l'`origin` de la cible comme
  dans `AGENTS.md`, « Integration branch », et ne touche jamais un autre dépôt.
  *Check* : un run sur un projet bouchon y écrit les trois fichiers, fusionne dans
  la branche par défaut de ce projet et laisse le dépôt de la console intact.
- R-OG-24.7 Le comportement SHALL être couvert hors ligne avec des dépôts jetables
  et des backends bouchons. La suite SHALL contenir une plante qui écrit dans le
  checkout propre de la console pendant un run sur un projet cible, et une qui
  accepte un chemin hors de la liste, et une qui laisse un développeur bouchon écrire un fichier de la
  console dans la cible (R-OG-24.8), chacune faisant rougir un contrôle. *Check* :
  les trois plantes échouent la suite.
- R-OG-24.8 La console SHALL ne jamais fournir le moyen de déployer un ACP dans un
  projet cible. Rien de la console, installé ou généré, n'est jamais écrit dans le
  dépôt du projet : ni `agents/` (les profils de rôle sont lus depuis la console,
  ou depuis les surcharges du projet, que la console ne fait que lire et n'écrit
  jamais), ni `AGENTS.md`, `CLAUDE.md`, `.claude/`, `.acp-orchestrator/`,
  `orchestration/`, hooks, fichiers de workflow CI, scripts de lancement ou
  configuration de la console. Il n'existe aucun verbe, option, bouton ou invite
  qui les installe, les copie ou les commite, et les profils parviennent aux agents
  par le prompt et un chemin en lecture seule. Avant chaque fusion et chaque commit
  de livraison, la console SHALL contrôler le diff contre cette liste de chemins
  et, en cas de correspondance, refuser la fusion, marquer la tâche `failed` et
  nommer le chemin. *Check* : après un run sur un projet bouchon, l'historique et
  l'arbre de travail de la cible ne contiennent aucun chemin de la liste ni aucun
  fichier de la console ; un développeur bouchon qui écrit `AGENTS.md`,
  `agents/x.md` ou `.github/workflows/acp.yml` voit sa tâche échouer en nommant le
  chemin ; aucun verbe de la console ni contrôle servi ne porte une action
  d'installation, de copie ou de déploiement (le recensement de R-OG-22.4 n'en
  liste aucun).

### 25. L'autorité de version (R-OG-25)

- R-OG-25.1 La version de livraison du dépôt propre de la console SHALL être lue
  dans la première ligne du tableau de versions de `spec/orchestrator_gui.md`
  (`vX.Y.Z`), et `AUTHORITY_SPEC_PATH` (`orchestration/pins.py`,
  `orchestration/delivery.py`) SHALL nommer ce fichier. La livraison ne lit aucun
  autre fichier pour la version. Le miroir `spec/orchestrator_gui.fr.md` SHALL
  porter la même version dans sa première ligne ; une différence arrête la
  livraison avant toute fusion par une erreur codée qui nomme les deux fichiers.
  *Check* : la version lue est la première ligne de `spec/orchestrator_gui.md` ; un
  miroir d'une autre version, ou un tableau sans première ligne `vX.Y.Z`, arrête la
  livraison en nommant les fichiers.
- R-OG-25.2 Le blob pin d'`AGENTS.md` (« Specification custodianship and the blob
  pin ») SHALL se lier aux blobs de `spec/orchestrator_gui.md` et
  `spec/orchestrator_gui.fr.md` : `orchestration/pins.py` épingle les deux, et une
  écriture dans l'un ou l'autre suit la procédure de re-pin et annule le verdict
  ITSO jusqu'à ce que la paire soit réexaminée aux nouveaux blobs. *Check* : le
  test du pin lit les deux fichiers et rougit quand l'un change sans re-pin.
- R-OG-25.3 `old_spec/acpgen_and_monitor.spec` SHALL ne plus porter de ligne
  `Version` : il déclare une ligne `Component version` comme toute autre spec
  formelle, de sorte qu'un seul fichier sous `spec/` (R-OG-25.1) répond à la
  question de la version, et la livraison ne le lit jamais pour la version.
  `AGENTS.md` et `README.md` SHALL nommer la nouvelle autorité. *Check* : une
  recherche de la constante d'autorité, d'`AGENTS.md` et de `README.md` trouve
  `spec/orchestrator_gui.md` et aucune ligne `Version` dans `old_spec/`.

### 26. Une vérification plus rapide (R-OG-26)

- R-OG-26.1 Un agent développeur SHALL exécuter les contrôles d'acceptation de sa
  propre tâche dans son propre worktree (R-OG-23.3) avant que la tâche se déclare
  terminée, en même temps que les autres tâches et dans la limite de R-OG-23.2 ;
  une tâche dont les contrôles échouent n'est pas `done` et n'est pas fusionnée.
  *Check* : sur un backend bouchon, deux tâches exécutent leurs contrôles en même
  temps, et une tâche dont le contrôle bouchon échoue est marquée `failed` et n'est
  pas fusionnée.
- R-OG-26.2 La commande de test de la console SHALL accepter `--jobs N` et répartir
  les modules de test sur `N` processus, par défaut le nombre de CPU plafonné à 8 ;
  `1` donne l'exécution sérielle actuelle. Chaque processus SHALL utiliser son
  propre dossier temporaire, son propre stockage et son propre port (port 0), de
  sorte que deux processus ne partagent aucun état. Les résultats des tranches sont
  fusionnés en un seul rapport ; une tranche en échec, plantée ou manquante fait
  échouer le run. *Check* : l'union des tests des tranches égale l'ensemble sériel,
  aucun test ne tourne deux fois, `--jobs 1` imprime le rapport sériel, et une
  tranche qui plante fait rougir le run.
- R-OG-26.3 Les revues indépendantes d'un même commit synchronisé (celle du tester
  et celle de l'ITSO, `AGENTS.md`, « Task branches and releases ») SHALL être
  démarrées en parallèle, chacune avec son agent et son verdict. Après la dernière
  fusion d'un run, la suite complète SHALL tourner une fois sur la branche de tâche
  intégrée, par tranches comme en R-OG-26.2, et cette exécution est la barrière : les
  contrôles par tâche de R-OG-26.1 ne la remplacent jamais. *Check* : les deux
  revues d'un commit bouchon tournent en même temps ; un plan dont toutes les
  tâches ont passé leurs contrôles exécute quand même la suite complète une fois
  avant la revue et y échoue quand la branche intégrée est rouge.
- R-OG-26.4 Le temps écoulé des contrôles de chaque tâche et de chaque tranche SHALL
  être enregistré et affiché sur la page du run à côté des tâches de R-OG-23.7, en
  lecture seule, sans contrôle inerte. *Check* : la page servie d'un run bouchon
  montre une durée pour chaque tâche et chaque tranche.
- R-OG-26.5 Le comportement SHALL être couvert hors ligne. La suite SHALL contenir
  une plante qui abandonne une tranche sans faire échouer le run et une qui fait
  partager un même dossier de stockage à deux tranches, chacune faisant rougir un
  contrôle. *Check* : les deux plantes échouent la suite.

### 27. Des heures dans l'heure du système (R-OG-27)

- R-OG-27.1 Chaque date et heure que les pages affichent (le tableau des étapes,
  le début et la fin d'une tentative, les lignes de transcription, les lectures
  d'utilisation, les lignes de surveillance et la vue brute) SHALL être affichée
  dans le fuseau horaire du système du lecteur, tel que le navigateur le
  rapporte, jamais en UTC par défaut. Les valeurs stockées restent en UTC et
  inchangées. Une heure s'affiche `AAAA-MM-JJ HH:MM:SS` avec le décalage du fuseau
  (par exemple `+01:00`) sur la même ligne ou dans son `title` ; une heure absente
  se lit « not recorded ». *Check* : avec un fuseau de navigateur `Europe/Zurich`,
  la page servie rend `2026-12-09T14:14:28+00:00` en `15:14:28 +01:00`, et avec le
  fuseau `UTC` en `14:14:28 +00:00` ; aucune chaîne stockée de forme `...+00:00`
  n'est affichée telle quelle.
- R-OG-27.2 Une seule fonction de formatage SHALL servir toutes les pages, de sorte
  que deux pages ne montrent jamais le même instant différemment, et une valeur
  illisible SHALL être affichée telle que stockée, jamais comme `Invalid Date`. Le
  fuseau SHALL venir du navigateur au moment du rendu et le serveur SHALL ne pas
  le deviner. *Check* : un second formateur planté, ou un `Invalid Date`, fait
  rougir le contrôle ; le même instant sur deux pages se lit pareil.
- R-OG-27.3 Les durées écoulées (R-OG-26.4) et les intervalles entre deux heures
  SHALL être calculés depuis les valeurs UTC stockées, de sorte qu'un changement de
  fuseau ou d'heure d'été n'altère jamais une durée. *Check* : la même paire
  stockée donne la même durée sous deux fuseaux, à travers un changement d'heure
  d'été.

### 28. Une transcription lisible sans phrase d'attente (R-OG-28)

- R-OG-28.1 La vue lisible d'une transcription (R-OG-19) SHALL ne jamais montrer la
  ligne « an update this page renders in the raw view only » à la place d'un
  contenu. Chaque enregistrement que le rendu ne transforme pas en texte SHALL être
  traité de l'une de deux façons : un enregistrement qui porte une information pour
  le lecteur (un plan, un statut, un mode ou une valeur d'utilisation) est rendu
  en une courte ligne lisible, et un enregistrement purement technique (commandes
  annoncées, échos de configuration, fragments vides) est écarté de la vue lisible
  et compté dans une ligne de fin, « N technical records are in the raw view ».
  *Check* : une transcription contenant chaque type de mise à jour présent dans les
  runs stockés se rend sans la phrase d'attente ; une mise à jour de plan montre ses
  éléments ; la ligne de fin donne le compte exact des enregistrements écartés ; la
  vue brute les liste toujours tous.
- R-OG-28.2 Un appel d'outil SHALL apparaître en une seule ligne dont le statut suit
  l'appel (`pending`, `in_progress`, `completed`, `failed`) : les mises à jour
  suivantes du même identifiant d'appel remplacent le statut de cette ligne et
  n'ajoutent jamais de ligne, de sorte que « Waiting for background work -
  in_progress » est remplacé par son issue quand il se termine. Un appel encore
  `in_progress` à la fin de la tentative se lit « not finished ». *Check* : un
  appel à trois mises à jour donne une ligne portant le dernier statut ; un appel
  jamais terminé se lit « not finished » une fois la tentative finie.
- R-OG-28.3 Des lignes consécutives de même texte et de même locuteur SHALL être
  montrées une fois avec un compteur de répétitions. *Check* : cinq lignes
  identiques se rendent en une ligne avec « x5 », et deux lignes différentes
  restent deux lignes.

### 29. Livraison depuis la fenêtre de lancement (R-OG-29)

- R-OG-29.1 Le formulaire de lancement SHALL porter une case « Livrer à la fin »,
  **cochée par défaut**. Cochée, le lancement démarre le run sans `--no-deliver`,
  de sorte que le run livre à son achèvement comme le `start` en ligne de commande
  (fusion dans la branche par défaut, push, branche et tag de version,
  `AGENTS.md`, « Task branches and releases »). Décochée, il démarre avec
  `--no-deliver`. Ceci amende R-OG-11.3, dont l'argv portait toujours
  `--no-deliver`. La confirmation énonce le choix en toutes lettres (« Ce run
  livrera dans `main` à son achèvement » ou « Ce run ne livrera pas »), et la page
  du run l'affiche. *Check* : un interpréteur bouchon enregistre l'argv sans
  `--no-deliver` pour le formulaire par défaut et avec lui quand la case est
  décochée ; le texte de confirmation nomme chaque cas ; une confirmation refusée
  n'enregistre aucun lancement.
- R-OG-29.2 La livraison depuis la fenêtre SHALL obéir à toutes les barrières de la
  ligne de commande : en phase `prod` elle attend les approbations et les verdicts
  du tester et de l'ITSO, en phase `dev` elle consigne les décisions ouvertes et
  continue, et une livraison qui ne peut pas aboutir (checkout de la branche par
  défaut sale, push rejeté, conflit de version) s'arrête avec sa raison affichée
  sur la page du run, sans rien de fusionné à moitié. La case n'abaisse jamais une
  barrière. *Check* : en phase `prod` avec un verdict manquant le run bouchon ne
  livre pas ; en phase `dev` il livre ; un push rejeté laisse la branche par défaut
  inchangée et montre la raison.
- R-OG-29.3 La livraison d'un run sur un projet cible (R-OG-24) va dans la branche
  par défaut de ce projet, et la case SHALL être affichée avec le nom du projet à
  côté, pour que l'opérateur voie quel dépôt recevra la fusion. *Check* : le
  formulaire nomme le projet sélectionné à côté de la case.

### 30. L'UTF-8 est la norme (R-OG-30)

- R-OG-30.1 Tout texte que la console, les pages, les transcriptions, les
  journaux, le stockage et les fichiers qu'elle écrit produisent ou lisent SHALL
  être en UTF-8, déclaré à chaque frontière et jamais laissé à la locale de
  l'hôte : les flux standard, chaque fichier ouvert en texte (avec un `encoding`
  explicite), les tubes des processus enfants, les colonnes texte du stockage et
  chaque réponse HTTP (`Content-Type` avec `charset=utf-8`). Une console dont la
  locale dit `cp1252`, `latin-1` ou `C` SHALL imprimer les mêmes octets qu'une
  console dont la locale dit UTF-8. *Check* : sous un flux `cp1252` et une locale
  `C`, une ligne française avec accents, une ligature, un mot non latin et un
  émoji s'imprime en mêmes octets UTF-8 ; une analyse statique d'`orchestration/`
  ne trouve aucun `open()` en mode texte sans `encoding` ni réponse sans le jeu de
  caractères ; une occurrence plantée fait rougir l'analyse.
- R-OG-30.2 Aucune sortie SHALL replier le texte en ASCII. Le repli que `R-A-24`
  appliquait au bloc de questions est retiré partout, pas seulement pour ce bloc :
  accents, ligatures, écritures non latines et émojis sont imprimés tels quels,
  dans la console, dans les pages et dans les journaux. L'autorité SHALL consigner
  ce retrait dans un item `S1-` et le contrôle interne au module de R-A-24 SHALL
  vérifier le texte imprimé, non sa forme repliée. *Check* : le bloc de questions,
  un message d'étape et une ligne de transcription imprimés avec accents sont
  identiques à l'octet à leur source ; aucune fonction nommée pour replier ne reste
  dans `orchestration/`.
- R-OG-30.3 Seul un texte imprimable SHALL atteindre un terminal ou une page tel
  quel. Les caractères de contrôle (C0 et C1, sauf le saut de ligne et la
  tabulation), les caractères de format (catégorie `Cf`) et les surcharges et
  isolats bidirectionnels SHALL s'afficher en un `?` visible et jamais en tant que
  le caractère, de sorte qu'une ligne stockée ne puisse ni déplacer le curseur, ni
  masquer du texte, ni le réordonner. *Check* : une ligne contenant une séquence
  d'échappement, une surcharge droite-à-gauche et un joint de largeur nulle
  imprime chacun en `?`, et le texte imprimable voisin est inchangé.
- R-OG-30.4 Là où la console coupe le texte à 80 colonnes d'affichage, la largeur
  SHALL se mesurer à une colonne par point de code, une marque combinante comptant
  zéro, de sorte qu'un mot accentué, en forme précomposée ou décomposée, occupe la
  même largeur. *Check* : `é` en un point de code et `e` suivi d'un accent aigu
  combinant mesurent chacun une colonne, et une ligne de 80 tels caractères n'est
  pas coupée.
- R-OG-30.5 La norme SHALL être écrite une fois, dans `AGENTS.md` (« Language ») et
  dans l'autorité, et une clause des spécifications qui limite la sortie à l'ASCII
  SHALL être amendée par un item `S1-`. *Check* : une recherche dans `AGENTS.md` et
  dans l'autorité trouve la norme et aucune clause qui prescrit un repli en ASCII.

### 31. Une page de lancement où rien n'est désactivé faute de preuve (R-OG-31)

- R-OG-31.1 La page de lancement SHALL être entièrement fonctionnelle : aucun
  contrôle n'est désactivé parce qu'une fonction est « pas encore prouvée » ou « pas
  encore mesurée ». Le champ de **demande saisie** est activé et le lancement
  confirmé d'une demande saisie crée un run par le service côté hôte, exactement
  comme le lancement d'un fichier de spécification (R-OG-11). Ceci retire la limbe
  désactivée de `RS-268`. *Check* : avec un service bouchon, une demande saisie
  lancée depuis la page crée un run dont la demande est ce texte ; la page servie ne
  porte aucune phrase « Disabled: » pour ce champ.
- R-OG-31.2 Chaque champ de modèle SHALL être un choix parmi les modèles disponibles
  pour l'agent choisi (R-OG-20.5), jamais un champ vide et désactivé. Au chargement de
  la page, le service côté hôte SHALL lire de lui-même le catalogue de chaque agent,
  sans attendre un clic, et remplir les listes. Un agent dont le catalogue ne peut pas
  être lu propose exactement une entrée, « Agent default (not listed) », sélectionnée,
  et en montre la raison en texte à côté d'un contrôle « Refresh » qui marche ; le
  modèle par défaut de l'agent est alors utilisé et enregistré. *Check* : au chargement
  le service bouchon est interrogé sur le catalogue de chaque agent proposé ; un agent
  bouchon au catalogue de trois modèles liste les trois ; un agent bouchon sans
  catalogue lisible montre l'entrée par défaut seule et une raison, et le champ est
  activé.
- R-OG-31.3 « Apply to all steps » SHALL fixer l'agent et le modèle de chaque étape en
  une action, et le choix propre à chaque étape SHALL rester modifiable ensuite. Le
  run enregistré porte l'agent et le modèle de chaque étape tels qu'affichés.
  *Check* : un « apply » change les cinq étapes ; changer une étape ensuite ne change
  que celle-là ; le run créé enregistre les cinq choix.
- R-OG-31.4 Depuis une page fraîchement chargée, un lancement dont chaque champ est
  laissé à sa valeur par défaut et auquel on donne un fichier de spécification ou une
  demande saisie SHALL réussir, le contrôle de lancement étant activé dès que l'un des
  deux est donné. *Check* : sur un service bouchon un lancement par défaut crée un
  run, et le contrôle de lancement n'est désactivé que tant qu'aucun fichier ni
  aucune demande n'est donné, avec cette raison en texte.
- R-OG-31.5 Le recensement du tester sur la page de lancement SHALL exercer chacun de
  ses contrôles (R-OG-22.1, R-OG-22.4) : flux, phase, demande saisie, « Apply to
  all », les cinq sélecteurs d'agent, les cinq champs de modèle, la section des
  rôles (R-OG-20.6), la limite de parallélisme (R-OG-23.2), le sélecteur de projet
  (R-OG-24.1), « Deliver at the end » (R-OG-29.1) et « Launch », chacun avec son
  succès, son refus et sa raison de désactivation. *Check* : le recensement liste ces
  contrôles depuis le balisage servi et rougit quand l'un est inerte ou désactivé
  sans raison.

- R-OG-31.6 Les limites de taille d'une demande saisie SHALL concorder sur tout le
  chemin : la page accepte un corps de lancement d'au moins 72 Kio, le service
  côté hôte accepte une ligne de requête d'au moins 512 Kio (la ligne est échappée
  en ASCII, donc un caractère peut prendre six octets), et la demande saisie
  elle-même reste d'au plus 64 Kio (R-OG-31.1). Une demande saisie de 64 Kio ou
  moins SHALL ne jamais être refusée pour la taille du corps ou de la ligne, et une
  demande plus longue SHALL être refusée avec une raison qui nomme 64 Kio. *Check* :
  avec un service factice, une demande saisie d'environ 9 000 caractères, et une de
  64 Kio faite de lettres accentuées, créent un run ; une de 64 Kio plus un octet
  est refusée avec cette raison.

### 32. Claude comme agent qui exécute des étapes (R-OG-32)

- R-OG-32.1 `claude` SHALL être un type d'agent à côté de `vibe` et `codex` : un run,
  une étape ou un rôle (R-OG-20) peut le nommer, `create` et la fenêtre de lancement
  l'acceptent, et il n'est proposé que si la CLI Claude Code est trouvée (R-OG-12.8,
  `~/.local/bin` compris). Une étape qui le nomme l'exécute ; aucune ne retombe en
  silence sur un autre agent. *Check* : avec un exécutable `claude` bouchon dans le
  chemin le type est proposé et un run bouchon exécute son étape avec lui ; sans lui il
  est listé « Not installed » avec sa raison (R-OG-13.5) et un run qui le nomme est
  refusé par une ligne `Error: `.
- R-OG-32.2 La console SHALL piloter Claude uniquement par une interface documentée
  non interactive : un adaptateur ACP quand il est installé, sinon le mode de flux sans
  tête de la CLI, jamais son terminal interactif. Le constructeur SHALL vérifier sur la
  version installée laquelle des deux elle offre et comment elle liste et choisit un
  modèle (comme R-OG-20 l'exige pour les autres agents), et le run enregistre
  l'interface utilisée. *Check* : le bouchon couvre les deux interfaces ; l'interface
  enregistrée d'une tentative est affichée sur la page du run.
- R-OG-32.3 Les modèles de l'agent `claude` SHALL être ceux que son propre catalogue
  liste sur cette machine (R-OG-20.5), parmi lesquels `claude-haiku-5-5`,
  `claude-sonnet-5-5`, `claude-opus-5-5` et `claude-fable-5-2` quand le compte les
  offre, de sorte qu'on peut donner à une étape ou à un rôle, par exemple, Haiku 5.5
  pour relire et un modèle plus grand pour planifier. Un modèle qui n'est plus listé
  fait échouer l'étape en le nommant (R-OG-20). *Check* : un catalogue bouchon de
  trois modèles remplit la liste déroulante ; un modèle disparu fait échouer l'étape
  avec son nom.
- R-OG-32.4 Les garde-fous des autres agents SHALL rester inchangés : aucune lecture
  de stdin (R-A-20), écritures confinées à l'espace de travail ou au worktree du run
  (R-OG-23.3, R-OG-24.2), transcription capturée et masquée (R-A-03), ligne de
  battement (`AGENTS.md`, « Git hygiene »), une interruption qui arrête le tour
  (R-OG-16.5), et aucun identifiant lu, stocké ou transmis par la console : la CLI
  utilise la connexion de l'opérateur. *Check* : le processus bouchon est lancé avec
  stdin fermé et un environnement minimal sans jeton ; une demande d'arrêt
  l'interrompt ; sa transcription est masquée.
- R-OG-32.5 Le comportement SHALL être couvert hors ligne avec des exécutables
  bouchons et sans réseau. *Check* : la suite porte les contrôles de R-OG-32.1 à
  32.4 sans vrai `claude` ni compte.

### 33. Deux spécialistes du design au lieu d'un (R-OG-33)

- R-OG-33.1 Le rôle `product_designer` SHALL être remplacé par deux rôles ayant
  chacun son profil : `ux_analyst` (`agents/ux_analyst.md`, la dimension du flux :
  tâches, flux, états et formulations, comptés et cités depuis l'application telle
  qu'elle est) et `ui_designer` (`agents/ui_designer.md`, la dimension visuelle,
  d'interaction et d'accessibilité : maquettes mesurées, spécimens, jetons et
  états). Les deux profils sont écrits sur autorisation de l'opérateur au début de
  cette version et ne sont pas réécrits par le run ; `agents/product_designer.md`
  SHALL être supprimé. Les rôles passent à douze partout où les onze étaient
  comptés : le tableau des rôles d'`AGENTS.md`, `docs/team-workflow.md`,
  `README.md`, la page Profils et ses étiquettes de barrière (`UX` et `UI`,
  R-OG-7), la section des rôles de la fenêtre de lancement (R-OG-20.6), les prompts
  d'`orchestration/backends.py`, les règles d'`agents/team_lead.md`, et le compte
  des profils dans l'autorité (avec son re-pin et la barrière de spécification).
  *Check* : `agents/` porte `ux_analyst.md` et `ui_designer.md` et aucun
  `product_designer.md` ; une recherche ne trouve aucun `product_designer` hors de
  l'historique sous `docs/` ; la page Profils liste douze rôles et la fenêtre de
  lancement offre chacun ; le compte de profils de la suite se lit douze.
- R-OG-33.2 La règle de planification SHALL consulter les deux rôles quand une
  tâche touche l'interaction, une interface visuelle, la présentation du terminal ou
  un livrable visuel, en deux vagues : l'`ux_analyst` d'abord, dont le contrat de
  flux est ensuite consommé par l'`ui_designer`. Chacun fait entrer ses
  constats bloquants dans les exigences par le `spec_specialist` comme tout autre
  spécialiste (`AGENTS.md`, « Planning »). La recommandation de l'un ou de l'autre,
  quand une décision d'opérateur à option recommandée atteint la pré-vérification,
  est suivie sans être posée (`agents/team_lead.md`, règle 6). *Check* : le prompt
  de planification nomme les deux rôles et leur ordre ; un plan bouchon avec un
  changement d'interface consigne deux contributions, ou deux constats « no
  impact ».
- R-OG-33.3 Les livrables SHALL avoir des places fixes : l'analyse de flux sous
  `docs/design/flows/<task>.md`, les spécimens et captures sous `build/previews/`, et
  le tableau de couverture (chaque état de l'inventaire du flux face à la maquette
  qui le montre) dans la note de design. Un design dont le tableau de couverture
  a une case vide SHALL ne pas être approuvé. *Check* : un test lit le tableau de
  couverture de chaque note de design et rougit sur une case vide.
- R-OG-33.4 Ce run SHALL mettre les deux rôles au travail sur la page qu'il
  construit : l'`ux_analyst` écrit l'analyse de flux de la tâche « lancer un run » et
  de la tâche « suivre un run et agir dessus » depuis les pages servies, avec les
  comptes, l'inventaire des états et le journal des frictions, et l'`ui_designer`
  livre le spécimen, la feuille de cotes et le livret de textes de la page de
  lancement, que R-OG-31 et R-OG-23 à R-OG-29 implémentent ensuite. *Check* :
  `docs/design/flows/` contient les deux analyses avec un compte actuel et un
  compte proposé, et `build/previews/` contient le spécimen aux cinq tailles 320, 768, 1024, 1440 et 2560 px.
- R-OG-33.5 Pour démarrer le design d'une application, l'`ui_designer` SHALL
  toujours créer des thèmes CSS candidats : **3 dans un run `dev` et 6 dans un run
  `prod`**. Ces valeurs par défaut SHALL ne pas être diminuées par le rôle, et un
  nombre de thèmes indiqué dans la demande SHALL primer sur elles. Un tiers des
  thèmes (1 sur 3, 2 sur 6, arrondi au supérieur, au moins 1) SHALL être des thèmes de projet,
  tirés du contexte du projet (README, nom et domaine du produit, palette existante,
  logo, terminologie, public) avec une courte justification nommant les éléments de
  contexte utilisés ; les autres sont des thèmes neutres nettement différents les uns
  des autres. Chaque thème SHALL respecter les règles de contraste du profil en clair
  et en sombre et venir avec un spécimen aux cinq tailles et un favicon dans la
  palette du thème (source SVG avec variante pour le thème sombre, `favicon.ico` en
  16 et 32 px, icône tactile de 180 px) ; le favicon du thème choisi SHALL être celui
  que les pages référencent. *Check* :
  `build/previews/themes/` contient 3 fichiers de thème dans un run `dev` et 6 dans
  un run `prod` (ou le nombre indiqué par la demande), et la note de design liste lesquels sont des thèmes de projet avec
  leur justification.

### 34. Révision des thèmes (R-OG-34)

Cette version modifie les thèmes de l'interface web, la carte Ollama de la
section 35 et les jauges d'usage de la section 36, et rien d'autre.

- R-OG-34.1 La version SHALL se limiter aux thèmes, à la carte Ollama et aux jauges
  d'usage : les jetons de couleur de `orchestration/web/assets/app.css`, le sélecteur
  de thème, le favicon, les documents de design, R-OG-35 et R-OG-36. Aucune route autre que la route de favicon
  `/favicon/<name>` de R-OG-34.5, aucun comportement, aucun contrôle autre que le sélecteur et ceux de la carte Ollama, et aucune
  exigence hors R-OG-13, R-OG-17, R-OG-18, cette section, R-OG-35 et R-OG-36 ne change.
  *Check* : le recensement des contrôles (R-OG-22.4) de chaque page est inchangé
  sauf les options du sélecteur et celles de la carte Ollama, et aucun module hors de
  `orchestration/web/`, `orchestration/bridge.py` et de leurs tests n'est modifié.
- R-OG-34.2 La révision SHALL commencer par une mesure. Pour chacun des dix
  thèmes de R-OG-18.1, l'`ui_designer` SHALL consigner le contraste calculé de
  chaque paire texte, contrôle, anneau de focus et jauge, et rendre la page de
  lancement, la page d'un run et la page des questions à 320, 768, 1024, 1440 et
  2560 px CSS, dans `docs/design/` et `build/previews/`. Une paire sous WCAG 2.2 AA
  SHALL être réparée et montrée avant et après. *Check* : la note de design contient
  le tableau des dix thèmes avec les valeurs mesurées, et une paire à faible contraste
  plantée fait échouer la suite.
- R-OG-34.3 Chaque jeton SHALL être défini une fois et chaque thème SHALL
  redéfinir seulement des jetons, jamais un sélecteur ni une règle. Un thème qui
  manque d'un jeton SHALL faire échouer un contrôle. Les thèmes clair et sombre
  d'une même famille SHALL garder la même teinte et la même hiérarchie, et les dix
  thèmes SHALL se distinguer nettement les uns des autres. *Check* : un test liste
  les jetons du bloc racine et les trouve dans chacun des dix thèmes ; un jeton
  manquant planté le fait échouer.
- R-OG-34.4 L'`ui_designer` SHALL proposer des thèmes candidats comme en R-OG-33.5,
  3 dans un run `dev` et 6 dans un run `prod` sauf si la demande indique un autre
  nombre, un tiers d'entre eux étant des thèmes de projet tirés du contexte du
  projet, chacun avec son spécimen aux cinq tailles. Les candidats SHALL être
  proposés, pas adoptés : le sélecteur garde les dix thèmes de R-OG-18.1 tant que
  l'opérateur n'a pas nommé un candidat à adopter dans le fichier des décisions, et un
  candidat adopté devient la onzième option, toutes ses paires de R-OG-34.2 étant
  mesurées. *Check* : `build/previews/themes/` contient les fichiers candidats, la
  note de design liste les thèmes de projet avec leur justification, et le nombre
  d'options du sélecteur vaut dix plus les candidats adoptés.
- R-OG-34.5 Chaque page SHALL référencer un favicon : une source SVG qui reste lisible
  sur une barre d'onglets sombre, avec le repli `favicon.ico` (16 et 32 px) et une
  icône tactile de 180 px, tous servis depuis les propres ressources de la console,
  sans ressource externe. L'icône SHALL être lisible à 16 px. *Check* : chaque page
  servie porte un seul `<link rel="icon">`, les fichiers sont servis avec leur type, et
  le rendu à 16 px figure dans la note de design.
- R-OG-34.6 R-OG-18.2 SHALL continuer à tenir : le choix persiste dans le navigateur
  et, sans choix, la page suit le système. R-OG-18.3 SHALL tenir pour chaque thème :
  pas de style en ligne, pas de script en ligne, pas de ressource externe. *Check* : les
  contrôles de R-OG-18 passent inchangés pour les dix thèmes et pour tout candidat
  adopté.
- R-OG-34.7 Le comportement SHALL être couvert hors ligne et SHALL ne nécessiter aucun
  fournisseur. La suite SHALL comporter un plant qui abaisse une paire de contraste et
  un qui retire un jeton d'un thème, chacun faisant rougir un contrôle. *Check* : les
  deux plants font échouer la suite.

### 35. Une carte Ollama utilisable (R-OG-35)

La carte de R-OG-13 suppose un Ollama démarré comme conteneur : sur une machine où
Ollama tourne nativement et répond sur `127.0.0.1:11434`, elle affiche « Disabled »,
aucune version et « No model measured », et aucune de ses actions n'est utilisable.
Cette section fait lire Ollama lui-même à la carte.

- R-OG-35.1 À chaque chargement de la page Ollama, la console SHALL interroger
  l'Ollama qui répond sur `127.0.0.1:11434` pour sa version (`/api/version`) et ses
  modèles (`/api/tags`), avec un délai borné et aucune adresse autre que la boucle
  locale, qu'il ait été démarré comme conteneur ou nativement. S'il répond, la carte SHALL
  indiquer « Enabled » avec la version qu'Ollama a rapportée. S'il ne répond pas,
  la carte SHALL indiquer « Disabled » avec la raison en texte et SHALL ne rien envoyer
  ailleurs. *Check* : un Ollama factice sur un port local qui répond aux deux routes
  donne une carte activée avec sa version ; un port fermé donne une carte désactivée
  avec sa raison ; aucune requête ne quitte la boucle locale.
- R-OG-35.2 La liste des modèles SHALL être celle qu'Ollama rapporte : nom, taille et
  quantification pris de sa réponse, chaque modèle étant montré même jamais mesuré. Le
  verdict de R-OG-13.4 SHALL apparaître à côté d'un modèle une fois mesuré et « not
  measured » avant. *Check* : une réponse factice de deux modèles rend deux lignes avec
  leur taille, leur quantification et « not measured » ; après « Measure » le verdict
  apparaît sur sa seule ligne.
  Amendé en v2.9.6 : les verdicts sont ceux de R-OG-75.
- R-OG-35.3 Tant qu'Ollama répond, « Measure », « Download » et « Uninstall » SHALL être
  activés et SHALL agir après la confirmation de R-OG-13.3, et la liste SHALL être relue
  après chaque action. Ils SHALL être désactivés avec leur raison en texte seulement
  quand Ollama ne répond pas (R-OG-13.5). « Stop » SHALL rester désactivé, avec sa
  raison, quand la console ne gère pas de conteneur. *Check* : contre un Ollama factice
  chaque action a lieu une fois après une confirmation et aucune après un refus, la liste
  reflète le résultat, et avec le factice fermé chaque action est désactivée et dit
  pourquoi.
- R-OG-35.4 Les lignes de l'image et du GPU SHALL montrer ce qui est mesuré et
  `not reported` sinon, jamais un simple tiret ni une image que la machine ne fait pas
  tourner. *Check* : avec un factice natif, les lignes de l'image et du GPU disent
  `not reported`.
- R-OG-35.5 Le comportement SHALL être couvert hors ligne avec un Ollama factice et sans
  réseau. La suite SHALL comporter un plant qui fait ignorer à la carte les modèles
  qu'Ollama rapporte et un qui active une action alors qu'Ollama ne répond pas, chacun
  faisant rougir un contrôle. *Check* : les deux plants font échouer la suite.

### 36. Des jauges d'usage qui lisent ce que dit le CLI (R-OG-36)

La page Providers de R-OG-17 ne dessine aucune jauge sur cette machine : la carte
Anthropic dit « No usage reading recorded » et chaque carte montre `version -`, alors
que le CLI Claude Code installé répond à `claude -p "/usage"` par son propre rapport
(mesuré sur 2.1.341) : `Current session: 7% used · resets Dec 10, 6:20am
(Europe/Brussels)` et `Current week (all models): 27% used · resets Dec 14, 2am
(Europe/Brussels)`, précédés d'une ligne d'avertissement sur la fin de la connexion.
Le parseur de R-OG-17.1 lit une autre formulation, il ne trouve donc aucune fenêtre.

- R-OG-36.1 La lecture d'usage d'un fournisseur SHALL analyser la formulation que son
  propre CLI imprime, pas celle que la console préférerait. Pour Claude Code, c'est une
  fenêtre par ligne `<libellé> : <N>% used`, suivie d'un séparateur (`·` ou `;`) et de
  `resets <date et heure> (<nom de fuseau>)` ; le libellé est montré tel que le CLI
  l'énonce (`Current session`, `Current week (all models)` et toute autre ligne
  `Current week (...)`). Une heure de réinitialisation ne porte ni année ni décalage :
  elle SHALL être placée par le fuseau nommé et montrée dans le fuseau du système du
  lecteur (R-OG-27) ; celle qui ne peut pas être placée SHALL être montrée comme le CLI
  l'a écrite. *Check* : le rapport synthétique ci-dessus rend deux jauges de 7 et 27 pour
  cent avec leurs deux heures, une troisième ligne `Current week (...)` rend une
  troisième jauge, et une ligne que le parseur ne sait pas lire est montrée en texte et
  jamais supprimée.
- R-OG-36.2 Une jauge SHALL montrer son pourcentage et son libellé en texte à côté
  de la barre, exposer la barre avec `role="meter"` et sa valeur, et ne jamais porter la
  valeur par la seule couleur. Une valeur au-dessus de 100 ou en dessous de 0 SHALL ne
  dessiner aucune barre et montrer la phrase en texte. La barre SHALL tenir dès 320 px
  CSS sans défilement horizontal, dans chaque thème avec le contraste de R-OG-18.3.
  *Check* : la carte servie porte un « meter » par fenêtre avec sa valeur, un `140%`
  planté ne dessine aucune barre, et les paires de contraste de la jauge passent pour
  chaque thème.
- R-OG-36.3 Une ligne du rapport qui n'est pas une fenêtre (un avertissement sur la fin
  de la connexion, une note disant que les chiffres sont approximatifs) SHALL être
  montrée sur la carte comme un avis en texte, pour que l'opérateur voie que la
  connexion se termine dans quelques jours. *Check* : la ligne d'avertissement
  synthétique s'affiche sur la carte et aucune jauge n'en est tirée.
- R-OG-36.4 La carte SHALL montrer la version que son CLI rapporte avec `--version`,
  lue avec le même enfant borné que l'état, et `not reported` quand le CLI ne répond rien,
  jamais un simple tiret. *Check* : un CLI factice répondant `2.1.341` l'affiche, et un
  CLI muet affiche `not reported`.
- R-OG-36.5 Un fournisseur dont le CLI n'a pas de commande d'usage SHALL garder la
  phrase de R-OG-17.3 avec sa raison et aucune jauge, et aucun nombre SHALL être
  inventé. *Check* : un factice sans commande d'usage rend la raison et aucun meter.
- R-OG-36.6 La fenêtre de lancement SHALL montrer, à côté de chaque agent qu'elle
  propose, le pourcentage d'usage de la fenêtre la plus consommée que la lecture de cet
  agent contient (R-OG-36.1), en texte avec son libellé, par exemple `Current week (all models): 27% used`. À 80 pour cent ou
  plus, la ligne SHALL porter un avertissement en texte et le lancement SHALL rester
  possible ; un agent sans lecture montre `usage not reported` et aucun nombre. La lecture
  est celle que la page Providers a stockée et un chargement de la fenêtre de lancement
  SHALL ne lancer aucun enfant. *Check* : une lecture stockée de 7 et 27 pour cent montre
  27 à côté de son agent, une lecture de 85 montre l'avertissement et laisse
  Lancer activé, un agent sans lecture montre `usage not reported`, et un chargement de
  la fenêtre de lancement ne lance rien.
- R-OG-36.7 Le comportement SHALL être couvert hors ligne avec un rapport synthétique et
  sans fournisseur. La suite SHALL comporter un plant qui fait perdre une fenêtre au
  parseur et un qui dessine une jauge pour une valeur que le rapport n'a pas donnée,
  chacun faisant rougir un contrôle. *Check* : les deux plants font échouer la suite.

### 37. Limites d'usage et fichier de plan (R-OG-37)

Un run de la version v2.7.1 a épuisé son quota de cinq heures et a continué : la réponse
de l'agent « You've hit your 5-hour limit · resets 5:40pm (Europe/Brussels) » comptait
comme un échec ordinaire, si bien que la boucle de reprises relançait l'étape environ
toutes les deux secondes jusqu'à épuisement de son budget, et chaque échec écrivait cette
phrase par-dessus le fichier de plan du run, de sorte que la revue suivante devait
reconstruire un plan qui existait déjà.

- R-OG-37.1 Une étape dont le résultat indique que la limite d'usage de l'agent est
  atteinte (une ligne `You've hit your <fenêtre> limit` avec l'heure de réinitialisation
  donnée par l'agent) SHALL arrêter le run avec le statut de sortie 1, SHALL nommer cette
  ligne et inviter l'opérateur à reprendre après la réinitialisation, et SHALL NOT
  consommer une reprise de `--max-retries`. *Check* : une étape factice qui répond cette
  ligne termine le run aussitôt, son compte de reprises inchangé, et une étape en échec
  avec tout autre message est toujours relancée.
- R-OG-37.2 Un avis de limite d'usage SHALL NOT être écrit comme plan du run
  (`docs/plans/run-<id>-plan.md`) et SHALL NOT créer de commit : le plan déjà enregistré
  reste octet pour octet tel qu'il était. *Check* : après qu'une étape `plan` a rendu un
  plan, une étape ultérieure qui rend l'avis de limite laisse le fichier inchangé et la
  branche sans nouveau commit.
- R-OG-37.3 Le comportement SHALL être couvert hors ligne, sans agent. La suite SHALL
  comporter un plant qui fait relancer la console sur un avis de limite d'usage et un qui
  laisse l'avis écraser le plan, chacun faisant rougir un contrôle. *Check* : les deux
  plants font échouer la suite.

### 38. Une refonte visuelle que l'opérateur peut juger (R-OG-38)

Les pages de la console s'affichent avec les styles par défaut du navigateur : le
formulaire de lancement est une colonne de champs sans style dont le bouton est sous la
ligne de flottaison, un run est une ligne de texte, et deux relecteurs ont signé le design
sans que personne ait regardé une page rendue. La demande de la v2.7.1 interdisait tout
changement au-delà du contraste des thèmes, si bien que les rôles ne pouvaient pas faire
mieux. Cette section permet à une demande de réclamer une refonte et dit comment elle est jugée.

- R-OG-38.1 Une demande PEUT réclamer une refonte visuelle de pages nommées ; le « rien
  d'autre ne change » d'une version antérieure ne la lie pas. Une refonte SHALL définir un
  langage visuel unique en jetons (une échelle d'espacement 4/8 px, une échelle de rayons,
  trois niveaux d'élévation au plus, des pastilles d'état portant un mot) et l'appliquer à
  chaque page qu'elle nomme. *Check* : la feuille de style définit chaque jeton une fois
  et les pages nommées les utilisent, sans page restée dans l'aspect par défaut du
  navigateur.
- R-OG-38.2 Le travail de design SHALL partir de `docs/design/brief.md`, et chaque
  décision SHALL nommer la référence ou la ligne du brief qu'elle suit. Un rôle qui
  s'écarte du brief SHALL le dire et attendre l'opérateur. *Check* : la note de design cite
  le brief pour chaque décision.
- R-OG-38.3 Un design SHALL n'être signé qu'avec le PNG de chaque page modifiée à 320,
  768, 1024, 1440 et 2560 px CSS produit par `python tools/shoot.py`, ouvert et regardé par
  le rôle qui signe, avec au moins deux tours enregistrés de rendu, critique et correction.
  *Check* : les images existent pour chaque page modifiée et chaque largeur, et la note
  consigne les deux tours.
- R-OG-38.4 Chaque tâche principale SHALL avoir un budget dans
  `docs/design/journeys.json` : les contrôles rencontrés avant son action principale,
  `current` et `target`. Le compte SHALL NOT dépasser `current`, et une refonte SHALL le
  faire descendre vers `target`. *Check* : `tests/test_web_journeys.py` passe, et une page
  où vingt contrôles de plus précèdent l'action principale le fait échouer.
- R-OG-38.5 Une refonte SHALL garder WCAG 2.2 AA dans les dix thèmes (R-OG-18.3,
  R-OG-34) et les cinq largeurs sans barre de défilement horizontale. *Check* : les paires
  de contraste de chaque thème passent et le rendu à 320 px n'a aucun débordement
  horizontal.
- R-OG-38.6 Le comportement SHALL être couvert hors ligne. La suite SHALL comporter un
  plant qui fait dépasser son budget au compte de contrôles d'une tâche et un qui retire
  l'image d'une page, chacun faisant rougir un contrôle. *Check* : les deux plants font
  échouer la suite.

### 39. L'usage sur la page Providers (R-OG-39)

La page lit correctement l'usage de Claude Code et lit mal celui des autres fournisseurs.
Elle offre un bouton « Read usage » par carte ; l'opérateur en veut un seul pour la page, une
lecture qui se fait d'elle-même à chaque chargement, et une barre en pourcentage par fenêtre
d'usage.

- R-OG-39.1 La page Providers SHALL offrir une seule commande « Read usage » pour toute la
  page et aucune par carte de fournisseur. Elle SHALL lire tous les fournisseurs. Une source
  qui utilise un identifiant garde le clic confirmé de R-OG-17.1. *Check* : la page servie
  porte exactement une telle commande, et une activation lit chaque fournisseur une fois.
- R-OG-39.2 Chaque chargement ou rechargement de la page SHALL lire l'usage de tous les
  fournisseurs sans clic, et les cartes SHALL afficher la nouvelle lecture à son arrivée,
  sans second rechargement. *Check* : avec des CLI bouchons, un seul chargement affiche la
  lecture de chaque fournisseur.
- R-OG-39.3 Chaque fenêtre d'usage SHALL être dessinée comme une barre horizontale remplie à
  son pourcentage, avec son libellé, le pourcentage et la réinitialisation en texte
  (R-OG-36.2). *Check* : une barre par fenêtre, et le PNG rendu de la page montre le
  remplissage à 320 et 1440 px.
- R-OG-39.4 Le constructeur SHALL exécuter, pour chaque fournisseur installé sur l'hôte, la
  commande ou lire la source qui rapporte son usage, consigner la forme réelle de la sortie
  dans la note de tâche, sans donnée personnelle, et faire correspondre la lecture à cette
  forme. L'opérateur n'est pas sollicité pour ces sorties. Un fournisseur sans usage lisible
  garde R-OG-36.5 : sa raison, pas de barre, pas de nombre. *Check* : une fixture synthétique
  par fournisseur, dans la forme mesurée, affiche les valeurs qu'elle énonce et aucune autre.
- R-OG-39.5 La lecture de Claude Code SHALL continuer de fonctionner, y compris pour une
  ligne de fenêtre qui porte d'autres segments entre le pourcentage et la réinitialisation,
  comme `Current session: 25% used · 32m of 5h · resets Dec 14, 1am (Europe/Brussels)`.
  *Check* : cette ligne affiche une barre à 25 pour cent avec son heure de réinitialisation.
- R-OG-39.6 Le comportement SHALL être couvert hors ligne. La suite SHALL comporter un plant
  qui ajoute une seconde commande « Read usage » et un qui supprime la lecture au chargement,
  chacun faisant rougir un contrôle. *Check* : les deux plants font échouer la suite.
- R-OG-39.7 Les cinq tests de lecture d'usage qui échouent sur `main` (réservation R1 de
  `docs/tasks/run-4ef8aa6dd3b6-decisions.md`, dans `tests/test_web_gauges.py` et
  `tests/test_web_usage.py`) SHALL repasser, leur cause corrigée dans le parseur ou dans le
  test, et aucun résultat SHALL NOT dépendre de la date ni du fuseau de l'hôte. *Check* : les
  cinq passent avec une horloge réglée avant et après un changement d'année.

### 40. L'agent et le modèle de chaque étape (R-OG-40)

Un run créé en ligne de commande sans `--agent` ni `--model` affiche `not recorded` dans la
colonne « Agent and model » de ses étapes (constaté sur le run `4ef8aa6dd3b6`, un run `claude`),
alors que la console sait quel agent a exécuté chaque étape.

- R-OG-40.1 Chaque tentative SHALL enregistrer et afficher l'agent qui l'a exécutée : le choix
  propre à l'étape, sinon l'agent du run. Un modèle choisi pour l'étape SHALL être affiché ;
  sans choix, le modèle que l'agent déclare servir SHALL être affiché, et `model not reported`
  quand il n'en déclare aucun. `not recorded` ne reste que pour les tentatives enregistrées
  avant cette règle. *Check* : un run bouchon créé sans `--agent` ni `--model` affiche son agent
  sur chaque étape tentée, en cours et passée.
- R-OG-40.2 Le comportement SHALL être couvert hors ligne, avec un plant qui retire de la
  tentative l'agent du run et fait rougir un contrôle. *Check* : le plant fait échouer la suite.

### 41. Le rafraîchissement des pages (R-OG-41)

L'opérateur demande de vérifier le rafraîchissement des pages, et de le corriger où il échoue.

- R-OG-41.1 Le constructeur SHALL vérifier, sur une console en marche, ce que chaque page met à
  jour d'elle-même et ce qu'elle laisse périmé, consigner le résultat page par page dans la note
  de tâche, et corriger toute valeur périmée. *Check* : la note liste chaque page, chaque valeur
  affichée et la façon dont elle est rafraîchie.
- R-OG-41.2 Avec `Auto-refresh` enfoncé, la liste des runs, la page d'un run et la page des
  questions SHALL montrer tout changement sans rechargement (R-OG-6.1) : un nouveau run, y
  compris créé en ligne de commande, et le statut, les tentatives, la durée, le début, l'agent
  et le modèle, les tâches et la transcription de chaque étape. Un rafraîchissement ne déplace
  ni le focus ni la position de défilement. *Check* : un magasin modifié sous une page chargée
  est affiché en deux interrogations au plus.
- R-OG-41.3 Un rechargement de toute page SHALL montrer l'état courant du magasin, jamais un
  état antérieur. *Check* : un changement suivi d'un rechargement affiche la nouvelle valeur.
- R-OG-41.4 Le comportement SHALL être couvert hors ligne, avec un plant qui retire du
  rafraîchissement une valeur de la page d'un run et fait rougir un contrôle. *Check* : le plant
  fait échouer la suite.

### 42. Un test plus rigoureux de l'UX et de l'UI, et un meilleur résultat (R-OG-42)

L'opérateur veut un testeur plus exigeant sur l'UX et l'UI, et que les deux soient meilleures
que ce que produit un premier passage.

- R-OG-42.1 Pour une modification d'une page, le testeur SHALL juger la console en marche, pas
  seulement la suite : ouvrir le PNG de chaque page aux cinq largeurs de R-OG-38.3 dans un thème
  clair et un thème sombre, actionner chaque commande et noter son effet, parcourir depuis sa
  page chaque tâche quotidienne de `docs/design/brief.md`, et contrôler les états vide, en
  chargement, en erreur et avec un texte long, l'usage au clavier et le focus visible. *Check* :
  le rapport de test porte une ligne par page, largeur, commande, tâche et état, chacune avec
  son résultat.
- R-OG-42.2 Le testeur SHALL rejeter sur l'un de ces constats : une commande sans effet ou sans
  réponse visible, un contenu coupé ou superposé, une barre de défilement horizontale, une page
  ou une commande laissée à l'apparence par défaut du navigateur, une valeur périmée ou fausse,
  une tâche au-delà de son budget, ou un écart au brief sans décision de l'opérateur. En `dev`,
  le défaut retourne au développeur pour correction avant la fin du run ; il n'est pas seulement
  consigné. *Check* : une commande inerte plantée et un débordement planté sont chacun rejetés.
- R-OG-42.3 Le `ux_analyst` et le `ui_designer` SHALL dépasser les deux tours de R-OG-38.3 : au
  moins trois, le dernier répondant aux constats du testeur. Chacun consigne, page par page, ce
  qui était faible, ce qui a changé et le PNG avant et après. *Check* : la note de design porte
  les trois tours et les deux images de chaque page modifiée.
- R-OG-42.4 Ces devoirs SHALL être écrits dans `agents/tester.md`, `agents/ux_analyst.md` et
  `agents/ui_designer.md`. *Check* : chaque profil énonce le sien.

### 43. L'avis sur l'interpréteur (R-OG-43)

Un plan antérieur a consigné que CPython `3.14.7` portait `CVE-2026-19445` (9.2) et
`CVE-2026-19553` (7.6), corrigées en `3.14.8`, et que `R-A-36` bloquait tout atterrissage. La
réponse de l'opérateur est de passer à `3.14.8`, de mesurer à nouveau et de réémettre les
verdicts. Les deux interpréteurs de cet hôte (`.venv` Windows et WSL) mesuraient `3.14.10` le
2026-12-13 : la version à installer est donc déjà dépassée.

- R-OG-43.1 Le run SHALL utiliser CPython `3.14.8` ou plus récent et SHALL consigner la version
  et celle de `sqlite3` de chaque interpréteur qu'il exécute. *Check* : la note de tâche donne
  les deux.
- R-OG-43.2 Il SHALL mesurer à nouveau, sur cet interpréteur, la suite complète, le jeu de
  garde et `sqlite3`. *Check* : la note porte chaque commande et son résultat.
- R-OG-43.3 L'`itso` SHALL réémettre son verdict et la table d'inventaire de `R-A-36` pour les
  versions mesurées, au nouveau blob de la paire de release, en confirmant d'après les avis publiés que les deux identifiants y sont
  corrigés. Un identifiant encore en zone reste bloquant tant que l'opérateur n'a pas signé une
  acceptation ; le run n'en signe aucune. *Check* : la table nomme les deux identifiants avec
  leur source et leur date.
- R-OG-43.4 Tout interpréteur qui exécute la console ou sa suite SHALL charger SQLite `3.54.0`
  ou plus récent, et la suite SHALL y être mesurée à nouveau. Mesuré le 2026-12-13 : WSL charge
  `3.54.1` ; le `.venv` Windows charge `3.50.4` et c'est lui qu'il faut mettre à niveau.
  *Check* : la note donne `sqlite3.sqlite_version` pour chaque interpréteur, aucun sous
  `3.54.0`.

### 44. UTF-8 reste la norme (R-OG-44)

- R-OG-44.1 UTF-8 est la norme (R-OG-30) et tout changement de cette version SHALL la respecter :
  les lectures d'usage, les rapports et les pages déclarent leur encodage à chaque frontière, sur
  l'hôte Windows comme sous WSL, et `·`, les accents et les textes non latins sont affichés
  inchangés. Un endroit qui dépend de la locale de l'hôte SHALL être corrigé. *Check* : un
  rapport d'usage et une demande contenant ces caractères s'affichent inchangés sous une locale
  d'hôte non UTF-8.

### 45. Une suite de tests plus courte (R-OG-45)

L'opérateur trouve les tests trop longs : ils portent des doublons et des contrôles de
comportements qui n'existent plus.

- R-OG-45.1 Le constructeur SHALL revoir toute la suite et supprimer ou fusionner les tests en
  double, les tests de comportements retirés ou hérités et les fixtures que rien n'utilise. Il
  consigne chaque suppression avec sa raison et, pour un doublon, le test qui couvre encore le
  cas. *Check* : la note de tâche les liste.
- R-OG-45.2 Aucune exigence en vigueur SHALL NOT perdre son contrôle, et aucun plant exigé par
  cette spécification SHALL NOT être supprimé. *Check* : l'exigence de chaque test supprimé
  nomme un test restant, ou est montrée retirée.
- R-OG-45.3 La suite complète SHALL être mesurée avant et après sur le même hôte, avec son
  nombre de tests et sa durée réelle, et les tests les plus lents nommés et raccourcis là où
  aucune couverture n'est perdue. La durée après SHALL être inférieure, et `--jobs N`
  (R-OG-26) SHALL toujours fonctionner. *Check* : la note donne les deux mesures.
- R-OG-45.4 L'implémentation des tests porte une erreur à corriger : dans le run
  `4ef8aa6dd3b6`, la suite complète lancée par le testeur a échoué sur 30 contrôles avec
  l'ancien code et 26 avec le nouveau, alors que le développeur en annonçait 5. Le
  constructeur SHALL trouver pourquoi le résultat change d'un lancement à l'autre et le
  corriger, dans les tests ou dans le code, pour que la suite complète passe sans échec ni
  erreur quel que soit celui qui la lance : développeur, testeur ou opérateur, sous WSL et
  sous Windows. Un test SHALL NOT dépendre de la date, du fuseau horaire, des variables
  d'environnement d'une session d'agent ni des outils installés sur l'hôte. *Check* : la note
  donne la cause et le même résultat vert pour chacun de ces lancements.

### 46. Une étape qui attend sans rien faire (R-OG-46)

Dans le run `4ef8aa6dd3b6`, l'agent de relecture a attendu plus de 25 minutes le rapport d'un
sous-agent testeur qui avait été interrompu. Aucun processus ne travaillait, et la console
affichait `still running` chaque minute.

- R-OG-46.1 La console SHALL distinguer le travail de l'attente : un tour sans nouvel
  enregistrement de l'agent ni de ses sous-agents et sans commande fille en cours pendant
  5 minutes (limite que l'opérateur peut changer) SHALL être terminé et l'étape relancée, la
  raison étant consignée et transmise à la tentative suivante. Une commande longue encore en
  cours est du travail et n'est pas terminée. *Check* : un agent bouchon qui attend sans fin
  est terminé à la limite et relancé ; un bouchon qui exécute une commande longue ne l'est pas.
  Amendé en v2.9.6 par R-OG-74.6 : les processus qui tournent déjà au début du tour ne comptent
  pas comme une commande fille en cours.
- R-OG-46.2 La ligne de battement et la page du run SHALL dire ce que fait l'étape et le temps
  écoulé depuis sa dernière activité, jamais seulement `still running`. *Check* : les deux
  affichent l'âge de la dernière activité.
- R-OG-46.3 Un sous-agent interrompu ou terminé sans rapport SHALL être signalé à l'agent qui
  l'attend, lequel le relance ou conclut sans lui en le disant. Un agent SHALL NOT dormir sur
  une minuterie à la place de ce rapport. *Check* : un sous-agent bouchon interrompu conduit à
  une relance ou à un manque consigné, pas à une attente.
- R-OG-46.4 Le comportement SHALL être couvert hors ligne, avec un plant qui retire la limite
  et fait rougir un contrôle. *Check* : le plant fait échouer la suite.

### 47. Centre de contrôle : une seule identité pour toute la console (R-OG-47)

L'opérateur demande en v2.9.0 un produit à l'identité reconnaissable, un centre de contrôle
croisé avec une instrumentation industrielle. La demande complète est
`docs/design/v2.9.0-master-prompt.md` ; cette section et les sections 48 à 50 sont ce que le run
implémente. L'interface SHALL être nettement plus cohérente que la tentative précédente de
v2.9.0, qui ajoutait une seconde couche de règles sur les règles existantes et n'est pas reprise.

- R-OG-47.1 Pour cette version, la direction de la demande remplace l'apparence de la référence
  R1 de `docs/design/brief.md` : fond graphite, surfaces ardoise sombre, un accent bleu
  électrique retenu, un ambre sourd pour ce qui demande attention, vert pour le succès, rouge
  pour l'échec, une linéale technique et une chasse fixe pour les identifiants, journaux et
  charges utiles, avec les polices de l'hôte. Le brief SHALL être mis à jour en ce sens. Avant
  le choix, le designer SHALL comparer trois directions (centre de contrôle, intelligence
  industrielle, réseau d'agents vivant) et les consigner dans la note de design. *Check* : la
  note porte les trois et le choix, et le brief nomme la nouvelle direction.
- R-OG-47.2 Il SHALL y avoir un seul système de design : les jetons et composants de `app.css`
  sont révisés sur place, chacun défini une fois, et aucune page ni couche ne les redéfinit. Les
  dix thèmes, les cinq largeurs et WCAG 2.2 AA restent (R-OG-18, R-OG-34, R-OG-38.5) ; la
  nouvelle identité est l'apparence par défaut, sombre et claire. *Check* : aucune propriété
  personnalisée n'est définie deux fois pour un thème, et les paires de contraste de chaque
  thème passent.
- R-OG-47.3 Une navigation persistante SHALL offrir Runs, Launch, Questions, Profiles,
  Providers et Ollama avec le nom du produit, l'environnement (projet et phase), une recherche
  sur ce que la console détient, la santé des agents, des fournisseurs et d'Ollama, et le nombre
  de questions en attente ; la page courante est sans ambiguïté. *Check* : chaque page la porte
  et s'y signale.
- R-OG-47.4 La refonte SHALL conserver les routes, données, contrôles, confirmations, la
  politique de sécurité du contenu et le poll existants, sans ressource, police ou script
  externe et sans framework JavaScript. Elle MAY ajouter des valeurs en lecture seule calculées
  depuis le store. Une capacité de la demande que la console n'a pas SHALL NOT être simulée :
  elle est montrée comme indisponible ou laissée de côté, et listée avec sa raison dans la note
  de tâche. Aucune valeur factice n'est présentée comme réelle. *Check* : le recensement des
  contrôles passe toujours et la note classe chaque capacité demandée comme présente, ajoutée ou
  absente.
- R-OG-47.5 Cartes, bordures et ombres SHALL ne servir qu'à séparer des idées ; aucun dégradé,
  halo, effet de verre ou animation sans signification, et le mouvement respecte
  `prefers-reduced-motion`. *Check* : le rapport du critique de R-OG-49 ne nomme aucun élément
  décoratif.

### 48. Les pages du centre de contrôle (R-OG-48)

- R-OG-48.1 La page Runs SHALL s'ouvrir sur l'état de tout l'environnement : runs actifs,
  terminés, en échec et en attente, la durée moyenne, et d'abord le run qui a besoin de
  l'opérateur ; puis les exécutions avec identifiant, demande, agent, modèle, état et durée,
  avec recherche et filtre par état. *Check* : sur un store semé, chaque chiffre égale celui du
  store.
- R-OG-48.2 La page Runs SHALL offrir une carte d'activité des agents que l'opérateur peut
  afficher ou masquer : un nœud par agent, modèle et fournisseur utilisé, des liens seulement
  pour les relations que le store consigne, l'état dit par un mot et une forme autant que par
  une couleur, les échecs visibles. Activer un nœud ouvre un panneau d'inspection avec ses runs,
  étapes, erreurs et le lien vers le transcript. La carte SHALL suivre le poll de R-OG-41, être
  utilisable au clavier et donner le même contenu en liste à 320 px. *Check* : un store modifié
  sous une page chargée modifie la carte en deux polls, et un plant qui trace un lien que le
  store ne consigne pas fait rougir un contrôle.
- R-OG-48.3 La page d'un run SHALL permettre d'inspecter sa chronologie, l'activité et les
  messages de l'agent, les erreurs, les identifiants et, là où le store ou le transcript les
  consigne, les nombres de tokens. Une valeur non consignée le dit. *Check* : chaque valeur du
  panneau est rattachée à sa source dans la note de tâche.
- R-OG-48.4 Launch SHALL se lire comme la configuration d'une mission : les quelques éléments
  qu'un premier run demande, les réglages avancés que la console prend en charge repliés, et un
  résumé de ce qui va s'exécuter avant le contrôle de lancement, qui reste visible à 1024 px.
  *Check* : le budget de parcours de R-OG-38.4 n'augmente pas.
- R-OG-48.5 Questions, Profiles, Providers et Ollama SHALL être redessinées dans le même langage
  sur ce qu'elles font aujourd'hui : les questions avec leur run, leur étape et leur agent à
  côté ; les profils avec recherche, filtre et une vue en sections ; les fournisseurs avec état,
  modèles et dernier contrôle, clés masquées ; Ollama avec l'état du serveur, les modèles, les
  tailles et les actions qu'il a, l'inférence locale distincte du nuage. *Check* : toute valeur
  montrée avant cette version l'est encore.

### 49. Critique de design indépendante et assurance qualité (R-OG-49)

- R-OG-49.1 Trois rôles distincts SHALL porter le travail : le designer et le développeur qui
  construisent, un critique de design dans un contexte neuf qui ne voit que les PNG rendus et la
  direction visée, jamais le code ni les échanges antérieurs, et le testeur comme assurance
  qualité (R-OG-42.1). Aucun rôle n'approuve son propre travail. *Check* : la note de design
  nomme les trois et cite le brief du critique.
- R-OG-49.2 Il SHALL y avoir au moins deux tours : capture, critique (note sur 10 sur
  l'identité, la composition, la typographie, la hiérarchie, l'espacement, la clarté, la
  cohérence, l'utilisabilité, la crédibilité technique et les signes d'un design généré
  générique ; les cinq pires faiblesses et leurs corrections), correction, nouvelle capture,
  comparaison. La cible est 9 sur 10 ; après trois tours le run consigne la note et ce qui reste
  et poursuit. *Check* : la note porte chaque tour avec ses PNG, sa note et ses cinq faiblesses.
- R-OG-49.3 La refonte SHALL être couverte hors ligne : les tests existants de pages, contrôles,
  parcours, hygiène et contraste restent verts ou sont modifiés avec la raison consignée, et de
  nouveaux tests couvrent la carte, le filtre et le panneau d'inspection. *Check* : la suite
  complète passe.

### 50. Reprise automatique après une limite d'usage (R-OG-50)

Le 2026-12-13, un run de v2.8.0 a rencontré « You've hit your 5-hour limit · resets 1am
(Europe/Brussels) », s'est arrêté comme le demande R-OG-37.1, et personne ne l'a repris à 1 h.
Cette section amende R-OG-37.1.

- R-OG-50.1 Quand une étape signale une limite d'usage avec une heure de remise à zéro, la
  console SHALL attendre cette heure et relancer l'étape d'elle-même, sans dépenser de retry de
  `--max-retries`. Elle SHALL afficher l'heure de reprise et garder son heartbeat pendant
  l'attente. *Check* : avec une horloge factice et un agent bouchon, l'étape repart après la
  remise à zéro et pas avant, et le run se termine.
- R-OG-50.2 Elle SHALL lire les formes de remise à zéro que donnent les agents :
  `resets 1am (Europe/Brussels)`, `resets Dec 14, 1am (Europe/Brussels)` et une erreur
  `usage_limit` portant `resetAt` en ISO 8601 (`out of ... allowance`). Un fuseau nommé que
  l'hôte ne sait pas résoudre retombe sur l'heure locale de l'hôte, et la console le dit. Une
  limite sans heure lisible arrête le run comme le décrit R-OG-37.1. *Check* : une fixture
  synthétique par forme, à travers minuit et un changement d'année.
- R-OG-50.3 Une remise à zéro au-delà d'une borne SHALL arrêter le run et nommer l'heure au lieu
  d'attendre. La borne est de 24 heures par défaut, réglée par `--max-limit-wait` (secondes ; 0
  n'attend jamais). *Check* : une remise à zéro dans trois semaines arrête le run aussitôt.
- R-OG-50.4 L'état d'attente et l'heure de reprise SHALL être montrés par `status` et sur la
  page du run, et une demande d'arrêt met fin à l'attente. R-OG-37.2 reste : l'avis n'écrase
  jamais le plan. *Check* : les deux montrent l'heure, et un arrêt pendant l'attente rend la main
  sans relancer l'étape.
- R-OG-50.5 Le comportement SHALL être couvert hors ligne, avec un plant qui relance avant la
  remise à zéro et un qui ne reprend jamais, chacun faisant rougir un contrôle. *Check* : les
  deux plants font échouer la suite.

### 51. Le choix du thème en haut (R-OG-51)

L'opérateur, devant la v2.9.0, trouve le choix du thème au pied de chaque page.

- R-OG-51.1 Le choix du thème SHALL être dans l'en-tête de chaque page, visible sans défiler à
  320, 768, 1024, 1440 et 2560 px CSS, et plus dans le pied. *Check* : sur chaque page le choix
  précède le contenu principal, et un plant qui le remet au pied fait rougir un contrôle.
- R-OG-51.2 Les budgets de R-OG-38.4 MAY monter du seul contrôle que ce déplacement ajoute avant
  chaque action principale, pas plus, la raison consignée. *Check* :
  `tests/test_web_journeys.py` passe avec les nouveaux chiffres.

### 52. Des barres d'usage pour chaque fournisseur, rafraîchies (R-OG-52)

Mesuré le 2026-12-14 sur la console servie depuis WSL : seul Claude Code dessine des barres.
`agy` imprime `Gemini Models<TAB>Weekly Limit Remaining<TAB>100%<TAB>2026-12-21T15:25:09Z`,
montré en texte brut. `codex` n'est jamais lu alors que `codex app-server` répond à
`account/rateLimits/read` (`usedPercent`, `windowDurationMins`, `resetsAt`) sans appel de modèle.
Vibe donne une allocation mensuelle (`usage_percentage`, `reset_at`) par `account/read` de
`vibe-app-server`, qui demande d'abord une session. La page Providers n'a pas d'Auto-refresh.
Cette section amende R-OG-39.

- R-OG-52.1 Antigravity SHALL être lu par `agy -p "/usage"` : chaque ligne devient une fenêtre
  avec `100 - restant` comme pourcentage utilisé, son libellé et sa remise à zéro. *Check* : la
  ligne mesurée dessine une barre à 0 pour cent avec sa remise à zéro, et une ligne à 25 pour
  cent restants en dessine 75.
- R-OG-52.2 Codex SHALL être lu par `account/rateLimits/read` de `codex app-server`, une fenêtre
  par limite donnée, libellée par sa durée. *Check* : un bouchon répondant `usedPercent` 100 et
  `windowDurationMins` 43200 dessine une barre pleine libellée pour le mois, avec sa remise à
  zéro.
- R-OG-52.3 Vibe SHALL être lu depuis le `/usage` de son propre CLI d'abord, dans la forme non
  interactive mesurée, puis depuis l'allocation que rapporte le `account/read` de son serveur
  d'application, repli dans la source. Mesuré sur la 3.2.9 : `vibe /usage` sans terminal répond
  « Interactive mode needs a terminal » et n'imprime aucune utilisation, et `vibe -p "/usage"`
  n'est jamais utilisé parce que le mot serait lu comme une invite et dépenserait un appel de
  modèle ; la sonde CLI exécute donc le mot `/usage` sans stdin et le serveur d'application
  reste la source qui rapporte l'allocation. Aucune lecture d'aucun fournisseur n'appelle un
  modèle ni ne dépense d'allocation : là où Vibe ne peut pas être lu ainsi, sa carte dit pourquoi.
  Le run consigne la forme mesurée. *Check* : une fixture synthétique dans la forme mesurée, et
  un test à bouchon qui assert l'argv exact avec `stdin=DEVNULL`.
- R-OG-52.4 Partout où la console montre un pourcentage d'usage (Providers et Launch), elle SHALL
  dessiner une barre avec le pourcentage et la remise à zéro en texte. Un fournisseur sans usage
  lisible garde R-OG-36.5 : sa raison, pas de barre. *Check* : aucun pourcentage d'usage n'est
  servi sans sa barre.
- R-OG-52.5 La page Providers SHALL porter le contrôle Auto-refresh de R-OG-6.1. Pressé, il
  relit, depuis les sources qu'un chargement peut utiliser (R-OG-17.1) et pas plus souvent que
  toutes les 30 secondes, et met à jour barres, remise à zéro et heure de lecture sans
  rechargement. *Check* : un bouchon dont le pourcentage change est montré sous une page chargée,
  et relâché il ne l'est pas.
- R-OG-52.6 Une carte SHALL montrer ses barres d'abord. Les autres lignes qu'imprime un CLI sont
  repliées, et les heures sont écrites comme les autres heures de la console, jamais en ISO brut.
  *Check* : la carte servie porte les avis dans un bloc replié après ses barres.

### 53. Une seule console par port, et une page qui correspond à son serveur (R-OG-53)

Le 2026-12-14, une console lancée la veille depuis Windows écoutait toujours sur
`127.0.0.1:8765` à côté de celle que l'opérateur avait lancée depuis WSL. Le navigateur
atteignait l'ancienne : « Read usage » désactivé (`this host has no AF_UNIX`), une lecture
enregistrée vieille d'un jour, et `{{ENV}} {{HEALTH}} {{FINDER}}` dans l'en-tête, l'ancien code
remplissant le nouveau gabarit lu sur disque.

- R-OG-53.1 `web` SHALL refuser de démarrer quand quelque chose répond déjà sur son port, y
  compris une console atteinte par la redirection de boucle locale de WSL, et SHALL nommer le
  port et dire d'arrêter l'autre ou d'en choisir un autre. *Check* : avec un écouteur sur le
  port, la commande sort avec un code non nul et cette phrase.
- R-OG-53.2 Une console en marche SHALL NOT mêler son code à un gabarit ou une ressource plus
  récents : elle sert ceux avec lesquels elle a démarré, ou dit qu'il faut la redémarrer. Aucune
  page servie ne contient d'emplacement non remplacé. *Check* : un gabarit modifié sous un
  serveur en marche ne sert aucun `{{`.
- R-OG-53.3 Sur un hôte sans AF_UNIX, la raison de désactivation SHALL dire quoi faire : lancer la
  console depuis WSL. *Check* : la phrase servie nomme WSL.
- R-OG-53.4 Le comportement des sections 51 à 53 SHALL être couvert hors ligne. Les tests qui
  figent le balisage ou le comportement antérieur MAY être modifiés, chacun avec sa raison dans
  la note de tâche ; une correction n'est pas abandonnée parce qu'un test fige le défaut.
  *Check* : la suite complète passe.

### 54. La page Runs montre des runs (R-OG-54)

L'opérateur retire les questions de la page Runs. Le 2026-12-14, cette page listait neuf
questions et pas un seul run.

- R-OG-54.1 La page Runs et la page d'un run SHALL NOT lister les questions ni leurs choix. Un
  run qui attend montre une ligne avec le nombre de ses questions ouvertes et un lien vers elles
  sur la page Questions. *Check* : sur un store avec des questions ouvertes, aucune des deux
  pages ne contient le texte d'une question.
- R-OG-54.2 La page Runs SHALL montrer les runs eux-mêmes en haut de page : ceux en cours ou en
  attente d'abord, puis en échec, puis terminés, les plus récents en premier dans chaque groupe,
  chacun avec son état, sa demande en quelques mots et son identifiant, son étape courante ou
  dernière et son agent, ce qui le bloque, son heure et sa durée. *Check* : les runs semés sont
  servis dans cet ordre avec ces valeurs.
- R-OG-54.3 Chaque chiffre d'état de la vue d'ensemble SHALL filtrer la liste, et les durées
  s'écrivent en heures, minutes et secondes, jamais en nombre brut de secondes. La page
  s'intitule `Runs`. *Check* : activer `Failed` ne laisse que les runs en échec, et 16959
  secondes se lisent `4 h 42 min`.

### 55. La page Questions garde ce qui reste ouvert (R-OG-55)

- R-OG-55.1 La page Questions SHALL lister les seules questions ouvertes. Une question répondue
  ou retirée n'y est plus montrée ni comptée ; sa trace reste dans le store et dans les documents
  qui l'ont reprise (spécification, décisions du run, notes de tâche). *Check* : répondre à une
  question la retire de la page et diminue le compte d'une unité, et sa trace demeure.
- R-OG-55.2 Les questions SHALL être groupées sous leur run, chacune numérotée une seule fois :
  un `Q1` déjà dans le texte n'est pas écrit deux fois. *Check* : aucune question servie ne
  commence par `Q1 Q1`.

### 56. Répondre depuis la page, puis lancer le run de correction (R-OG-56)

Cette section amende la règle selon laquelle rien n'est répondu depuis la page Questions.

- R-OG-56.1 L'opérateur SHALL répondre à une question sur la page en choisissant l'un de ses
  choix ou en écrivant un texte, à autant de questions qu'il le souhaite ; les autres restent
  ouvertes. Une réponse est enregistrée avec son heure et `operator`, passe par le service
  d'écriture côté hôte avec les confirmations et le masquage des secrets des autres écritures, et
  peut être modifiée ou retirée tant qu'elle n'est pas lancée. *Check* : sur trois questions,
  deux réponses en laissent une ouverte et deux réponses en attente.
- R-OG-56.2 Chaque réponse SHALL être ajoutée à la prochaine spécification de correction, que la
  page montre : pour chacune, le run, la question, le choix et le texte. Répondre n'écrit aucun
  fichier dans le checkout, et ne bloque donc jamais un run ni une livraison. *Check* : le
  checkout reste propre après une réponse.
- R-OG-56.3 Avec au moins une réponse en attente, la page SHALL offrir un bouton
  `Launch bug-fix run`. Il écrit ces réponses dans un nouveau fichier
  `spec/bugfix/<date>-<id>.md`, le committe sur la branche de tâche du nouveau run, jamais
  directement sur la branche par défaut, et démarre le run par le lancement existant. Une réponse
  lancée une fois ne l'est plus. Le bouton dit pourquoi quand le lancement est refusé (autre run
  sur le checkout, modifications non committées), et les réponses restent en attente. *Check* :
  une activation crée un seul run dont la spécification contient exactement les réponses en
  attente, et un lancement refusé les conserve.

### 57. Marquer un run en échec (R-OG-57)

Un run que personne ne finira reste `waiting` pour toujours et retient l'attention de
l'opérateur.

- R-OG-57.1 L'opérateur SHALL marquer un run en échec depuis la page Runs, sa propre page et la
  ligne de commande (`fail RUN_ID`), après une confirmation qui nomme le run. *Check* : chacun
  des trois marque le run.
- R-OG-57.2 Un run marqué en échec SHALL être compté et montré en échec, jamais en attente ni en
  cours, et ses questions ouvertes sont retirées. Un run dont une tentative est vivante est
  refusé, avec la demande de l'arrêter d'abord. `retry` reste possible. *Check* : après le
  marquage, le compte en attente et les questions ouvertes n'incluent plus ce run.

### 58. La revue des pages Runs et Providers (R-OG-58)

L'opérateur a demandé à Gemini de relire les pages ; le rapport est
`docs/design/v2.9.2-gemini-review.md` (Runs 3/10, Runs sur téléphone 2/10, Providers 4/10). Les
points ci-dessous sont retenus ; les autres ne sont pas demandés.

- R-OG-58.1 L'en-tête SHALL tenir sur une ligne de 1024 à 1439 px et sur deux à partir de 1440 px
  (R-OG-58.6), le choix du thème compact à l'intérieur (R-OG-51), et à 390 px ne pas dépasser un tiers du premier écran. *Check* : les
  rendus aux deux largeurs.
- R-OG-58.6 L'aspect de l'en-tête est verrouillé tel que livré sur `main` à `b247c35`, et aucune
  version SHALL ne le change sans une demande de l'opérateur qui nomme l'en-tête. De 1024 à 1439 px
  une ligne : marque, recherche, thème, vues. À partir de 1440 px deux lignes : marque,
  environnement, santé, recherche et thème, puis les vues. À 390 px les vues passent à la ligne
  sous les champs. À aucune largeur un mot n'est coupé, un texte tronqué ou un élément dessiné sur
  un autre, et l'environnement reste une seule ligne `project X · phase Y`. Le seul lien ajouté est `Map` (R-OG-63.3), en dernier sur la ligne des vues ; pour garder une ligne dès
  1024 px, l'espacement entre les éléments peut diminuer, jamais les mots. *Check* : les rendus à 390, 1024, 1280, 1440, 1707 et 2560 px sont comme avant la
  version, et un test automatique échoue quand la ligne d'environnement devient un conteneur flex
  ou qu'un autre lien d'en-tête que `Map` est ajouté.
- R-OG-58.2 Une fenêtre d'usage à 95 pour cent ou plus SHALL être dessinée dans la couleur
  d'échec et dire `exhausted` ou `almost exhausted` en mots, à 80 pour cent ou plus dans la
  couleur d'attention. *Check* : des barres à 50, 80 et 100 pour cent diffèrent par le mot et la
  couleur.
- R-OG-58.3 Un fournisseur non installé SHALL montrer sa commande d'installation et aucun
  contrôle `Use this provider`, d'authentification ou de clé ; le fournisseur utilisé est marqué
  comme tel. *Check* : une carte non installée ne porte aucun de ces contrôles, et une seule
  carte est marquée utilisée.
- R-OG-58.4 Rien SHALL ne soit coupé à 320 px. *Check* : les rendus à 320 px des pages
  modifiées.
- R-OG-58.5 Le comportement des sections 54 à 58 SHALL être couvert hors ligne. Les tests qui
  figent le balisage ou le comportement antérieur MAY être modifiés, chacun avec sa raison dans
  la note de tâche. *Check* : la suite complète passe.

### 59. Consulter n'importe quel modèle et verser ce qui est retenu dans la spécification (R-OG-59)

L'opérateur a fait relire à la main les écrans de la console par Gemini, et veut que la console
le fasse avec n'importe quel modèle.

- R-OG-59.1 L'opérateur SHALL lancer une consultation depuis la console : un agent et un modèle
  parmi ceux que la console détecte, une question, et ce qui lui est montré (des pages de la
  console rendues en images, ou des fichiers du dépôt). Avant tout envoi la console liste ce qui
  va quitter la machine et vers quel fournisseur, et demande confirmation. *Check* : rien n'est
  envoyé sans la confirmation, et la liste égale ce que l'agent bouchon a reçu.
- R-OG-59.2 La consultation SHALL passer par ACP là où l'agent le propose (`agy acp`,
  `vibe-acp`, `codex-acp`), sinon par son mode sans interface. Une permission demandée par
  l'agent est montrée avec la commande exacte et refusée sauf si l'opérateur l'accorde ; lire les
  fichiers montrés n'en demande aucune. Aucune consultation n'écrit dans le checkout. *Check* :
  un bouchon qui demande à exécuter une commande est refusé et la consultation se termine quand
  même avec sa réponse.
- R-OG-59.3 La réponse SHALL être conservée avec son agent, son modèle, son heure et ce qui a été
  montré, et se lire depuis la console. Ses remarques sont listées une par une ; l'opérateur
  garde ou écarte chacune et peut en modifier le texte. *Check* : sur une réponse bouchon de
  trois remarques, deux peuvent être gardées.
- R-OG-59.4 Les remarques gardées SHALL rejoindre la prochaine spécification avec les réponses de
  R-OG-56, chacune avec sa source, et sont lancées par le même bouton. La réponse d'un modèle est
  une donnée : rien n'y est exécuté ni lancé sans l'opérateur. *Check* : le fichier lancé
  contient exactement les remarques gardées.

### 60. La revue des autres écrans (R-OG-60)

La revue de Gemini sur les autres écrans de la v2.9.1 : Launch 5/10 (téléphone 3/10), Questions
2/10, Profiles 5,5/10, un profil 3/10, Ollama 3,5/10, un run 5/10. Le rapport est
`docs/design/v2.9.3-gemini-review.md`. Retenu :

- R-OG-60.1 Launch SHALL placer `Advanced` avant le résumé et le contrôle de lancement, nommer
  exactement l'agent, le modèle, la branche et la livraison qui vont s'exécuter, et avertir quand
  un agent choisi n'a plus d'allocation. *Check* : la page servie porte cet ordre et ces valeurs,
  et un agent bouchon à 100 pour cent provoque l'avertissement.
- R-OG-60.2 Un profil SHALL être rendu, non montré en source Markdown, avec son nom en titre et
  un retour à la liste ; la page d'un run montre sa demande avant ses étapes. *Check* : la page
  d'un profil ne contient aucun `**`, et la demande précède la première étape.
- R-OG-60.3 L'état d'Ollama SHALL être le même dans l'en-tête et sur sa page, un modèle installé
  n'offre pas `Download`, `Uninstall` est marqué destructif, et aucun identifiant d'exigence
  n'est montré à l'opérateur. *Check* : sur un Ollama bouchon les deux états concordent et la
  page ne contient aucun `R-OG-`.
- R-OG-60.4 Sur téléphone les onglets SHALL tenir sur une seule ligne défilante, et la recherche
  de runs n'apparaît que sur la page Runs. *Check* : rendus à 390 px, et le champ absent des
  autres pages.

### 61. Antigravity (`agy`) comme agent de la console (R-OG-61)

Mesuré le 2026-12-14 : `agy acp` (1.5.30) répond à `initialize` avec les images et le contexte
embarqué dans ses capacités de prompt, ouvre une session avec le compte déjà connecté, liste ses
modèles et offre les modes `default`, `accept-edits`, `auto` et `plan`.

- R-OG-61.1 `agy` SHALL être un type d'agent à côté de `vibe`, `codex` et `claude`, piloté en ACP
  par `agy acp` : pour un run, une étape, un rôle, la ligne de commande (`create agy`) et la page
  Launch. *Check* : un serveur ACP bouchon exécute les étapes d'un run de type `agy`.
- R-OG-61.2 Ses modèles et niveaux de réflexion SHALL être lus depuis la session, jamais écrits
  dans le code, et le modèle servi par la session est consigné sur la tentative (R-OG-40).
  *Check* : le catalogue contient les modèles que le bouchon liste.
- R-OG-61.3 Les étapes en lecture seule SHALL utiliser le mode `plan`, et une demande de
  permission reçoit la réponse selon les règles que la console applique déjà à ses autres agents
  ACP ; l'approbation `auto` des commandes n'est jamais le défaut. Un store antérieur à ce type
  est migré sans perte. *Check* : une commande demandée dans une étape en lecture seule est
  refusée ; un ancien store s'ouvre et garde ses runs.
- R-OG-61.4 Une connexion absente ou un quota épuisé SHALL être signalés comme tels, et la limite
  d'usage suit R-OG-50. *Check* : une fixture synthétique pour chacun.
- R-OG-61.5 `agy` SHALL apparaître dans `Usage of the agents` sur la page Launch à côté des
  autres agents, avec une barre par fenêtre de sa lecture (R-OG-52.1), sa remise à zéro et les
  avertissements de R-OG-58.2. *Check* : avec une lecture bouchon, la page Launch servie montre la
  barre de `agy`.

### 62. Launch montre ce qui va s'exécuter par défaut (R-OG-62)

Sur la page Launch, l'opérateur ne voit pas les valeurs par défaut : le résumé dit
`6 choices set`, et `Apply to all five steps` laisse tous les sélecteurs par étape en place.
Cette section amende R-OG-20 et R-OG-60.1.

- R-OG-62.1 L'agent et le modèle du run SHALL être choisis une seule fois, dans la partie
  principale du formulaire, avant `Advanced`, déjà remplis avec la valeur par défaut et la
  nommant, par exemple `claude · sonnet (default)`. Tout autre champ ayant une valeur par défaut
  la montre (fichier de spécification, phase, développeurs en parallèle, livraison, branche que
  la console déduirait). *Check* : la page servie nomme chaque valeur par défaut sans ouvrir
  `Advanced`.
- R-OG-62.2 Toutes les étapes utilisent ce couple par défaut et aucun sélecteur par étape n'est
  montré : il y a un seul choix. Décocher `Same model for all steps` fait apparaître les
  sélecteurs par étape, chacun montrant la valeur dont il part ; le recocher les masque et
  abandonne leurs valeurs. *Check* : coché, le formulaire porte un seul sélecteur d'agent et de
  modèle et le lancement donne ce couple à chaque étape.
- R-OG-62.3 `What will run` SHALL nommer l'agent et le modèle de chaque étape, regroupés quand
  ils sont identiques (`all five steps: claude · sonnet`), et jamais un nombre de choix ni
  `the defaults of each step`. Un modèle que l'agent choisit lui-même est dit tel, avec le nom de
  l'agent. *Check* : pour un lancement par défaut et pour un autre avec une étape modifiée, le
  résumé nomme les couples que le run enregistre.
- R-OG-62.4 La page SHALL porter son titre `Launch a run` une seule fois. *Check* : la page
  servie contient un seul titre de ce texte.

### 63. Qui parle à qui, et dans quelle phase : une carte en 2D puis en 3D (R-OG-63)

L'opérateur veut voir le flux de consultation et de décision entre les agents. Ce qui est dit
n'est pas demandé : qui parle à qui, dans quelle phase. Le flux est déjà décrit dans le Markdown
du dépôt (`AGENTS.md` « Team workflow », `docs/team-workflow.md`, les profils d'`agents/`) ; la
carte est dessinée à partir de cette description, non des transcripts.

- R-OG-63.1 Le flux SHALL être déclaré une seule fois, en table dans `docs/team-workflow.md` :
  phase, de, vers, et le type de lien (consulte, assigne, répond, approuve, renvoie). Les phases
  sont la boucle de clarification, le cadrage, puis les étapes de la console et la livraison ; les
  extrémités d'un lien sont les rôles d'`agents/`, le fil principal et l'opérateur. La table dit
  ce que dit le texte actuel d'`AGENTS.md` et des profils, et n'ajoute aucune règle. *Check* :
  chaque rôle nommé est un profil ou l'un des deux, chaque rôle d'`agents/` apparaît, et un plant
  nommant un rôle inconnu fait rougir un contrôle.
- R-OG-63.2 La console SHALL lire la carte depuis cette table, jamais depuis une liste écrite
  dans le code, et SHALL dire que c'est le flux déclaré, non un relevé de qui a parlé pendant un
  run. *Check* : une ligne ajoutée à la table apparaît sur la carte.
- R-OG-63.3 Une carte 2D SHALL montrer les phases de gauche à droite et les rôles de haut en bas,
  le type de chaque lien par un mot ou une forme autant que par une couleur, et se filtrer par
  phase et par rôle. C'est une page de la navigation, avec un lien `Map` sur la ligne de `Runs`, `Launch`, `Questions`, `Profiles`,
  `Providers` et `Ollama` (R-OG-58.6), et sur la page d'un run la phase courante de
  ce run est marquée. Le même contenu SHALL être donné en liste, utilisée à 390 px et au clavier.
  *Check* : la liste porte une ligne par ligne de la table.
- R-OG-63.4 Une vue 3D des mêmes données SHALL ensuite être offerte à côté de la 2D, qui reste la
  vue par défaut : le temps, le rôle et, là où le run le consigne, le modèle en profondeur ;
  tourner, zoomer, revenir de face, et un nœud ouvre ce que la carte 2D en dit. Elle est dessinée
  sans bibliothèque externe (R-OG-47.4), reste immobile avec `prefers-reduced-motion`, et n'est
  livrée qu'après que la carte 2D passe ses contrôles. *Check* : la 2D et la 3D portent les mêmes
  nœuds et liens.
  Amendé en v2.9.6 par R-OG-76 : la vue 3D est aussi offerte sous 640 px, sur demande, et la 2D
  reste la vue par défaut.

### 64. Qui a réellement parlé à qui pendant un run (R-OG-64)

L'opérateur veut le flux déclaré de la section 63 et aussi ce qui s'est passé. Mesuré le
2026-12-14 sur les 60 derniers transcripts capturés : 36 appels de délégation, chacun nommant le
rôle visé (developer, tester, itso, ux_analyst et d'autres). Cette section amende R-OG-63.2.

- R-OG-64.1 Pendant qu'une étape tourne, la console SHALL enregistrer chaque délégation que
  l'agent rapporte : le run, la phase, qui a délégué, le rôle visé, l'heure et s'il a répondu,
  échoué ou n'a jamais répondu. Ce qui a été dit n'y est pas enregistré. Un rôle que la console
  ne sait pas reconnaître est enregistré `unidentified`. *Check* : un flux bouchon avec deux
  délégations donne deux enregistrements et aucun de leurs textes.
- R-OG-64.2 Les cartes 2D et 3D SHALL montrer, pour un run choisi et sur la page de ce run, les
  liens relevés par-dessus les liens déclarés, en distinguant par un mot et une forme : déclaré
  et utilisé, déclaré et non utilisé, utilisé et non déclaré. Sans run choisi la carte est le flux
  déclaré et le dit. *Check* : un run semé portant un lien de chaque sorte montre les trois.
- R-OG-64.3 Un run antérieur à cette section SHALL être rempli depuis ses transcripts là où ils
  sont encore présents, marqué `read from the transcript`. Là où ils ne le sont pas, ou quand un
  agent ne rapporte aucune délégation, la carte dit lequel des deux ; une carte vide ne vaut
  jamais `personne n'a été consulté`. *Check* : les trois cas montrent trois phrases
  différentes.
- R-OG-64.4 Le comportement SHALL être couvert hors ligne, avec un plant qui trace un lien
  qu'aucun enregistrement ni aucune déclaration ne porte, et fait rougir un contrôle. *Check* :
  le plant fait échouer la suite.
- R-OG-64.5 Quand le run choisi ne rapporte aucune délégation (agent qui ne les rapporte pas, ou ni
  enregistrement ni transcript), un lien déclaré DOIT se lire `declared, not reported for this run`,
  avec sa propre forme et sans estompage, et NE DOIT PAS se lire `declared, not used`. *Check* : un
  run factice sans rapport n'a aucun lien `unused` ; un run avec enregistrements garde les trois
  marquages.
  Amendé en v2.9.12 par R-OG-100 : pour un run dont le type d'agent est dans `REPORTING_KINDS`
  (R-OG-100.1), `declared, not reported for this run` SHALL être lu seulement quand aucun
  enregistrement de délégation n'a été récupéré, en direct (R-OG-64.6) ou depuis le transcript
  (R-OG-64.8) ; un type rapporteur n'a jamais la lecture « does not report delegations » du cas 5
  de R-OG-77.2.
- R-OG-64.6 Pendant qu'une étape vibe tourne, la console SHALL enregistrer chaque délégation depuis
  les notifications ACP `session/update` `tool_call` et `tool_call_update` de l'outil `task`, une
  `session/request_permission` portant le même `toolCallId` servant de démarrage de repli : le
  run, la phase, qui a délégué, le rôle visé, l'heure et l'issue, où un statut `completed` se lit
  répondu, un statut `failed` échoué, un refus de permission échoué, et un appel encore ouvert à la
  fin de l'étape jamais répondu. Aucun prompt, `rawInput` ni texte de résultat NE SHALL être
  enregistré (R-OG-100.4). *Check* : une session ACP bouchon émettant un appel répondu, un appel
  échoué et un appel ouvert donne trois enregistrements avec les issues correspondantes et aucun de
  leurs textes.
  Une délégation vibe est un appel `agents.spawn` (`_meta.tool_name`, `kind` `think`,
  `rawInput.agent` `generic`), lu comme un appel `task`, en direct comme en rattrapage. Son rôle est
  le plus long identifiant de rôle formé de mots entiers du titre `Starting <nom>` (`-` lu `_`),
  sinon le premier `agents/<id>.md` que nomme la tâche, sinon un assistant. Son statut `completed`
  dit que le sous-agent a été lancé, ce que l'enregistrement lit comme répondu. *Check* : un appel
  titré `Starting review-team-lead` enregistre `team_lead`.
- R-OG-64.7 Le traqueur de délégations SHALL être branché pour chaque type d'agent de
  `REPORTING_KINDS` (R-OG-100.1), pas seulement pour `claude` : chaque site de branchement SHALL lire
  l'ensemble déclaré unique, afin que le traqueur et le drapeau `reported` de R-OG-70.5 ne
  désaccordent jamais. *Check* : un run vibe ensemencé enregistre ses délégations exactement comme un
  run claude ensemencé.
- R-OG-64.8 Un run antérieur à l'enregistrement vibe en direct SHALL être reconstitué depuis ses
  lignes de transcript de forme ACP (`dir` `in` pour les appels d'outil plus `dir` `out` pour les
  résultats de permission), en émettant des enregistrements avec `source='transcript'`, de façon
  idempotente et indexée sur le `toolCallId` ACP (R-OG-100.8), en sautant les lignes illisibles
  (R-OG-100.6). *Check* : un transcript vibe ensemencé produit les mêmes enregistrements que le chemin
  en direct, et une seconde lecture n'en ajoute aucun.

### 65. Trier les runs par colonne (R-OG-65)

Cette section amende l'ordre de R-OG-54.2 : l'opérateur veut le run le plus récent en premier.

- R-OG-65.1 Les runs SHALL être listés par `Created`, le plus récent en premier, par défaut,
  quel que soit leur état. *Check* : des runs semés d'états mêlés sont servis dans cet ordre.
- R-OG-65.2 Chaque colonne qui porte une valeur (State, Run, Request, Step, Agent, Blocked by,
  Created, Duration) SHALL trier la liste quand on active son en-tête, en ordre croissant puis
  décroissant, au clavier aussi ; l'en-tête de la colonne triée dit le sens par un mot ou une
  forme. Created et Duration se trient sur leur valeur et non leur texte, State par urgence, et
  une ligne sans valeur vient en dernier. *Check* : une durée de `59 min 20 s` se range avant
  `1 h 5 min`.
- R-OG-65.3 Le tri choisi SHALL tenir à travers les filtres et l'Auto-refresh, un nouveau run y
  prenant sa place, et être offert à 390 px où il n'y a pas d'en-têtes de colonnes. *Check* : un
  run ajouté sous une page chargée et triée par Duration apparaît à sa place.

### 66. La version affichée dans la page web (R-OG-66)

L'opérateur veut voir quelle version la console exécute.

- R-OG-66.1 Chaque page de la console SHALL montrer dans son pied de page la version du code qui la
  sert, sous la forme `Version vX.Y.Z`, lue dans la première ligne du tableau des versions
  (R-OG-25) une seule fois, au démarrage, comme les fichiers de page (R-OG-53.2). L'en-tête n'est pas
  modifié (R-OG-58.6). *Check* : les pages servies montrent la version de la première ligne.
- R-OG-66.2 Quand la version ne peut pas être lue, le pied de page SHALL dire `Version unknown` et la
  console démarre quand même. *Check* : un jeu d'essai sans tableau des versions.

### 67. Un modèle par défaut pour le fournisseur choisi, et chaque modèle choisi dans une liste (R-OG-67)

Chaque champ de modèle de la console (la paire unique de Lancer, un sélecteur par étape, le
sélecteur de Consulter) est aujourd'hui un champ de texte libre à côté de son `<select>` d'agent :
rien n'empêche une faute de frappe ou un nom inventé d'atteindre un run. L'opérateur demande une
valeur par défaut qui suit le fournisseur, et un modèle toujours choisi dans une liste.

- R-OG-67.1 Chacun des sept fournisseurs (R-OG-12) SHALL avoir un modèle par défaut, déclaré une
  seule fois dans le code comme une table indexée par le fournisseur, jamais dupliquée par page.
  *Check* : les sept fournisseurs se résolvent chacun en exactement un modèle par défaut, lu dans
  cette table unique.
  Amendé en v2.9.6 par R-OG-78.5 : pour vibe, le modèle recommandé du catalogue passe avant la
  table.
- R-OG-67.2 Quand l'opérateur choisit un agent, son champ de modèle SHALL être rempli avec le
  modèle par défaut du fournisseur de cet agent, via la correspondance agent-fournisseur déjà
  utilisée pour les cartes d'usage (R-OG-17). Ceci s'applique à la paire unique de Lancer, à
  chaque sélecteur par étape, et au sélecteur de Consulter de la même façon. *Check* : choisir
  chacun des quatre types d'agent remplit le champ de modèle avec le défaut de son fournisseur,
  sur les trois sélecteurs.
- R-OG-67.3 Chaque champ de modèle SHALL offrir seulement les modèles que la console peut nommer
  pour cet agent : le catalogue mesuré quand il a été lu (R-OG-20.5), ainsi que le modèle par
  défaut du fournisseur, de sorte que le champ n'est jamais vide quand rien n'a été mesuré. Une
  valeur absente de cette liste SHALL être refusée à la soumission, jamais silencieusement
  remplacée par la valeur par défaut ni ramenée au nom connu le plus proche. *Check* : une valeur
  soumise absente de la liste est refusée et le run ne démarre pas ; le modèle par défaut du
  fournisseur est toujours un choix valide même sans catalogue mesuré.
  Amendé en v2.9.6 par R-OG-80 : une valeur hors liste n'est refusée qu'après l'actualisation de
  R-OG-80.1, et une actualisation impossible ne refuse pas (R-OG-80.3).
- R-OG-67.4 Le refus de R-OG-67.3 SHALL nommer le champ et la valeur qu'il a refusée, et SHALL
  s'appliquer de la même façon à Lancer, aux sélecteurs par étape et à Consulter : une seule
  validation, pas trois. *Check* : les trois surfaces partagent un seul chemin de refus et une
  seule forme de message.
- R-OG-67.5 Un nom de modèle que la console stocke après avoir lu le catalogue d'un fournisseur
  SHALL être vérifié avec la même syntaxe déjà imposée à un choix tapé par l'opérateur (R-OG-20),
  avant d'être écrit, de sorte qu'une lecture de catalogue ne peut jamais introduire un nom qu'un
  choix tapé à la main n'aurait pas pu introduire. *Check* : une entrée de catalogue simulée
  portant un caractère interdit est rejetée avant d'être stockée.

### 68. L'analyse d'un run : qui a été sollicité (R-OG-68)

La page d'un run montre les paires de rôles déclarées (R-OG-40) mais pas qui a réellement délégué
à qui, dans ce run précis. L'opérateur veut lire cet enregistrement sur la page du run elle-même,
à côté des paires qu'elle montre déjà.

- R-OG-68.1 La page d'un run SHALL porter une section d'analyse, empilée sous le bloc des paires
  de rôles, avec un lien dans la page pour y sauter ; aucun contrôle à onglets n'est utilisé pour
  elle. *Check* : la page de run servie porte la section et le lien, dans cet ordre.
- R-OG-68.2 La section SHALL lister, pour ce run, chaque délégation enregistrée par R-OG-64.1 :
  la phase, qui a délégué, le rôle sollicité, l'heure de début, son issue et sa source. *Check* :
  un run ensemencé de trois délégations montre trois lignes avec ces cinq champs.
- R-OG-68.3 Un run sans délégation enregistrée mais aux transcriptions lisibles SHALL montrer les
  lignes reconstruites à partir d'elles, marquées `read from the transcript` (R-OG-64.3), avec sa
  propre phrase, distincte de R-OG-68.4 et R-OG-68.5. *Check* : un run reconstruit seulement depuis
  la transcription montre cette phrase et aucune autre des trois.
- R-OG-68.4 Un run sans délégation enregistrée et sans transcription lisible SHALL montrer une
  phrase disant qu'aucune source n'existe pour ce run, distincte de R-OG-68.3 et R-OG-68.5; elle
  SHALL NOT être confondue avec la règle de R-OG-64.3 selon laquelle une carte vide ne vaut jamais
  "personne n'a été consulté". *Check* : un run sans aucune des deux sources montre cette phrase et
  aucune ligne.
- R-OG-68.5 Un run avec une source enregistrée mais zéro délégation (une étape qui n'a consulté
  personne) SHALL montrer une troisième phrase, disant que ce run a enregistré des délégations et
  qu'aucune n'a été faite, distincte de R-OG-68.3 et R-OG-68.4. *Check* : les trois phrases de
  R-OG-68.3, R-OG-68.4 et R-OG-68.5 sont des textes deux à deux distincts.
- R-OG-68.6 Dans l'analyse d'un run, la lecture `reported` SHALL être indexée sur
  `REPORTING_KINDS` (R-OG-100.1), et non sur `kind == "claude"` : un run vibe avec des
  enregistrements SHALL les montrer (R-OG-68.2), un run vibe avec un transcript lisible SHALL
  montrer les lignes du transcript (R-OG-68.3), et un run vibe sans l'un ni l'autre SHALL montrer
  R-OG-68.4 ou R-OG-68.5, jamais la phrase du cas 5 de R-OG-77.2. *Check* : un run vibe ensemencé
  prend chacune des trois phrases, et un run codex ensemencé garde la phrase du cas 5.

### 69. La vue 3D rejoue un run et le flux déclaré (R-OG-69)

Les cartes 2D et 3D de R-OG-63 et R-OG-64 dessinent une image statique du flux déclaré, du flux
enregistré, ou des deux ensemble. L'opérateur veut regarder un run se dérouler dans le temps sur
la vue 3D.

- R-OG-69.1 La vue 3D SHALL offrir un contrôle de lecture, à côté de ses contrôles existants de
  rotation/zoom/vue (R-OG-63.4), seulement là où un run est choisi (R-OG-64.2). *Check* : le
  contrôle est présent sur la carte 3D d'un run et absent de la carte 3D du flux déclaré seul.
- R-OG-69.2 La lecture SHALL se déplacer le long de l'axe de phase existant (la profondeur
  temporelle de R-OG-63.4), une phase à la fois, en avant ou en arrière, et SHALL aussi pouvoir
  être amenée directement à une phase choisie. *Check* : le contrôle expose la phase courante, la
  déplace d'un pas par activation, et un saut direct amène à la phase demandée.
  Amendé en v2.9.6 par R-OG-76.1 : l'axe des phases va de gauche à droite, et non en profondeur.
- R-OG-69.3 Un lien enregistré avant ou à la phase courante de la lecture SHALL être dessiné ; un
  lien enregistré après elle SHALL NOT être dessiné pour l'instant. *Check* : revenir à une phase
  antérieure cache un lien enregistré seulement à une phase plus tardive.
- R-OG-69.4 La superposition déclaré-contre-enregistré de R-OG-64.2 (déclaré et utilisé, déclaré
  et non utilisé, utilisé et non déclaré) SHALL rester lisible pendant toute la lecture : les trois
  sortes restent distinguées par mot et par forme à chaque phase montrée. *Check* : chaque phase
  d'un run ensemencé garde les trois marquages distincts.
- R-OG-69.5 La lecture SHALL offrir un contrôle lecture/pause qui avance d'une phase par intervalle
  fixe pendant la lecture. *Check* : démarrer la lecture avance la phase sans autre saisie ; la
  mettre en pause l'arrête.
- R-OG-69.6 La lecture SHALL respecter `prefers-reduced-motion` de la même façon que la vue 3D
  existante (R-OG-63.4) : le mouvement de caméra entre les phases est sauté, la vue va directement
  à la phase choisie. *Check* : avec la préférence activée, aucune image de caméra intermédiaire
  n'est dessinée entre deux phases.
- R-OG-69.7 La lecture SHALL s'appliquer seulement à la vue 3D : la carte et la liste 2D
  (R-OG-63.3) ne sont pas tenues de l'offrir, et la règle existante qui cache la vue 3D sous
  640 px (R-OG-63.4) n'est pas changée par cette section. *Check* : à 390 px la vue 3D et son
  contrôle de lecture restent cachés.
  Amendé en v2.9.6 par R-OG-76.6 : la règle qui cache la vue 3D sous 640 px est remplacée,
  ainsi que le contrôle ci-dessus. À 390 px la vue 3D et sa lecture sont offertes sur demande.
- R-OG-69.8 Le comportement de cette section SHALL être couvert hors-ligne, avec un run ensemencé
  d'au moins trois phases conduit à travers lecture, pause et un saut direct. *Check* : la suite
  couvre les trois actions sans navigateur réel.

### 70. Pourquoi un run a différé du flux déclaré (R-OG-70)

R-OG-64.2 marque un lien comme déclaré-et-utilisé, déclaré-et-non-utilisé, ou utilisé-et-non-déclaré,
mais ne dit rien du pourquoi. L'opérateur veut une lecture de cette différence, pas seulement son
marquage.

- R-OG-70.1 Chaque marquage de R-OG-64.2 SHALL se résoudre en une phrase parmi un ensemble fixe,
  expliquant la différence dans les termes propres à ce marquage (par exemple : le lien déclaré
  n'a pas été utilisé parce que l'étape à laquelle il appartient n'a pas tourné ; un lien
  utilisé-et-non-déclaré est survenu parce que l'agent a rapporté une délégation que le tableau du
  flux ne liste pas). *Check* : chaque sorte de marquage produite par un run ensemencé se résout en
  une phrase de l'ensemble fixe.
  Amendé en v2.9.6 par R-OG-77 : les phrases d'une omission sont celles de R-OG-77.2.
- R-OG-70.2 Un lien dont l'issue et la source enregistrées ne donnent à la console rien pour
  raisonner SHALL se résoudre en sa propre phrase énoncée, `no recorded reason`, jamais laissée
  vide et jamais confondue avec l'une des phrases de R-OG-70.1. *Check* : un lien ensemencé sans
  issue ni source exploitable montre cette phrase.
  Amendé en v2.9.6 par R-OG-77.2 : la phrase du cas 7 remplace `no recorded reason`.
- R-OG-70.3 Cette section SHALL n'ajouter aucun champ à l'enregistrement de délégation (R-OG-64.1)
  et aucune colonne à son stockage : chaque phrase est dérivée à la lecture depuis le marquage,
  l'issue et la source que l'enregistrement porte déjà. *Check* : les champs stockés de
  l'enregistrement de délégation restent inchangés par cette section.
  Amendé en v2.9.6 par R-OG-77 : aucune colonne n'est ajoutée, et la raison MAY aussi être lue
  dans les enregistrements du run, les transcripts et les fichiers de décisions et de plan du run.
- R-OG-70.4 La phrase de R-OG-70.1 ou de R-OG-70.2 SHALL être la même quelle que soit la carte qui
  la rend (2D, 3D, ou la section d'analyse de R-OG-68) : une seule fonction la dérive, pas une par
  renderer. *Check* : un seul lien ensemencé montre la phrase identique sur un rendu 2D et sur la
  section d'analyse.
- R-OG-70.5 Le drapeau `reported` qui pilote la cascade de phrases et le marquage `unreported` SHALL
  être indexé sur l'ensemble déclaré unique `REPORTING_KINDS` (R-OG-100.1), lu sur le site unique du
  drapeau, dans le même commit que le branchement du traqueur de R-OG-64.7 ; un type hors de
  l'ensemble SHALL garder le marquage `declared, not reported for this run` et le cas 5 de
  R-OG-77.2. *Check* : un run vibe avec enregistrements montre zéro ligne `unreported` ; un run
  codex les garde.

### 71. Choisir et ajouter un projet git cible depuis la page Lancer (R-OG-71)

Un run peut déjà cibler un autre projet git enregistré (R-OG-24), mais un projet s'ajoute au
registre en dehors de la console. L'opérateur veut en ajouter un depuis la page Lancer.

- R-OG-71.1 La page Lancer SHALL offrir un contrôle pour ajouter un projet git cible par son
  chemin local : la console répète le chemin qu'elle a résolu avant de l'ajouter, et le projet
  n'est ajouté qu'à une seconde confirmation explicite de cet écho. Un chemin donné sous forme
  d'URL ou toute autre forme `scheme://` SHALL être refusé avant résolution, en nommant le refus ;
  seul un chemin local est accepté. *Check* : un chemin local est répété puis ajouté seulement
  après confirmation ; une valeur `scheme://` est refusée avant que l'écho soit montré.
- R-OG-71.2 Deux ajouts soumis au même moment SHALL NOT corrompre ni perdre l'un ou l'autre : la
  lecture-modification-écriture du registre SHALL être sérialisée de sorte que chaque ajout soit
  lu, fusionné et sauvegardé à son tour. *Check* : deux ajouts quasi simultanés se retrouvent tous
  deux enregistrés, et le registre s'analyse comme bien formé après les deux.

### 72. La liste de modèles de Consulter, et Consulter dans le menu (R-OG-72)

Consulter (R-OG-59) choisit son modèle dans un champ de texte libre aujourd'hui, et le lien vers
Consulter ne vit que dans le texte du corps de la page Lancer. L'opérateur veut que le modèle de
Consulter suive la même liste que chaque autre sélecteur (R-OG-67), et un lien vers Consulter
offert depuis le menu de chaque page.

- R-OG-72.1 Le champ de modèle de Consulter SHALL suivre R-OG-67.2 et R-OG-67.3 exactement comme
  ceux de Lancer et des sélecteurs par étape : rempli avec le défaut de son fournisseur, limité au
  catalogue mesuré plus ce défaut, et refusé, jamais ramené au plus proche, hors de cette liste.
  *Check* : le sélecteur de Consulter est couvert par le même contrôle paramétré que les deux
  autres sélecteurs.
- R-OG-72.2 Un lien vers Consulter SHALL apparaître dans le pied de page de chaque page, en
  premier parmi les autres contenus du pied de page, marqué comme page courante sur `/consult`.
  C'est le pied de page (le `{{ASIDE}}` de R-OG-66.1), jamais la navigation de l'en-tête : R-OG-58.6
  verrouille les liens de l'en-tête à `Map` seul, et ce placement est imposé par ce verrou, pas un
  choix de style. *Check* : chaque page servie a dans son pied de page le lien Consulter avant ses
  autres contenus, et l'en-tête de chaque page reste inchangé selon R-OG-58.6.

### 73. Le modèle local comme agent de la console (R-OG-73)

Cette section remplace, pour les modèles locaux, le passage par OpenCode de R-OG-13.4 : ils sont
pilotés par `vibe-acp`, déjà un agent de la console.

Amendé en v2.9.6 par R-OG-75 : la mesure d'un modèle local, ses verdicts et l'environnement de
l'agent.

- R-OG-73.1 `ollama` SHALL être un agent de la console, dans Consulter, dans Lancer et en ligne de
  commande. Il SHALL exécuter le client Vibe ACP sur une configuration à lui, une par modèle, dont le
  seul fournisseur est Ollama en boucle locale ; les réglages et les clés Vibe de l'opérateur SHALL
  n'être ni lus ni modifiés. *Check* : la configuration écrite nomme le modèle et l'adresse locale,
  et aucun autre fournisseur.
- R-OG-73.2 Sa liste de modèles SHALL être celle des modèles qu'Ollama déclare installés, sans
  Actualiser ; sans choix, le premier est pris, et un modèle absent SHALL faire échouer l'étape en le
  nommant. *Check* : une liste factice donne les noms des sélecteurs et le refus.
  Amendé en v2.9.6 : un modèle jugé « Discussions only » ne peut pas être choisi pour un run
  (R-OG-75.4), et un modèle non installé termine l'étape sans relance (R-OG-74.3).
- R-OG-73.3 Une consultation d'`ollama` SHALL dire que ce qui est montré reste sur cette machine, et
  les outils web du client SHALL être désactivés. *Check* : la phrase de confirmation et la
  configuration écrite.
- R-OG-73.4 Un run `ollama` SHALL faire travailler un développeur à la fois et SHALL n'accepter aucun
  modèle par rôle. *Check* : un plan déclarant plusieurs tâches les exécute une par une.
- R-OG-73.5 « Measure », « Download » et « Uninstall » SHALL répondre aussitôt et se poursuivre ; la
  page SHALL montrer l'état en cours, puis le résultat ou la raison de l'échec, avec les mots
  d'Ollama. Le nom du modèle SHALL parvenir à Ollama tel qu'écrit, `:` compris. *Check* : un
  simulacre qui répond tard, et un nom encodé envoyé à la route.
- R-OG-73.6 L'en-tête de chaque page SHALL dire « enabled » tant qu'Ollama répond. *Check* : une
  page autre que la page Ollama, avec un simulacre qui répond.
- R-OG-73.7 La console SHALL créer son propre conteneur Ollama, `acpgen-ollama`, avec
  `tools/ollama_container.sh` : une image figée, les modèles dans un volume qui lui survit, le port
  en boucle locale seulement, une requête à la fois et un cache de contexte compressé. *Check* : le
  script nomme l'image, le volume et `127.0.0.1:11434`.
- R-OG-73.8 L'agent SHALL donner à son client la taille de contexte avec laquelle Ollama sert le
  modèle. *Check* : la configuration écrite la porte.
- R-OG-73.9 Dans une étape qui n'écrit pas, un client piloté par ACP SHALL répondre à toute demande
  `session/request_permission` par une option de refus, ou par une issue annulée quand aucune n'est
  offerte. Seuls l'étape implement, ses tâches déclarées et leurs tours de conflit MAY accepter.
  *Check* : une demande d'un bouchon est refusée hors de l'étape implement et acceptée dedans.

### 74. Une interruption de l'opérateur n'est jamais relancée (R-OG-74)

Source : demande de la version v2.9.6, point 2. Les tentatives 380 à 428 d'un run étaient 49
tentatives finissant par `worker was interrupted` en environ 25 secondes. Cette section amende la
section 46.

- R-OG-74.1 Ctrl+C ou Ctrl+Break (SIGINT, SIGBREAK) sur un run SHALL arrêter le run à l'étape en
  cours et SHALL NOT être relancé, quoi que disent `--max-retries` et `--acknowledge-uncertain`.
  Aucune attente d'usage, aucun enchaînement d'incrément, aucune escalade, tâche suivante ou
  opération de livraison ne SHALL commencer ensuite. Le signal décide, même quand un processus fils
  meurt d'abord sur une autre erreur. *Check* : avec un fils bouchon, `--max-retries 50
  --acknowledge-uncertain` et une interruption, l'étape a exactement une tentative et le code de
  sortie est 130 ; de même pour une vague parallèle et pour les tâches déclarées.
- R-OG-74.2 La console SHALL afficher aussitôt : `Interrupt received: stopping at step <step>
  (attempt <n>) and recording it. Press Ctrl+C again after 2 seconds to force exit.` Une fois
  l'enregistrement fait, elle SHALL afficher : `<step>: interrupted by the operator (attempt <n>).
  Not retried. Check for partial work, then run: python -m orchestration retry <RUN_ID> <step>
  --acknowledge-uncertain`, puis sortir avec 130. Elle SHALL NOT proposer `resume`. Entre deux
  étapes elle SHALL afficher `Interrupted before step <step>. To continue: python -m orchestration
  start <RUN_ID>`. Dans une attente d'usage, ou après une tentative échouée ou incertaine, elle
  SHALL afficher `Interrupted at step <step>. To continue: python -m orchestration retry <RUN_ID>
  <step>`, avec `--acknowledge-uncertain` après une tentative incertaine seulement. *Check* : les
  trois situations affichent leur ligne, et la commande affichée continue le run ensemencé.
- R-OG-74.3 Un arrêt demandé sur la page web, une interruption de tour d'un client d'agent et un
  modèle refusé (R-OG-80.4) SHALL aussi terminer l'étape sans relance. *Check* : chacun donne
  exactement une tentative.
- R-OG-74.4 Un nouveau signal dans les 2 secondes du premier SHALL être ignoré, et
  l'enregistrement de la tentative SHALL NOT être coupé par lui. Un signal plus tardif SHALL forcer
  la sortie, tenter d'enregistrer et afficher `Forced exit: attempt <n> may not be recorded. Check:
  python -m orchestration status <RUN_ID>`. *Check* : une rafale de signaux donne un seul
  enregistrement ; un signal après 2 secondes donne la ligne de sortie forcée.
- R-OG-74.5 La tentative SHALL être enregistrée `uncertain`, et la page du run SHALL dire
  `Interrupted by the operator at step <step>; not retried. Check for partial work before retrying.`
  Une consultation interrompue par SIGINT SHALL être enregistrée `failed`. Ctrl+Break sur une
  consultation n'est pas traité. *Check* : la page servie du run porte la phrase.
- R-OG-74.6 Un plantage et une fin pour inactivité (R-OG-46.1) SHALL garder leurs relances. La
  limite d'inactivité SHALL relever les processus descendants après la poignée de main et avant le
  prompt (Codex, Vibe) ou à `system/init` (claude). Ces processus SHALL NOT compter comme une
  commande en cours. Un processus démarré ensuite SHALL compter. Quand le tour n'apporte aucun
  enregistrement, aucun fils ne SHALL compter. *Check* : un plantage et un bouchon muet sont
  relancés jusqu'à la limite ; une commande démarrée pendant le tour n'est pas terminée ; un fils de
  lanceur qui tourne avant le prompt ne maintient pas un bouchon muet en vie.

### 75. Ce qu'un modèle local peut faire (R-OG-75)

Source : demande de la version v2.9.6, point 3. Un modèle passait « Mesurer » puis échouait 8 fois
à son étape de plan : il appelait des outils et terminait le tour sur un message vide. Cette section
amende R-OG-13.4, R-OG-35.2 et la section 73.

- R-OG-75.1 « Mesurer » SHALL d'abord sonder un appel d'outil natif. Un modèle qui n'en fait aucun
  SHALL être jugé `Discussions only`, et aucune seconde sonde ne tourne. *Check* : un bouchon qui
  répond en texte reçoit ce verdict.
- R-OG-75.2 Pour un modèle qui passe, « Mesurer » SHALL exécuter un tour réel de l'agent `ollama`
  dans un dossier brouillon contenant un fichier ensemencé, en lecture seule, avec une limite de
  temps. Le prompt demande au modèle de lire le fichier et de finir par `OUTCOME: {"ok": true,
  "summary": "<token>"}`. Un appel d'outil suivi d'un message final que le lecteur d'issue de la
  console accepte avec le jeton SHALL donner `can hold a step`. Tout autre résultat, dépassement de
  temps compris, SHALL donner `tools only: its steps are likely to fail`. Une sonde qui n'a pas pu
  tourner SHALL donner `not measured`. *Check* : un serveur ACP bouchon donne chacun des trois
  résultats, et un client absent donne `not measured`.
- R-OG-75.3 La page Ollama et les sélecteurs de modèle SHALL montrer le verdict avec ces mots. Une
  option se lit `<name> — <verdict>` et sa valeur reste le nom nu du modèle. L'avertissement de
  `tools only` SHALL s'afficher sous le champ. Un enregistrement antérieur à cette version SHALL se
  lire `not measured`. *Check* : les pages servies montrent chaque verdict et la valeur envoyée n'a
  pas de suffixe.
- R-OG-75.4 Seul `Discussions only` SHALL interdire un modèle dans un run : à la création sur la
  page et en ligne de commande, et au démarrage d'une étape, par une seule fonction, sans relance.
  Son option n'est désactivée que dans les sélecteurs de run. Consulter SHALL accepter tout modèle
  installé. *Check* : la route et la ligne de commande le refusent sans rien écrire ; `tools only`
  et `not measured` sont acceptés.
- R-OG-75.5 L'environnement de l'agent `ollama` SHALL ne porter aucune clé de fournisseur, et son
  point d'accès SHALL être une adresse de boucle locale. *Check* : une clé plantée est absente de
  l'environnement du fils, et une adresse hors boucle locale est refusée.

### 76. La vue 3D est un graphique en trois dimensions (R-OG-76)

Source : demande de la version v2.9.6, point 5. Cette section amende R-OG-63.4 et R-OG-69.7.

- R-OG-76.1 La vue 3D SHALL être dessinée en SVG avec une projection en perspective sur les trois
  axes (phase, rôle, modèle), sans bibliothèque ni style en ligne. Un nœud lointain SHALL être plus
  petit, plus transparent et plus proche de la couleur du papier qu'un nœud proche, et de même un
  arc lointain. Les phases vont de gauche à droite sur le sol, les rôles de l'arrière vers l'avant
  sur le sol, et le modèle donne la hauteur. Cela remplace « le modèle en profondeur » de R-OG-63.4.
  *Check* : deux nœuds ensemencés à des profondeurs différentes diffèrent en rayon, opacité et
  couleur. Deux nœuds de phases de modèles différents diffèrent en hauteur.
- R-OG-76.2 Un nœud SHALL être dessiné comme une sphère ombrée (dégradé radial) avec une ombre au
  sol et une ligne de chute vers une grille au sol. Un arc SHALL être une courbe en trois
  dimensions, dessinée du plus loin au plus proche, et SHALL garder les marques d'extrémité de la
  carte 2D. *Check* : une capture après une rotation montre des arcs courbes.
- R-OG-76.3 Une étiquette SHALL mesurer au moins 12 px avec un halo de la couleur du papier et
  SHALL n'être jamais estompée. De deux étiquettes qui se recouvrent, une est cachée ; celle du
  nœud qui a le focus s'affiche toujours. *Check* : une capture ne montre aucune étiquette
  recouverte.
- R-OG-76.4 Un glissement de 6 px ou plus SHALL tourner la vue. La molette SHALL zoomer seulement
  quand le graphique a le focus ou que Ctrl est tenu. Les flèches, `+`, `-`, `0` et Échap SHALL
  agir, les boutons SHALL mesurer au moins 44 px, et un balayage tactile vertical SHALL encore faire
  défiler la page. *Check* : chaque entrée agit dans un vrai navigateur, ou le rapport dit laquelle
  n'a pas été testée.
- R-OG-76.5 Avec `prefers-reduced-motion` la vue SHALL bouger sans interpolation. Les filtres et la
  lecture de R-OG-69 SHALL être gardés. La carte 2D et la liste SHALL rester la vue par défaut et
  celle qui fait foi. *Check* : la 2D, la liste et la 3D portent les mêmes nœuds et liens.
- R-OG-76.6 La vue 3D SHALL être utilisable à 390, 1024 et 1440 px sans défilement horizontal, et
  SHALL être offerte sous 640 px sur demande. *Check* : captures aux trois largeurs.
- R-OG-76.7 La vue SHALL fonctionner hors ligne, ne rien demander hors de la console et laisser la
  politique de sécurité du contenu inchangée. *Check* : aucune adresse externe n'apparaît dans la
  page ou le script servis, et l'en-tête de politique est le précédent.

### 77. Pourquoi une étape ou un lien a été omis (R-OG-77)

Source : demande de la version v2.9.6, point 6. Cette section amende R-OG-70.1 et R-OG-70.3.

- R-OG-77.1 Une seule fonction SHALL rendre, pour chaque étape ou lien omis, sa phrase, sa preuve
  (étape, tentative, fichier, ligne) et un lien. La liste 2D, le titre de chaque flèche 2D, le
  détail 3D et la section d'analyse du run SHALL l'utiliser. La section SHALL contenir un tableau
  `Omitted links and steps` avec les colonnes `Item`, `Phase`, `Why`, `Evidence`, et SHALL dire
  `Nothing was left out.` quand il est vide. *Check* : un cas ensemencé montre la phrase identique
  sur les trois surfaces.
- R-OG-77.2 Le premier cas qui s'applique SHALL être dit, dans cet ordre :
  1. `The step <step> was never reached: the run <stopped|failed|is still running> at <step>.`
  2. `The delegation to <role> was made but failed (<outcome>).` ou `The delegation to <role> was
     made but never answered.`
  3. `Phase dev: <role> was not consulted: "<recorded line>".`
  4. `Nothing was recorded for this attempt.`
  5. `The agent <agent> does not report delegations.`
  6. `The step <step> passed with no delegation reported.`
  7. `No recorded reason: this run's own records give nothing to read this difference from.`

  Le cas 6 s'applique quand aucune délégation vers <role> n'est enregistrée, même si l'étape en a
  rapporté d'autres ; la preuve dit combien. Pour un lien « answers », « approves » ou « rejects
  back », <role> est le rôle d'où part le lien.

  Une phase qui n'est pas une étape de la console (cadrage, clarification, approbation, livraison)
  se lit `The phase <phase> is not a console step: the console records no delegation for it.` Un
  lien dont tous les enregistrements ont échoué SHALL NOT être marqué utilisé sans cet échec.
  *Check* : un run ensemencé par cas.
  Amendé en v2.9.12 par R-OG-100 : le cas 5 SHALL s'appliquer seulement à un run dont le type
  d'agent est hors de `REPORTING_KINDS` (R-OG-100.1) ; un run d'un type rapporteur sans
  enregistrement récupéré reçoit le marquage `declared, not reported for this run` (R-OG-64.5) et sa
  phrase de none-reported, jamais le cas 5.
- R-OG-77.3 Le cas 4 SHALL s'appliquer seulement quand le run n'a aucun enregistrement de
  délégation, que l'étape n'a pas de transcript et que la tentative a commencé avant la première
  délégation enregistrée du magasin. Les tâches déclarées SHALL enregistrer les délégations comme
  une étape. *Check* : un run plus récent sans enregistrement ne reçoit pas le cas 4.
- R-OG-77.4 La ligne « no impact » SHALL être citée telle que sa page de preuve la montre (masquée),
  coupée après 500 caractères puis suivie de `...`, seulement d'une ligne portant à la fois
  l'identifiant exact du rôle et `no impact`, dans le fichier de décisions ou de plan de ce run,
  dans le projet de ce run. Un fichier disparu SHALL se lire `evidence no longer present`, sans
  lien. *Check* : une ligne nommant un autre rôle ou un identifiant plus long n'est pas citée.
- R-OG-77.5 `?attempt=N` sur la page d'une étape SHALL montrer cette tentative. `GET
  /runs/{id}/evidence/plan` et `/evidence/decisions` SHALL montrer le fichier avec une ancre `L<n>`
  par ligne. Ces routes SHALL lire ces deux fichiers de ce run seulement, contenus dans le projet,
  plafonnés en taille, masqués et échappés. *Check* : une ligne hostile est du texte inerte, et un
  lien symbolique ou un chemin `..` est refusé.

### 78. « Tester » lit les modèles et l'utilisation de chaque fournisseur (R-OG-78)

Source : demande de la version v2.9.6, point 7. Cette section amende R-OG-12.6 et R-OG-67.

- R-OG-78.1 « Tester » SHALL lire les modèles par la source propre du client et SHALL les
  enregistrer comme catalogue de cet agent, comme « Actualiser les modèles » : claude et agy par
  leur liste, vibe dans `~/.vibe/model_catalog_cache.json`, codex dans `~/.codex/models_cache.json`
  (entrées de visibilité `list`), opencode par `opencode models`, qwen et kimi seulement depuis un
  fichier qui nomme des modèles. Aucune commande `models` non vérifiée ne SHALL être lancée.
  *Check* : un jeu d'essai par source.
- R-OG-78.2 Un lecteur SHALL ouvrir seulement des fichiers fixes, SHALL borner leur taille et SHALL
  n'accepter que des noms de la syntaxe de R-OG-67.5. Il SHALL NOT lire un fichier d'identifiants
  et SHALL ne montrer aucun champ d'identité. *Check* : des sources absentes, trop grosses, mal
  formées ou au nom interdit donnent un échec nommé.
- R-OG-78.3 Pour vibe l'entrée de cache la plus récente (`stored_at_timestamp`) SHALL être lue, un
  modèle SHALL être offert par son id et ses alias SHALL NOT être offerts une seconde fois. La
  source et sa date SHALL être affichées. *Check* : jeux d'essai des sorties de vibe 3.2.2 et
  3.2.9.
- R-OG-78.4 La carte SHALL dire `<n> models detected.`, `<n>` étant la longueur de la liste
  enregistrée, que « Details of the report » énumère. Lancer, les sélecteurs d'étape et Consulter
  SHALL offrir cette liste après un seul « Tester ». Une lecture échouée SHALL nommer la source et la
  raison, garder l'ancienne liste avec sa date et ne pas compter comme un succès. openrouter SHALL
  dire `No agent of this console uses this list.` qwen et kimi SHALL dire `Not installed`, ou `no
  agent; no verified model source; nothing stored`. *Check* : sur un bouchon, le nombre, la liste et
  les sélecteurs concordent.
- R-OG-78.5 Le modèle par défaut de vibe SHALL être le premier modèle marqué recommandé, sinon
  l'entrée de la table quand le catalogue la liste, sinon le premier du catalogue. La table seule
  s'applique seulement sans catalogue. Le modèle recommandé se lit `(recommended)`. *Check* : les
  trois cas.
- R-OG-78.6 La carte Mistral SHALL montrer `Authentication: api_key.` (ou son mode) avec `Plan:
  <title>.` et `Pay-as-you-go: on.` ou `Pay-as-you-go: off.` quand `vibe-app-server` les rapporte,
  et `not reported` sinon. Aucune autre carte ne montre de ligne `Plan:` ni `Pay-as-you-go:`.
  *Check* : un jeu d'essai avec un abonnement et un sans.

### 79. « Tester » peut mettre à jour le client (R-OG-79)

Source : demande de la version v2.9.6, point 8. Cette section amende R-OG-8.1.

- R-OG-79.1 Les commandes de mise à jour SHALL venir d'une table du serveur, sans donnée de la
  requête et sans shell : `claude update`, `codex update`, `agy update` ; pour vibe `uv tool upgrade
  mistral-vibe` seulement pour une installation uv tool POSIX, sinon la carte dit de lancer `vibe
  update` dans un terminal ; pour opencode, qwen et kimi la commande de mise à jour propre du client
  quand il est installé et en a une, sinon `This client has no update command.` `vibe update`
  lui-même n'est pas lancé : il pose une question et n'a pas d'option qui répond oui ; l'accepter
  lance la commande `uv` ci-dessus. *Check* : les données de la requête ne changent aucun argument.
- R-OG-79.2 Une confirmation SHALL nommer le client, son chemin et la commande exacte, et SHALL
  offrir, dans cet ordre, `Cancel` (avec le focus), `Test only`, `Update and test`. Aucun chargement
  de page, « Read usage » ni autre action ne SHALL mettre à jour un client. *Check* : un client
  bouchon ne tourne qu'après `Update and test`.
  Sans commande de mise à jour, la confirmation SHALL dire pourquoi et SHALL offrir seulement
  `Cancel` et `Test only`.
- R-OG-79.3 Une mise à jour SHALL être refusée tant qu'un run, une consultation ou une autre mise à
  jour est active : `An update is refused while a run, a consultation or another update is active.`
  Un lancement pendant une mise à jour SHALL être refusé : `Launch is refused while a client update
  is running.` Le contrôle et la réservation SHALL former un seul pas. *Check* : deux requêtes
  concurrentes lancent une seule mise à jour.
- R-OG-79.4 Le programme de mise à jour SHALL recevoir seulement `PATH` (entrées absolues), `HOME`,
  `LANG`, `SYSTEMROOT` et les variables de proxy et de certificats : ni `PYTHONPATH`, ni clé, ni
  jeton. Il SHALL tourner dans le dossier personnel, hors du fil de la requête, dans son propre
  groupe de processus, entrée standard fermée. *Check* : un bouchon affiche son environnement et son
  dossier.
- R-OG-79.5 Après 600 secondes le programme SHALL être terminé, puis son groupe de processus tué.
  Le résultat SHALL se lire `The update did not finish within 600 seconds and may be incomplete.` et
  SHALL NOT être relancé. *Check* : un bouchon avec un petit-fils ne laisse aucun processus.
- R-OG-79.6 Tout autre lancement d'un client SHALL poser `AGY_CLI_DISABLE_AUTO_UPDATE=1` et
  `DISABLE_AUTOUPDATER=1`. *Check* : un client bouchon voit les deux.
- R-OG-79.7 Le résultat SHALL se lire `Updated: <before> to <after>.`, `Nothing to update:
  <version>.` ou `Update failed: <message>`, où `<message>` est une ligne masquée et bornée du
  client. Aucune sortie brute du programme ne SHALL être enregistrée ou affichée ; l'action SHALL
  écrire une ligne d'audit. Ensuite la console SHALL relire les modèles et l'utilisation. *Check* :
  des bouchons pour fait, rien à mettre à jour et échec.

### 80. Un modèle que le catalogue ne connaît pas (R-OG-80)

Source : demande de la version v2.9.6, point 9. Un run a échoué à sa première étape, 10 tentatives
en 1 seconde, parce qu'un catalogue vieux de 16 jours ne listait pas son modèle. Cette section amende
R-OG-20.5, R-OG-67.3 et R-OG-8.1.

- R-OG-80.1 Une seule fonction SHALL juger un modèle à Lancer, à `create` en ligne de commande, au
  démarrage d'une étape (tâches déclarées et leur tour de conflit compris) et à la création d'une
  consultation. Elle juge le catalogue enregistré plus le défaut du fournisseur. Quand le modèle est
  absent elle SHALL actualiser ce catalogue une fois, dans une limite de temps, puis juger à nouveau.
  Consulter vérifie à la création seulement. *Check* : un catalogue bouchon périmé puis frais passe.
- R-OG-80.2 Un modèle encore absent après une actualisation réussie SHALL terminer l'étape une
  fois : `The model <model> is not in the <agent> catalogue (source <source>, read <date>).`
  *Check* : une seule tentative.
- R-OG-80.3 Quand l'actualisation est impossible, l'étape SHALL démarrer et la console SHALL
  afficher : `Warning: the catalogue of <agent> (source <source>, read <date>) does not list <model>
  and could not be refreshed: <error>. The step starts.` *Check* : un bouchon dont l'actualisation
  échoue.
  Consulter accepte alors le modèle sans afficher d'avertissement.
- R-OG-80.4 Un refus du modèle par le client SHALL terminer l'étape sans relance, quoi que dise
  `--max-retries`. Une formulation de client que la console ne peut pas vérifier est consignée comme
  réserve. *Check* : un jeu d'essai de chaque formulation vérifiée donne une tentative.
- R-OG-80.5 Une actualisation SHALL n'utiliser que les sources de liste (R-OG-78.1), une à la fois
  par agent, dans une limite de temps. Une actualisation échouée SHALL garder l'ancienne liste et ne
  rien élargir. Aucun `GET` ne SHALL lancer un client. *Check* : servir `GET /launch` ne lance aucun
  processus.
- R-OG-80.6 Quand Lancer montre une liste de plus de 24 heures, son script SHALL envoyer un `POST`
  par agent par le service d'écriture, sans confirmation, garder le modèle choisi et dire `The model
  list of <agent> was older than 24 hours and was refreshed.` ou `The model list of <agent> is older
  than 24 hours and could not be refreshed: <error>. It shows the list of <date>.` *Check* : une
  liste périmée ensemencée donne une requête et l'une des deux phrases.

### 81. Le plan déclare ses tâches et la page du run explique série ou parallèle (R-OG-81)

Source : demande de la version v2.9.7, point 1. Un run de la v2.9.6 disait « un développeur à la
fois » en prose et ne déclarait aucun bloc `acp-tasks`, donc la console a exécuté implement comme
une seule tentative série. Cette section amende R-OG-19.4 et R-OG-23.1.

- R-OG-81.1 L'étape `plan` SHALL écrire exactement un bloc `acp-tasks` déclarant chaque tâche
  d'implémentation avec `id`, `depends_on` et les `files` possédés. *Check* : une étape plan
  bouchon produit un bloc que `parallel.parse_tasks` relit avec les mêmes tâches.
- R-OG-81.2 L'étape `plan-review` SHALL valider le bloc et SHALL rejeter un plan à plusieurs
  increments qui ne déclare ni le bloc ni le fichier série partagé, avec une ligne `Error:`.
  Un increment en prose est un titre ou une amorce en gras dont le premier mot porte un chiffre ;
  un mot à trait d'union seul (`Required-role`) SHALL NOT compter comme tel.
  *Check* : un plan à plusieurs increments en prose seule est refusé ; un plan avec un bloc ou un
  fichier partagé nommé passe ; un plan avec un bloc et un titre `Required-role gaps` passe.
- R-OG-81.3 Un fichier partagé SHALL forcer le travail série ; les fichiers possédés qui se
  chevauchent sont sérialisés dans l'ordre du plan. *Check* : un plan bouchon avec deux tâches
  possédant un même fichier s'exécute en série même avec `N > 1`.
- R-OG-81.4 La page du run SHALL expliquer série ou parallèle avec les chaînes exactes
  `serial: the plan declares no tasks`, `serial: tasks T2 and T3 both own <file>`,
  `serial: N tasks, at most 1 at once`, ou `N tasks, at most M at once`. *Check* : des runs
  ensemencés de chaque kind montrent la chaîne exacte ; une capture d'écran par kind.
- R-OG-81.5 Série ou parallèle SHALL être mesuré sur un bouchon et consigné dans la note de tâche
  avec la durée et la concurrence maximale. *Check* : la note de tâche contient les deux chiffres
  mesurés.

### 82. Une délégation helper est étiquetée, pas « unidentified » (R-OG-82)

Source : demande de la version v2.9.7, point 2. Le tableau d'analyse d'un run v2.9.6 montrait 20
délégations avec le rôle « unidentified » : le chef d'équipe appelait des helpers génériques qui ne
nommant aucun fichier de rôle. Cette section amende R-OG-64.1 et R-OG-68.

- R-OG-82.1 Une délégation dont le `subagent_type` n'est pas un identifiant de rôle SHALL être
  enregistrée comme `target='helper'` avec le type dans une colonne additive `subagent_type` et
  affichée comme `helper (<subagent_type>)`. *Check* : un flux bouchon avec un helper générique
  affiche `helper (<type>)`.
- R-OG-82.2 Un enregistrement stocké avant cette version, ou sans type enregistré, SHALL lire
  `helper, type not recorded`. *Check* : un enregistrement legacy ensemencé affiche cette phrase.
- R-OG-82.3 Quand le prompt nomme `agents/<id>.md` ou la description nomme un rôle, la délégation
  SHALL rester attribuée à ce rôle. *Check* : un prompt nommant `agents/tester.md` enregistre
  `tester`, jamais une étiquette helper.
- R-OG-82.4 Un helper SHALL ne jamais compter comme délégation de rôle pour R-OG-77 et SHALL
  n'apparaître que dans le tableau d'analyse et le tableau d'omission, pas comme ligne de rôle sur
  la carte. *Check* : un run dont la seule délégation est un helper produit quand même la phrase
  R-OG-77.2 pour le rôle attendu.
- R-OG-82.5 La page SHALL expliquer qu'un helper est un sous-agent générique, pas l'un des douze
  rôles. *Check* : la phrase explicative est servie.
- R-OG-82.6 L'étiquetage helper de R-OG-82.1–82.4 SHALL s'appliquer inchangé aux enregistrements
  venant de vibe, en direct (R-OG-64.6) ou reconstitués (R-OG-64.8) : un agent que la console ne
  sait pas attribuer à un rôle SHALL être enregistré `target='helper'` avec `subagent_type=None`,
  affiché `helper, type not recorded` (R-OG-100.7), et NE SHALL jamais compter comme délégation de
  rôle (R-OG-82.4). *Check* : un enregistrement vibe nommant aucun rôle affiche
  `helper, type not recorded` et le rôle attendu garde sa phrase R-OG-77.2.

### 83. Une livraison échouée marque le run et dit comment réessayer (R-OG-83)

Source : demande de la version v2.9.7, point 3. À la fin d'un run v2.9.6, le processus git enfant
de la livraison n'avait pas d'identifiants, le push a échoué, le run a été marqué completed, et
rien n'a été fusionné. Cette section amende R-OG-29.2 et R-OG-57.

- R-OG-83.1 Le processus git enfant de la livraison SHALL recevoir exactement la liste blanche
  fermée plus `GIT_TERMINAL_PROMPT=0` et SHALL NE recevoir aucun secret, token, mot de passe ou
  chaîne shell. *Check* : un enfant bouchon affiche son environnement ; aucun identifiant n'y
  figure.
- R-OG-83.2 Une livraison échouée SHALL marquer le run `delivery failed` par une colonne additive
  `runs.delivery_error`. *Check* : une livraison bouchon qui échoue laisse le run dans l'état
  `delivery failed`.
- R-OG-83.3 La page Runs et la page du run SHALL afficher `delivery failed`. *Check* : un run
  `delivery failed` ensemencé s'affiche dans la liste et sur sa page.
- R-OG-83.4 La console SHALL afficher `python -m orchestration deliver --release` plus le commit en
  attente. *Check* : les lignes affichées nomment la commande et le commit en attente.
- R-OG-83.5 Un git bouchon qui refuse le push SHALL être utilisé dans les tests ; l'ITSO SHALL
  relire l'environnement du processus git enfant. *Check* : le test de refus bouchon et le verdict
  ITSO sont consignés.

### 84. La vue 3D est une vraie scène WebGL2 (R-OG-84)

Source : demande de la version v2.9.7, point 4. La vue v2.9.6 était encore une projection
perspective SVG, pas une scène 3D convaincante. Cette section amende R-OG-63.4 et R-OG-76.

- R-OG-84.1 La vue 3D SHALL être dessinée en WebGL2 pur depuis le script same-origin de la console,
  avec la vue SVG en repli quand WebGL2 est indisponible. *Check* : avec WebGL2 désactivé, le repli
  dessine les mêmes nœuds et liens.
- R-OG-84.2 La vue 3D SHALL n'utiliser aucune bibliothèque, aucun asset distant, aucune adresse
  externe, un CSP inchangé, et SHALL fonctionner hors ligne. *Check* : un scan ne trouve aucune
  adresse externe ; l'en-tête CSP est inchangé.
- R-OG-84.3 La carte 2D et la liste SHALL rester faisant autorité ; la vue 3D SHALL NE être le
  seul endroit où une relation apparaît. *Check* : 2D, liste et 3D contiennent les mêmes nœuds et
  liens.
- R-OG-84.4 La scène SHALL fournir un éclairage diffus et spéculaire avec une lumière fixe dans le
  monde, des ombres douces au sol, des arcs en tubes ombrés avec début et fin clairs, un brouillard
  de profondeur, une couleur atmosphérique par phase, un gizmo d'axes étiqueté `phase`, `role`,
  `model`, une rotation inertielle avec amortissement, un focus au double-clic et un vol de caméra,
  des préréglages de caméra, des étiquettes qui ne se chevauchent jamais avec des lignes de rappel,
  une surbrillance au survol ou au focus, et une distinction claire utilisé/omis/échoué. *Check* :
  chaque fonctionnalité est visible dans une capture d'écran de navigateur réel et décrite dans la
  note de tâche.
- R-OG-84.5 La vue SHALL respecter `prefers-reduced-motion`, être utilisable au tactile avec un
  doigt qui tourne et deux doigts qui zooment, et être accessible au clavier. *Check* : le glisser,
  la molette et le tactile réels sont essayés via CDP ; tout ce qui n'est pas testé est marqué
  « non testé ».
- R-OG-84.6 La vue SHALL être vérifiée dans un navigateur réel à 390, 1024 et 1440 px, clair et
  sombre, sans défilement latéral. *Check* : les captures d'écran aux trois largeurs sont lues et
  décrites dans la note de tâche.

### 85. Le processus git de la livraison et l'état de livraison (R-OG-85)

Source : demande de la version v2.9.8, point 1. Le processus v2.9.7 échouait encore sous Windows
avec `Access to the path 'C:\Windows\system-commandline-sentinel-files' is denied` puis `could
not read Username` : sans profil ni dossier temporaire, Git Credential Manager se rabattait sur
`C:\Windows`. Mesuré avec `git push --dry-run origin main` et l'environnement v2.9.7 : échec ;
ajouter `USERPROFILE` seul, `TEMP` seul ou `TMP` seul atteint le dépôt distant ; ajouter
`LOCALAPPDATA`, `APPDATA` ou `ProgramData` seul ne change pas l'échec. Cette section amende
R-OG-83.1.

- R-OG-85.1 Sous Windows uniquement, le processus git de la livraison SHALL recevoir, en plus de la
  liste fermée et de `GIT_TERMINAL_PROMPT=0`, exactement `USERPROFILE`, `TEMP` et `TMP`, copiés de
  l'environnement du processus quand ils sont définis (le profil pour que l'assistant
  d'identifiants trouve son dossier, le dossier temporaire pour qu'il ne se rabatte pas sur
  `C:\Windows`). Il SHALL NE recevoir aucune autre variable, aucun jeton, aucun `GIT_ASKPASS` ni
  chaîne de shell, et la liste SHALL rester fermée. *Check* : l'environnement du processus sous
  Windows contient ces trois variables et rien d'autre au-delà de la liste ; un vrai
  `git push --dry-run` vers un dépôt nu local n'affiche jamais `system-commandline-sentinel-files` ;
  un vrai `git ls-remote origin` s'exécute quand le réseau est actif et est ignoré, en le disant,
  quand il est coupé ; le test échoue sur l'environnement v2.9.7.
- R-OG-85.2 Un run terminé dont la livraison a échoué SHALL se lire `completed, delivery failed`
  (et non `completed`) dans la liste et sur la page du run, une étiquette posée sur l'état
  `delivery failed` enregistré, sans nouvelle colonne, avec le message git en échec (masqué), le
  commit en attente et la commande exacte pour réessayer. *Check* : un run semé montre l'étiquette
  dans la liste et sur sa page.

### 86. Lecture rejoue tout le run dans la vue 3D (R-OG-86)

Source : demande de la version v2.9.8, point 2. Lecture ne montrait que la phase étudiée. Cette
section amende R-OG-63.4 et R-OG-84.

- R-OG-86.1 Lecture SHALL rejouer le run depuis les heures de début et de fin enregistrées des
  tentatives et des délégations : les phases dans l'ordre, chaque étape éclairée pendant qu'elle
  tourne, les étapes parallèles éclairées ensemble, les étapes séries l'une après l'autre, avec une
  barre de temps, le temps écoulé, une vitesse (x1, x4, x16), pause, avance et retour d'une étape,
  et le nom de la phase et les rôles actifs à cet instant. *Check* : les données servies d'un run
  série, d'un run parallèle et d'un run en échec semés donnent les images attendues ; Lecture,
  pause, vitesse et pas sont pilotés dans un navigateur réel.
- R-OG-86.2 Le travail série et le travail parallèle SHALL différer par la forme : les branches
  parallèles sont dessinées côte à côte avec un point de jonction, et un statut (en cours, réussi,
  échoué, omis, incertain) SHALL NE jamais reposer sur la seule couleur (une forme et une étiquette
  aussi). *Check* : une capture de chaque cas est lue et décrite.
- R-OG-86.3 La vue SHALL toujours montrer les étiquettes des phases et des rôles, une légende, un
  fond calme cohérent avec les thèmes clair et sombre, et SHALL garder les boutons (zoom, vues,
  réinitialiser, phase précédente et suivante, lecture), WebGL2 avec le repli SVG, aucune
  bibliothèque, un CSP inchangé, le mouvement réduit, une mise en page mobile et l'accès clavier. La
  carte 2D et la liste restent faisant autorité (R-OG-63.4, R-OG-69). *Check* : captures à 390, 1024
  et 1440 px, clair et sombre, lues ; glisser, molette, tactile et Lecture réels essayés via CDP ;
  tout ce qui n'est pas testé est marqué « non testé ».
- R-OG-86.4 Lecture SHALL rejouer les délégations enregistrées pour un run vibe — en direct
  (R-OG-64.6) ou reconstituées depuis le transcript (R-OG-64.8) — sur la même ligne de temps que les
  tentatives, en lisant les heures de fin des enregistrements de délégation. *Check* : la lecture d'un
  run vibe ensemencé allume un lien enregistré à sa phase.

### 87. La page d'une étape pagine ses transcriptions (R-OG-87)

Source : demande de la version v2.9.8, point 3. La page d'une étape imprimait d'un coup la
transcription de chaque tentative.

- R-OG-87.1 La page d'étape SHALL montrer la dernière tentative d'abord et une courte liste des
  autres (numéro, statut, début, durée), SHALL charger une tentative à la fois, et dans une
  tentative SHALL découper les messages en pages de 50 sur le serveur, avec Précédent, Suivant, un
  numéro de page et `n messages` ; le navigateur SHALL NE PAS recevoir une grande transcription
  entière. Un « tout afficher » SHALL demander d'abord confirmation quand la tentative dépasse 500
  messages. *Check* : des transcriptions semées de 5, 50, 51 et 5000 messages donnent 1, 1, 2 et 100
  pages, le premier et le dernier message de chaque page sont les attendus, aucun message n'est
  perdu ni répété ; la taille de la réponse est mesurée avant et après.
- R-OG-87.2 Les liens profonds vers une tentative et un message, le masquage des secrets,
  l'échappement et la mise en page mobile SHALL être conservés. *Check* : un lien vers un message de
  la page 3 ouvre la page 3 ; un secret semé est masqué et une balise semée est échappée ; une
  capture de chaque état est lue.

### 88. La console fonctionne sur un autre projet git (R-OG-88)

Source : demande de la version v2.9.8, point 4. Cette section amende R-OG-24.

- R-OG-88.1 Un run sur un projet ajouté par `python -m orchestration projects add` SHALL aller, de
  la page (sélecteur de projet) ou de la ligne de commande (`--project`), du plan, de la revue, de
  l'approbation, de l'implémentation, de la revue et de la validation jusqu'à la livraison : fusion
  sur la branche par défaut du projet et poussée vers son origine. *Check* : un dépôt synthétique
  avec une origine nue locale termine un run avec un agent factice depuis les deux entrées.
- R-OG-88.2 La branche de tâche SHALL être créée dans le projet cible et jamais dans le dépôt de la
  console ; plans, décisions, demandes et transcriptions SHALL aller là où cette spécification le
  dit ; un projet sans `AGENTS.md` ni `agents/` SHALL tout de même recevoir les profils de rôle de
  la console ; la branche par défaut SHALL y être résolue (`main` ou `master`). *Check* : un test
  par ligne.
- R-OG-88.3 Un arbre modifié, une origine absente, un HEAD détaché et un projet hors de la liste
  autorisée SHALL être refusés avec une raison claire et SHALL ne rien changer ; deux projets SHALL
  pouvoir avoir des runs en même temps ; la liste des runs et les pages SHALL dire à quel projet
  chaque run appartient ; les chemins Windows et WSL SHALL fonctionner. *Check* : un test par ligne,
  toute ligne qui ne peut pas être exécutée ici est nommée « non exécutée » avec la raison.
- R-OG-88.4 `docs/using-another-project.md` SHALL dire comment ajouter un projet, ce que la console
  y crée, ce qu'elle ne touche jamais, comment lancer, livrer et nettoyer, et les limites connues.
  *Check* : le fichier existe et chaque sujet a un titre.

### 89. L'utilisation n'est jamais affichée vide (R-OG-89)

Source : demande de la version v2.9.8, point 5. Les pages Fournisseurs et Lancement affichaient
`usage not reported` pour des agents (vibe, ollama) dont le client en rapporte une. Cette section
amende R-OG-52.

- R-OG-89.1 L'utilisation SHALL ne jamais être affichée vide : c'est une valeur ou une raison,
  produite par une seule fonction qu'appellent la page Fournisseurs et la page Lancement, avec la
  même phrase sur les deux ; quand le client n'en rapporte aucune, la phrase dit
  `this client reports no usage`, et quand le rapport est illisible elle le dit. Quand aucune
  source n'a donné de valeur du tout, la phrase SHALL dire
  `No source gave a usage value for this provider.` et SHALL NE PAS affirmer que le CLI du
  fournisseur n'a rapporté aucun pourcentage, parce qu'un client dont le CLI porte `/usage` en
  rapporte un (amendé par v2.9.9, R-OG-52.3). *Check* : des fixtures de la sortie de chaque client
  (rapportée, non rapportée, illisible) donnent une valeur ou une raison ; les deux pages servies
  portent la même phrase ; l'ancienne phrase n'apparaît sur aucune page servie ; une capture des
  deux pages est lue.

### 90. Une tâche ne possède jamais un fichier que la console ne fusionne pas (R-OG-90)

Source : demande de la version v2.9.8, point 6. Le run v2.9.7 a échoué 17 fois parce qu'une tâche
déclarée possédait `orchestration/pins.py`, que la fusion refuse. Cette section amende R-OG-81.

- R-OG-90.1 Une tâche SHALL NE PAS posséder un fichier que la console ne fusionne pas, et la porte
  du plan SHALL refuser un bloc `acp-tasks` qui en déclare un, en nommant la tâche et le fichier,
  avant l'approbation. *Check* : un plan qui déclare `orchestration/pins.py` est refusé par son nom ;
  un plan sans ce fichier est accepté.
- R-OG-90.2 La porte du plan et la fusion SHALL appliquer une seule liste de refus, la même
  fonction, à tout espace de travail ; le code dont la console elle-même a besoin arrive hors des
  tâches déclarées. *Check* : la porte et la fusion appellent la même fonction.

### 91. L'agent et le modèle d'une étape peuvent être changés (R-OG-91)

Source : demande de la version v2.9.8, point 7. Un run lancé avec un modèle inutilisable ne pouvait
être réparé qu'en modifiant la base. Cette section amende R-OG-20.3.

- R-OG-91.1 L'agent et le modèle d'une étape qui n'a pas tourné SHALL être modifiables par
  `python -m orchestration retry <run> <step> --agent A --model M` et par la même action sur la page
  du run, qui demande une confirmation nommant le couple, et jamais en modifiant la base ; chaque
  changement SHALL être consigné dans la table d'audit avec l'ancien et le nouveau couple. *Check* :
  la commande change le couple et une ligne d'audit contient les deux couples ; la confirmation de la
  page nomme le couple.
- R-OG-91.2 Le changement SHALL être permis seulement pour une étape en échec, arrêtée ou en
  attente, jamais pendant qu'elle tourne. *Check* : chaque état est permis ou refusé avec une raison
  claire qui ne change rien.

### 92. La bannière d'attention sur les pages sondées (R-OG-92)

Source : demande de la version v2.9.9, premier volet - l'alerte « a besoin de vous » des forks
WaveMascot, portée dans les limites de R-OG-6.2/R-OG-10.7 (aucune nouvelle route, aucun trafic
sortant, aucune décoration qui ne porte pas d'information). Nouvelle section en v2.9.9.

- R-OG-92.1 Chaque page sondée SHALL porter une bannière d'attention côté client, cachée dans le
  balisage servi, montrée quand le nombre de questions ouvertes d'un run passe de zéro à N :
  « Run `<id>` waits for your answer — N open question(s). » avec un lien vers les questions de ce
  run sur la page Questions et un bouton Dismiss limité à la session du navigateur. *Check* : le
  corps servi de chaque page sondée porte le seul conteneur de bannière caché ; une page sans ce
  conteneur rougit.
- R-OG-92.2 La bannière SHALL être annoncée une fois via la région `#live` existante, SHALL se
  cacher quand le compte retombe à zéro, et SHALL rester fermée jusqu'à la prochaine montée ; une
  ligne de run avec des questions ouvertes SHALL porter `data-attention`. *Check* : le contrat de la
  bannière du script (montée, fermeture, masquage auto, phrase de la région live) est asserté
  depuis sa source, et la puce de la ligne de run est alimentée par le sondage ; une annonce
  plantée manquante rougit.
- R-OG-92.3 Le son de la bannière, quand il est activé, SHALL être une cue WebAudio à deux tons
  régie par le bascule Sound de la carte Alertes pour l'événement question, sans nouvel asset ni
  script inline, donc `CSP_LITERAL` reste identique octet pour octet. *Check* : `CSP_LITERAL`
  est asserté inchangé et aucun nouvel asset n'est servi.

### 93. La carte Alertes par événement (R-OG-93)

Source : demande de la version v2.9.9, premier volet - les commutateurs écran/son par événement des
forks, portés en écran et son seulement (les canaux distants sont refusés, R-OG-94). Nouvelle en
v2.9.9.

- R-OG-93.1 La page Questions SHALL porter une carte Alertes nommant quatre événements - un run
  attend une réponse, une étape a échoué, un run est terminé, un run demande une inspection - chacun
  avec un bascule Screen et un bascule Sound à `aria-pressed`. *Check* : la carte servie porte
  exactement les huit bascules avec leurs libellés et leurs états pressed, et la ligne du recensement
  des contrôles bouge dans le même commit.
- R-OG-93.2 Chaque bascule SHALL agir via le service d'écriture, qui persiste les préférences dans
  un seul sidecar JSON réservée au propriétaire sous la racine de la console (0700/0600,
  `write_json_owner_only`), servi en lecture seule ; quand la page n'a pas démarré de service
  d'écriture, chaque bascule SHALL être désactivée avec sa raison. *Check* : un POST de bascule
  écrit le sidecar en mode 0600, la carte servie le relit, et la page sans service désactive avec
  sa raison.
- R-OG-93.3 Les préférences SHALL être honorées au moment de l'événement : Screen off, aucune
  bannière ; Sound off, aucune cue. *Check* : un événement bouchon avec le son coupé n'émet rien,
  et le chemin honoré-à-l'événement est asserté depuis le contrat du script.

### 94. Fonctionnalités des forks délibérément non portées (R-OG-94)

Source : demande de la version v2.9.9, premier volet. Les forks WaveMascot portent aussi des
styles de persona de mascotte et des Allow/Deny distants façon Telegram ; tous deux sont refusés.
Nouvelle section en v2.9.9.

- R-OG-94.1 Les personas de mascotte SHALL NE PAS être portés : une persona est une décoration qui
  ne porte aucune information, et le sélecteur de thème d'en-tête existant couvre déjà l'axe du
  style (`docs/design/brief.md`). *Check* : aucun contrôle de persona n'est servi sur aucune page.
- R-OG-94.2 Aucune action distante Allow/Deny SHALL être ajoutée : le trafic sortant non loopback
  reste refusé (`REFUSAL_EGRESS`) et le hub reste en GET/HEAD seulement (R-OG-10.7, R-OG-6.2).
  *Check* : la table des routes ne porte aucune nouvelle ligne mutante de hub et le refus de sortie
  est inchangé.

### 95. Le bloc acp-tasks est décrit une fois, avec un exemple littéral (R-OG-95)

Source : demande de la version v2.9.10, point 1 (leçons R-OG-L12, R-OG-L3). Le run e3e23116f488 a
échoué 24 fois au `plan-review` avec « the acp-tasks block must be a non-empty JSON list » : deux
modèles écrivaient `{"tasks": [...]}` sans qu'on leur dise pourquoi c'était refusé, car aucune
instruction lue par un modèle ne porte d'exemple. Cette section amende R-OG-81. Nouvelle en v2.9.10.

- R-OG-95.1 L'analyseur DOIT accepter le bloc `acp-tasks` comme liste JSON nue d'objets tâche, ou
  comme objet à la seule clé `tasks` portant cette liste, et DOIT refuser toute autre clé en
  nommant les deux formes acceptées. Tout endroit qui dit à un modèle d'écrire le bloc (les prompts
  `plan` et `plan-review`, `agents/developer.md`, `agents/team_lead.md`) DOIT porter cet exemple
  littéral, issu d'une constante partagée (`TASKS_BLOCK_EXAMPLE`) :

```acp-tasks
[
  {"id": "T1", "depends_on": [], "files": ["src/a.py", "tests/test_a.py"]},
  {"id": "T2", "depends_on": ["T1"], "files": ["docs/a.md"]}
]
```

  *Check* : un test échoue si l'un de ces endroits n'a pas l'exemple, si l'exemple diffère de ce
  bloc, ou si `parse_tasks` ne le relit pas en deux tâches ; `{"tasks": [...], "x": 1}` est refusé.
- R-OG-95.2 Le prompt du `plan-review` DOIT dire au relecteur que le verdict de l'analyseur de la
  console tranche et qu'il NE DOIT PAS déclarer le plan « validated » sur sa seule parole. La
  console DOIT lancer `parse_tasks` et `validate_plan_coverage` sur le plan avant d'accepter le
  résultat de la revue, et DOIT placer le refus exact devant le modèle à la reprise. *Check* : une
  revue factice qui écrit la mauvaise forme est refusée avec le texte de l'analyseur, et le prompt
  de reprise porte ce texte.
- R-OG-95.3 Une étape DOIT s'arrêter après 3 échecs identiques (le texte du résultat normalisé,
  chemins et horodatages retirés), avec `stopped after 3 identical failures: <résultat cité>` ; un
  texte différent remet le compte à zéro, et l'arrêt est indépendant de `--max-retries`. *Check* :
  un modèle factice qui écrit toujours la mauvaise forme reçoit un texte de refus, des reprises à
  1 et 2, et s'arrête à 3, jamais 24 ; un échec différent remet le compte à zéro.
- R-OG-95.4 Le compte DOIT être tenu par étape, pour qu'une étape réussie dans une boucle de
  correction ne remette pas à zéro le compte d'une autre ; quand la console a écrit le refus (ses
  lignes `Error:` de tête), ces seules lignes sont le texte normalisé du résultat. *Check* : le même
  refus sous une prose reformulée, et le même refus de revue à travers des `implement` réussis,
  s'arrêtent tous deux à 3.


### 96. L'usage vient d'une seule fonction, partout (R-OG-96)

Source : demande de la version v2.9.10, point 2 (leçon R-OG-L13). « vibe usage not reported », un
usage vide ou contradictoire sur Providers et Launch, et codex « 100% used » avec une date de remise
à zéro invérifiable ont survécu à v2.9.8. Cette section amende R-OG-89. Nouvelle en v2.9.10.

- R-OG-96.1 Tout endroit qui montre ou lit un usage DOIT appeler l'unique fonction d'usage
  (`views_json.usage_state` ou son successeur) : la page Providers (carte et détails), la page
  Launch, la page Ollama, la page du run, les routes JSON et la CLI (`python -m orchestration
  usage`). Un endroit qui ne montre aucun usage (l'en-tête, la liste des runs, la carte, Consult,
  là où le code n'en montre pas) DOIT le dire dans la note de tâche plutôt que d'en mettre un en
  forme. *Check* : un balayage statique de `orchestration/**/*.py` et de `web/assets/app.js` échoue
  quand un endroit met un usage en forme lui-même (la fonction et le code d'usage de jetons de
  `transcripts.py` forment la liste autorisée) ; un endroit planté le fait rougir ; un test de page
  servie ou de CLI par endroit.
- R-OG-96.2 Une lecture DOIT être une valeur (pourcentage utilisé, fenêtre, date de remise à zéro,
  nom du plan, état du pay-as-you-go) ou l'une des raisons fermées, chacune d'une phrase : `this
  client reports no usage`, `not installed`, `not signed in`, `the source could not be read: <quelle,
  pourquoi>`, `older than <durée>` ; jamais une ligne vide ni `not reported` seul. *Check* : des
  fixtures de chacun de claude, codex, agy, vibe et ollama (et des cartes openrouter, qwen et kimi)
  dans chaque état (rapporté, aucun, déconnecté, illisible, périmé), lues sur cette machine sous
  `tests/fixtures/usage/<client>-<version>.txt` avec la source et la version du client, ou `not
  run: <raison>` ; aucun chiffre n'est inventé.
- R-OG-96.3 Chaque lecture DOIT montrer son âge et se rafraîchir sur Test et sur « Read usage » ;
  une lecture de plus d'un jour DOIT dire `stale`. Une valeur qui épuise une fenêtre DOIT montrer la
  date de remise à zéro dans le fuseau de l'opérateur et ce que la console en fait (l'arrêt sur
  limite d'usage, R-OG-37, R-OG-38). *Check* : un âge périmé, une date de remise à zéro dans un
  fuseau non UTC et le cas des 100 % lisent chacun le texte indiqué sur la page servie ; une capture
  de Providers, Launch et de la page du run est lue.
- R-OG-96.4 Vibe DOIT montrer son nom de plan et son état de pay-as-you-go à côté de
  `Authentication api_key` quand les deux sont vrais ; Ollama DOIT montrer ses modèles locaux, l'état
  du conteneur et le contexte réellement servi, pas un pourcentage. La console DOIT se présenter à
  l'app server de Vibe avec l'entrypoint `cli`, afin de lire l'identifiant qu'utilise le `vibe` de
  l'opérateur ; un plan API, sans allocation, DOIT se lire `this client reports no usage`. *Check* :
  la fixture Vibe lit `plan` et `pay-as-you-go` ; un app server factice reçoit l'entrypoint `cli` ;
  une réponse de plan API donne cette raison ; la fixture Ollama lit les modèles et le contexte servi.
- R-OG-96.5 Une fixture NE DOIT porter ni identifiant de compte, courriel, organisation, jeton,
  chemin personnel absolu, identifiant de session, horodatage exact ni identifiant de remise à zéro ;
  l'écrivain de masquage est une liste autorisée. *Check* : un balayage de `tests/fixtures/usage/`
  pour chacun d'eux échoue sur une fuite plantée.

### 97. Une livraison faite à la main est enregistrée (R-OG-97)

Source : demande de la version v2.9.10, point 3 (leçon R-OG-L10). Le run 1027f6f3c9ed (v2.9.9) a été
fusionné et étiqueté à la main et se lisait toujours « delivery failed ». Cette section amende
R-OG-85. Nouvelle en v2.9.10.

- R-OG-97.1 Une livraison achevée par `deliver` ou tout autre chemin DOIT effacer `completed,
  delivery failed` et son erreur de livraison. *Check* : un run semé en échec, livré par un
  bouchon, ne se lit plus en échec dans la liste, sur la page du run, dans la CLI ni dans la route
  JSON.
- R-OG-97.2 Un run en `delivery failed` dont le commit en attente est un ancêtre de la branche par
  défaut DOIT se lire `completed, delivered by hand`, avec le détail `merged as <sha court> outside
  the console`, dans un badge neutre (pas rouge) ; la console DOIT le décider par `git merge-base
  --is-ancestor` sur le dépôt, jamais d'après une valeur fournie par le run. Un run dont le commit
  n'est pas fusionné, ou dont le commit manque, garde l'échec et sa commande de reprise. *Check* :
  un vrai dépôt git temporaire avec les cas fusionné, non fusionné et commit manquant ; une valeur
  fournie par le run est ignorée ; une capture de la liste et de la page du run est lue.
- R-OG-97.3 Chaque processus git de cette dérivation DOIT utiliser l'exécutable résolu et
  l'environnement git minimal de la console. Une livraison dont la publication de version a échoué
  après la fusion DOIT garder son échec tant que l'étiquette et la branche distante de la version ne
  portent pas le commit, et un échec de livraison à motif sur plusieurs lignes DOIT garder son commit
  en attente. *Check* : les trois cas sont testés ; la fusion affichée est celle qui a apporté le
  commit, pas une fusion ultérieure.


### 98. Une étape en lecture seule ne bloque jamais la livraison (R-OG-98)

Source : demande de la version v2.9.10, point 4 (leçon R-OG-L11). La livraison du run 1027f6f3c9ed a
été refusée à cause de `docs/plans/run-<id>-review.md` et `-validate.md`, non suivis parce que ces
étapes tournent en lecture seule avec git refusé. Cette section amende R-OG-83. Nouvelle en v2.9.10.

- R-OG-98.1 Après le passage d'une étape `review` ou `validate`, la console DOIT commiter le fichier
  de rapport de cette étape sur la branche de tâche, par un chemin explicite (l'identifiant du run
  validé en hexadécimal ; pas de `git add -A`), pour que l'arbre soit propre et que la livraison
  n'échoue pas pour lui. *Check* : une étape de revue factice qui écrit son rapport sans pouvoir
  commiter laisse un arbre propre et une livraison qui réussit ; seuls les fichiers de rapport sont
  commités. Avant une livraison, la console DOIT de même commiter le
  `docs/tasks/run-<id>-decisions.md` du run, et une livraison échouée d'un projet cible DOIT
  afficher `start <run>` comme reprise. Il en va de même pour chaque fichier `run-<id>-*.md` laissé
  par le run sous `docs/tasks` ou `docs/plans`. *Check* : un fichier de décisions modifié et un
  rapport non suivi sont commités, et aucun autre fichier.
- R-OG-98.2 Quand l'arbre est encore sale à la livraison, le refus DOIT lister les fichiers, nommer
  l'étape qui a écrit chacun et donner l'unique commande qui les commite. *Check* : un arbre sale
  semé affiche les fichiers, les étapes et la commande.
- R-OG-98.3 La console DOIT masquer les secrets d'un rapport d'étape avant de le commiter, sur le
  verdict final de l'étape (acceptation `dev` comprise). La commande de R-OG-98.2 DOIT nommer les
  seuls rapports d'étape ; tout autre fichier est listé et laissé à l'opérateur, et la commande NE
  DOIT PAS être coupée. *Check* : un jeton planté est absent du blob commité ; des noms hostiles
  plantés et un `.env` n'apparaissent jamais dans la commande.


### 99. Une étape incertaine peut changer de modèle, avec accusé (R-OG-99)

Source : demande de la version v2.9.10, point 5. Pour faire passer le run e3e23116f488 de mistral à
sonnet, l'opérateur a dû marquer tout le run échoué, car `retry --agent --model` refuse une étape
incertaine. Cette section amende R-OG-91.2. Nouvelle en v2.9.10.

- R-OG-99.1 L'agent et le modèle d'une étape incertaine DOIVENT pouvoir être changés par la même
  commande auditée et la même action de page que R-OG-91.1, à condition que l'opérateur reconnaisse
  les effets partiels : la CLI exige `--acknowledge-uncertain`, et la confirmation de la page est
  titrée `This step may have partly run`, dit que des fichiers ou des commits peuvent déjà exister et
  ne sont pas défaits, et n'active son bouton de confirmation qu'une fois `I accept partial effects`
  coché, Cancel ayant le focus par défaut. La ligne d'audit DOIT enregistrer l'accusé ; la console NE
  DOIT PAS l'accuser à la place de l'opérateur, et DOIT refuser un modèle inconnu ou une étape non
  incertaine. *Check* : une étape incertaine sans l'option est refusée et rien ne change ; avec elle
  la paire change et une ligne d'audit porte les deux paires et l'accusé ; une capture de la
  confirmation est lue.
- R-OG-99.2 R-OG-91.2 tient pour le reste : une étape en cours, une étape passée et une étape à
  tentative vivante DOIVENT être refusées avec une raison claire qui ne change rien. *Check* :
  chaque état est permis ou refusé comme indiqué.

### 100. Les délégations Vibe sont enregistrées et rapportées (R-OG-100)

Source : demande de la version v2.9.12. Dans un run vibe, chaque lien déclaré se lisait
`declared, not reported for this run`, parce que le traqueur de délégations n'était branché que
pour `claude` et que le drapeau `reported` codait en dur `kind == "claude"`. Cette section amende
R-OG-64.5, R-OG-68, R-OG-70, R-OG-77.2 et R-OG-82. Nouvelle en v2.9.12.

- R-OG-100.1 La console SHALL déclarer un seul ensemble `REPORTING_KINDS = ("claude", "vibe")` en
  un seul endroit ; chaque site qui décide si l'agent d'un run rapporte des délégations — le
  branchement du traqueur de R-OG-64.7, le drapeau `reported` de R-OG-70.5, la cascade de phrases,
  le cas 5 de R-OG-77.2 et l'analyse de R-OG-68.6 — SHALL lire cet ensemble unique, et un type hors
  de l'ensemble SHALL garder le comportement non-rapporteur. *Check* : chacun des cinq sites lit
  l'ensemble déclaré ; ajouter un troisième type à l'ensemble change les cinq, et retirer `vibe` les
  inverse.
- R-OG-100.2 Un run dont le type d'agent est dans `REPORTING_KINDS` SHALL avoir ses délégations
  enregistrées et rapportées sur chaque surface servie — carte 2D, vue 3D, liste et analyse du run :
  un run vibe avec enregistrements SHALL montrer zéro ligne `unreported` et la phrase enregistrée,
  et un run vibe sans enregistrement récupéré SHALL garder `declared, not reported for this run`
  avec la phrase de none-reported, jamais le cas 5 de R-OG-77.2. *Check* : un run vibe ensemencé avec
  enregistrements et un avec un transcript vide montrent les deux phrases, et aucun des deux ne
  montre le cas 5.
- R-OG-100.3 La phrase de raison d'un lien d'un run vibe SHALL être dérivée par la même fonction
  unique que chaque autre lien (R-OG-70.4), identique à l'octet sur la carte 2D, la vue 3D, la liste
  et l'analyse, et une ligne venant du transcript SHALL être marquée `read from the transcript`
  (R-OG-64.3). *Check* : un lien vibe ensemencé montre la phrase identique sur les quatre surfaces
  avec la marque de transcript.
- R-OG-100.4 Aucun prompt, `rawInput` ni texte de résultat d'un appel d'outil vibe NE SHALL être
  enregistré dans un enregistrement de délégation : le rôle SHALL être résolu seulement par la même
  fonction d'identification que les autres types, et `subagent_type`, quand il est gardé, SHALL
  être borné à 64 caractères. *Check* : une session bouchon dont l'appel d'outil porte un prompt
  sentinelle produit un enregistrement ne contenant la sentinelle nulle part.
  Vibe délègue par des appels `agents.spawn` (R-OG-64.6) : leur titre, et le `agents/<id>.md` que
  nomme leur tâche, sont lus pour résoudre le rôle et ne sont pas enregistrés.
- R-OG-100.5 Le schéma de l'enregistrement de délégation NE SHALL PAS changer : les enregistrements
  vibe en direct et ceux reconstitués utilisent les champs existants, avec `source='transcript'`
  marquant la reconstitution (R-OG-64.8). *Check* : les champs stockés d'un enregistrement vibe sont
  exactement ceux d'un enregistrement claude plus la valeur de source.
- R-OG-100.6 Les lignes illisibles d'un ancien transcript ACP SHALL être sautées sans interrompre
  la reconstitution et sans enregistrer aucun fragment ; un run vibe garde
  `declared, not reported for this run` seulement quand aucun enregistrement n'a été récupéré du tout,
  jamais le cas 5. *Check* : un transcript mêlant lignes corrompues et lignes lisibles ne produit que
  les enregistrements lisibles, et la reconstitution se termine.
- R-OG-100.7 Une délégation vibe dont l'agent ne peut pas être attribué à un rôle SHALL être
  enregistrée `target='helper'` avec `subagent_type=None`, affichée `helper, type not recorded`
  (R-OG-82.2), et NE SHALL jamais compter comme délégation de rôle (R-OG-82.4). *Check* : un appel
  bouchon ne nommant aucun rôle affiche `helper, type not recorded` et le rôle attendu garde sa
  phrase R-OG-77.2.
- R-OG-100.8 La reconstitution de R-OG-64.8 SHALL être idempotente, indexée sur le `toolCallId`
  ACP : relire le même transcript NE SHALL ajouter aucun second enregistrement. *Check* : une seconde
  lecture d'un transcript ensemencé laisse le nombre d'enregistrements inchangé.
