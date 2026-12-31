# Orchestrateur — leçons apprises (brouillon de la spécification suivante, français)

> **Statut : brouillon.** Ce fichier est la *demande* de la version suivante (`v2.9.X`, où X
> suit la première ligne du tableau des versions de `spec/orchestrator_gui.md`). Il ne fait
> pas partie de la paire figée par blob. Le `spec_specialist` intègre chaque clause
> ci-dessous dans `spec/orchestrator_gui.md` et son miroir français
> `spec/orchestrator_gui.fr.md`, par la porte d'approbation et la procédure de
> blob-pin d'`AGENTS.md` ; les identifiants ici sont **provisoires** (au moment de
> l'intégration, on prend le prochain numéro libre après la dernière clause de la paire).
> Un run lancé sur ce fichier met en œuvre ce qu'il dit. Son miroir anglais est
> `spec/orchestrator_lessons.md`.
>
> Origine : les runs `86e31290bc59` (v2.9.6), `54c9b6d78d59` (v2.9.7), `276aac106298`,
> `87115e2aecea` et `6b88cd91ef8c` (v2.9.8).

## Résumé

La console se pilote depuis le GUI. Neuf leçons de trois versions récentes deviennent des
règles : qui fait tourner un run, où il vit, quand un échec cesse d'être retenté,
comment on change le modèle d'une étape, comment un plan est vérifié, comment les
clients et les catalogues vieillissent, comment une livraison se termine, comment une
requête se retrace, et comment le GUI explique un run.

## L1. Un run se lance, se suit et se récupère depuis le GUI (R-OG-L1)

- R-OG-L1.1 La page du run et la liste des runs DOIVENT montrer, pour tout run en cours,
  si un worker est vivant : identifiant de processus, hôte, démarrage, dernier signal de
  vie, et le mot « alive » ou « gone ». *Check :* un worker factice qui s'arrête laisse
  le run lisible comme « no worker is running this run since <heure> ».
- R-OG-L1.2 Un état de run « needs inspection » DOIT toujours porter sa raison et la
  seule action à faire (Resume, ou Retry avec l'accusé des effets partiels). *Check :*
  aucune page servie ne porte « needs inspection » sans les deux.
- R-OG-L1.3 Un lancement ou un Resume depuis le GUI DOIT démarrer son worker détaché de
  la page et de tout terminal, sur l'hôte qui possède le run. Un worker démarré depuis
  un terminal DOIT être indiqué comme tel : « started from a terminal; it stops when the
  terminal closes ». *Check :* un worker démarré depuis un faux terminal est étiqueté ;
  celui du service ne l'est pas.

## L2. Un run appartient à un seul hôte (R-OG-L2)

- R-OG-L2.1 Le magasin DOIT enregistrer, pour chaque run, l'hôte (Windows, ou la
  distribution WSL) et l'interpréteur qui l'a créé, lui et ses worktrees.
- R-OG-L2.2 Démarrer, reprendre ou retenter un run depuis un autre hôte DOIT être refusé
  avant toute étape, avec la raison et l'hôte à utiliser, sans rien changer. La page du
  run DOIT nommer son hôte. *Check :* un magasin qui enregistre un hôte WSL refuse un
  démarrage qui se dit Windows, et le refus nomme WSL.

## L3. Un échec n'est jamais retenté à l'aveugle (R-OG-L3)

- R-OG-L3.1 Après 3 échecs consécutifs d'une étape avec le même texte de résultat, la
  relance automatique DOIT s'arrêter ; l'étape se lit « stopped after 3 identical
  failures », cite le résultat et nomme les causes probables et le remède.
  `--max-retries` reste la borne haute. *Check :* des échecs identiques s'arrêtent à 3 ;
  des échecs différents continuent jusqu'à la borne.
- R-OG-L3.2 Un refus qui ne peut pas changer d'une tentative à l'autre (un modèle
  refusé, un fichier que la console ne fusionne jamais, un hôte différent) NE DOIT PAS
  être retenté. *Check :* chacun des trois termine l'étape dès la première tentative.

## L4. L'agent et le modèle d'une étape se changent avant qu'elle tourne (R-OG-L4)

- R-OG-L4.1 Une étape en échec, arrêtée, incertaine ou en attente DOIT accepter un
  nouvel agent et un nouveau modèle par
  `python -m orchestration retry <run> <step> --agent A --model M` et par la page du
  run (une confirmation qui nomme l'ancien et le nouveau couple). Elle DOIT être
  refusée pendant que l'étape tourne. Chaque changement DOIT être enregistré dans la
  table d'audit avec les deux couples. *Check :* chaque état est permis ou refusé comme
  énoncé ; le magasin n'est jamais modifié à la main. (Si une version l'a déjà livré, le
  vérifier de bout en bout.)

## L5. Un plan est vérifié avant son approbation (R-OG-L5)

- R-OG-L5.1 La vérification du plan DOIT refuser un bloc `acp-tasks` qui donne à une
  tâche un fichier que la console ne fusionne jamais, à deux tâches un même fichier sans
  dépendance, ou à une tâche aucun fichier, et chaque refus DOIT nommer la tâche et le
  fichier. Le plan-review DOIT lire la même fonction. *Check :* trois plans semés sont
  refusés avec ces raisons ; un plan sain passe.
- R-OG-L5.2 La liste de refus DOIT être une seule liste pour la vérification et pour la
  fusion, et la spécification DOIT dire si le dépôt propre de la console en est exempté,
  avec la raison. *Check :* le test lit la liste unique.

## L6. Les modèles et les clients bougent sous la console (R-OG-L6)

- R-OG-L6.1 Chaque carte de fournisseur DOIT montrer « last checked <heure>, client
  version <v> ».
- R-OG-L6.2 Le catalogue de modèles, l'usage et la mise à jour de chaque client installé
  DOIVENT être vérifiés sur les vrais clients de la machine, en lecture seule là où une
  vraie mise à jour s'exécuterait, et la note de tâche DOIT lister, par client, ce qui a
  été vérifié et ce qui ne l'a pas été.

## L7. Une livraison a lieu ou dit exactement pourquoi non (R-OG-L7)

- R-OG-L7.1 Un run dont la livraison a échoué DOIT se lire « completed, delivery
  failed », avec le message git masqué, le commit en attente et la commande exacte pour
  réessayer, dans la liste et sur la page du run.
- R-OG-L7.2 La version DOIT être livrée par la console, et la note de tâche DOIT
  consigner si le push, la fusion `--no-ff`, la branche de version et le tag ont été
  faits.

## L8. Une requête se retrace (R-OG-L8)

- R-OG-L8.1 La page Launch DOIT montrer, avant la confirmation, la taille de la requête
  saisie et une courte empreinte ; la page du run DOIT montrer l'empreinte de la requête
  qu'il exécute. Une requête refusée pour sa taille DOIT nommer la limite et sa valeur.
  *Check :* des requêtes de 8 Ko, 60 Ko et 64 Kio plus un octet.

## L9. Le GUI diagnostique un run (R-OG-L9)

- R-OG-L9.1 La page du run et celle de l'étape DOIVENT porter une section « What is
  happening », construite par une seule fonction à partir de ce que la console enregistre,
  en lecture seule, masquée et bornée en taille.
- R-OG-L9.2 Pour une étape en cours, elle DOIT donner : le worker (L1.1), la session, le
  temps depuis la dernière activité et ce qu'elle était, les tentatives avec leur issue
  (« 7 attempts: 6 failed on T0-spec, 1 running since 01:23 »), le sens de chaque colonne
  « not finished » ou « not recorded », les commits faits sur la branche de tâche depuis
  le début de l'étape, les fichiers modifiés non commités, et ce qu'attend l'étape
  suivante.
- R-OG-L9.3 Pour une étape en échec ou incertaine, elle DOIT donner la chaîne des causes,
  chaque maillon citant l'enregistrement d'où il vient : ce qui a échoué, quelle tâche, le
  texte du résultat, si le transcript de la tâche montre que le travail est fait et que
  seul le résultat structuré manque, si l'échec se répète à l'identique (L3), et l'unique
  action qui suit. Quand la cause n'est pas établie, elle DOIT le dire et nommer ce qui a
  été écarté.
- R-OG-L9.4 Pour un plan à tâches déclarées, elle DOIT dire pourquoi elles tournent en
  série ou en parallèle, quelle tâche bloque laquelle, et toute tâche qui ne pourra jamais
  être fusionnée (L5). *Check (L9) :* des runs semés — en cours, en échec avec travail
  fait, en échec sans travail, worker disparu, incertain — lisent la même section depuis
  la page servie, et une capture de chacun est lue.

## L10. Une livraison faite hors de la console est enregistrée (R-OG-L10)

*Intégrée à la spécification de travail en v2.9.10 : R-OG-97.1 and R-OG-97.2 (`spec/orchestrator_gui.fr.md`, section 97).*

- R-OG-L10.1 Quand `python -m orchestration deliver` (ou tout autre chemin) achève la
  livraison de la branche d'un run, le run DOIT quitter l'état « completed, delivery
  failed » et effacer son erreur de livraison, pour que la liste et la page du run ne
  disent jamais qu'une livraison a échoué alors que la fusion est sur la branche par
  défaut. La console DOIT aussi vérifier, quand elle montre un run dans cet état, si le
  commit en attente est déjà un ancêtre de `origin/<défaut>`, et le dire (« delivered by
  hand at <heure> »). *Check :* un run semé en échec dont le commit est fusionné se lit
  « completed, delivered » avec le commit de fusion ; celui dont le commit n'est pas
  fusionné garde l'échec et sa commande de reprise.

## L11. Une étape en lecture seule ne laisse jamais la livraison bloquée (R-OG-L11)

*Intégrée à la spécification de travail en v2.9.10 : R-OG-98.1 and R-OG-98.2 (`spec/orchestrator_gui.fr.md`, section 98).*

- R-OG-L11.1 Les fichiers de rapport que les étapes `review` et `validate` écrivent sous
  `docs/plans/` (run-`<id>`-review.md, run-`<id>`-validate.md) DOIVENT être commités sur
  la branche de tâche par la console une fois l'étape passée, parce que ces étapes
  tournent en lecture seule et que leur git est refusé. Une livraison NE DOIT PAS échouer
  pour eux. *Check :* une étape de revue factice qui écrit son rapport sans pouvoir
  commiter laisse un arbre propre et une livraison qui réussit.
- R-OG-L11.2 Quand l'arbre est encore sale à la livraison, le refus DOIT lister les
  fichiers, dire quelle étape a écrit chacun, et proposer l'unique commande qui les
  commite. *Check :* un arbre sale semé affiche les fichiers et la commande.

## L12. Le bloc de tâches est décrit une fois, avec un exemple (R-OG-L12)

*Intégrée à la spécification de travail en v2.9.10 : R-OG-95.1 to R-OG-95.3 (`spec/orchestrator_gui.fr.md`, section 95).*

- R-OG-L12.1 Tout endroit qui dit à un modèle d'écrire le bloc `acp-tasks` (les prompts
  du plan et du plan-review, `agents/developer.md`, `agents/team_lead.md`) DOIT porter un
  exemple littéral, issu d'une constante unique, et la spécification DOIT dire ce que
  l'analyseur accepte : une liste JSON nue d'objets tâche, ou `{"tasks": [ ... ]}` sans
  autre clé. *Check :* un test échoue si un endroit n'a pas l'exemple ou si l'exemple ne
  s'analyse pas.
- R-OG-L12.2 La console DOIT lancer l'analyseur et la vérification de couverture sur le
  plan avant d'accepter le résultat d'un plan-review, et le refus exact DOIT être placé
  devant le modèle à la reprise. Après 3 échecs identiques, l'étape DOIT s'arrêter
  (R-OG-L3.1). *Check :* un modèle factice qui écrit toujours la mauvaise forme reçoit un
  texte de refus et s'arrête à 3.

## L13. L'usage est une valeur ou une raison, d'une seule fonction, partout (R-OG-L13)

*Intégrée à la spécification de travail en v2.9.10 : R-OG-96.1 to R-OG-96.5 (`spec/orchestrator_gui.fr.md`, section 96).*

- R-OG-L13.1 Tout endroit qui montre ou lit un usage (la page Providers et ses détails,
  la page Launch, l'en-tête, la liste des runs, la page du run, la page Ollama, la
  carte, Consult, les routes JSON et la CLI) DOIT appeler l'unique fonction d'usage.
  *Check :* un balayage du code échoue quand un endroit met un usage en forme lui-même.
- R-OG-L13.2 Pour chacun de claude, codex, agy, vibe et ollama, la console DOIT lire la
  source propre du client sur la machine, enregistrer la source et la version du client,
  et renvoyer une valeur (pourcentage utilisé, fenêtre, date de remise à zéro, nom du
  plan, état du pay-as-you-go) ou une raison en une phrase (« this client reports no
  usage », « not installed », « not signed in », « the source could not be read: <quelle,
  pourquoi> », « older than <durée> »), jamais une ligne vide. *Check :* des fixtures de
  chaque client dans chaque état ; un test de page servie par endroit.
- R-OG-L13.3 Chaque lecture DOIT montrer son âge et se rafraîchir sur Test et sur « Read
  usage » ; une lecture de plus d'un jour DOIT le dire ; une fenêtre épuisée DOIT montrer
  la date de remise à zéro dans le fuseau de l'opérateur et ce que la console en fait.

## L14. Un tour développeur énonce son format OUTCOME et son absence ne perd pas la tâche (R-OG-L14)

- R-OG-L14.1 Tout prompt qui demande une ligne OUTCOME à un agent (développeur,
  résolution de conflit, tout rôle) DOIT énoncer la ligne exacte, `OUTCOME: {"ok": true,
  "summary": "<une phrase>"}`, avec un exemple, depuis une constante partagée. *Check :* un
  scan échoue quand un prompt dit « OUTCOME » sans cette constante.
- R-OG-L14.2 Quand le tour d'une tâche déclarée échoue seulement par « did not return a
  structured result. » et que son worktree contient des changements ou des commits en
  avance sur la branche de tâche, la console DOIT poursuivre vers commit, fusion et portes,
  qui tranchent ; sans travail elle DOIT échouer la tâche comme avant. *Check :*
  `tests/test_task_outcome_format.py`.
- R-OG-L14.3 La table des tâches DOIT montrer l'agent de l'étape, pas le type du run.
  *Preuve :* runs 804a21a90a58 (17 tentatives échouées, claude) et e3e23116f488 (mistral a
  écrit `OUTCOME: P1 complete ...` après un travail correct).

## Acceptation de la version

Chaque leçon est livrée ou expliquée avec sa clause ; la section « Lessons learned » de
`docs/team-workflow.md` liste chaque leçon, sa preuve (run, tentative, message) et la
clause qui la couvre ; la suite complète est verte sur Windows et WSL au commit final ;
les captures de L1, L2, L3, L4, L8 et L9 sont lues et décrites dans la note de tâche.
