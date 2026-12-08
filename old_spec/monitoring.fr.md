# Monitoring achat — miroir lisible par un humain (français)

> Derived from old_spec/monitoring.spec — le fichier .spec est l'unique autorité ;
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

## Règles de sûreté

L'état vit dans `.achat-cli/` (ignoré par git : SQLite + transcripts JSONL,
`0600`, redaction par motif à l'écriture). Le monitoring est lecture seule par
défaut ; logs dans `achat.log` ; sortie `0` en cas de succès, `1` avec un
`Error: …` assaini.

## Où sont les règles

Toutes les clauses normatives et leurs checks sont dans
[old_spec/monitoring.spec](monitoring.spec). Le composant web de l'orchestrateur est la partie D de
[acpgen_and_monitor.spec](acpgen_and_monitor.spec), un brouillon non en
vigueur ; ses miroirs lisibles sont
[orchestrator_gui.md](../spec/orchestrator_gui.md) et
[orchestrator_gui.fr.md](../spec/orchestrator_gui.fr.md).
