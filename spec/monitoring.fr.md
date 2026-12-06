# Monitoring achat — miroir lisible par un humain (français)

> Derived from spec/monitoring.spec — le fichier .spec est l'unique autorité ;
> ce miroir n'énonce aucune règle que le .spec n'énonce pas.

## Ce que c'est

Le programme de monitoring du CLI d'achat web `achat` (composant v1.16, partie C
de l'autorité de release). Chaque exécution du CLI `achat` est un run traçable :
état persisté, transcripts redactés, logs et commandes d'inspection/contrôle.

## Ce qu'on peut faire

- **Surveiller** : `achat runs list`, `achat status RUN_ID [--watch]`,
  `achat show RUN_ID STEP`, `achat transcript RUN_ID [--raw] [--last N]`.
- **Contrôler** (mutant, protégé par token) : `achat issue-token RUN_ID
  {stop,resume,retry}` puis `achat stop|resume|retry RUN_ID --token …`. Sans
  token valide, inutilisé et non expiré, l'action est refusée.
- **Maintenir** : `achat rotate-transcripts [--max-bytes N] [--dry-run]` gzippe
  les transcripts trop gros.
- **GUI** : `achat monitor` — fenêtre tkinter locale (polling lecture seule,
  suivi en direct, WCAG 2.2 AA, WSL/SSH-X11/Windows natif, modale
  `default="no"` pour la seule action mutante).
- **MCP** : `achat mcp` — serveur stdio JSON-RPC, outils lecture seule
  (`runs_list`, `status`, `show`, `transcript`) ; les outils mutants exigent un
  token.


## Où sont les règles

Toutes les clauses normatives et leurs checks sont dans
[spec/monitoring.spec](monitoring.spec). L'interface web/Docker qui expose les
mêmes fonctionnalités en HTTP est spécifiée dans
[spec/orchestrator_gui.spec](orchestrator_gui.spec).
