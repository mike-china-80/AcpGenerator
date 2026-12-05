# Spécifications — Monitoring et observabilité de la CLI d'achat web

Ce document spécifie le programme de monitoring embarqué dans la CLI d'achat web (`achat-web-cli.spec`). Il reprend les patterns du programme de monitoring existant du projet (cf. `docs/monitoring.md`) appliqués aux exécutions de la CLI d'achat.

## 0. Règle de priorité sur les choix techniques et UX

Pour tout choix de **technologie client** et tout choix **UX** (interface, présentation, accessibilité) couvert par ce document, les propositions du **Product Designer (UX)** et de l'**Architect** ont **priorité sur le texte de cette spec**. Quand une proposition UX ou Architect entre en conflit avec une section de ce document, la proposition du spécialiste l'emporte et la spec est amendée en conséquence (la version amendée devient la plus récente, donc la vérité — cf. règle « la plus récente fait foi » du team_lead). Les choix retenus sont documentés dans la doc par le Documentalist.

## 1. Vision

Chaque exécution de la CLI d'achat est un *run* traçable : état persisté, transcripts des échanges avec le modèle, logs, et commandes d'inspection/contrôle. Le monitoring est read-only par défaut ; toute action mutante exige une confirmation opérateur séparée.

## 2. État et stockage

- Tout l'état console vit dans un répertoire git-ignoré `.achat-cli/` à la racine du projet : état SQLite des runs, transcripts JSONL, rapports générés.
- Transcripts stockés sous `.achat-cli/transcripts/<run>/<etape>/<tentative>.jsonl`.
- Écriture des transcripts en best-effort : un échec de capture ne fait jamais échouer l'exécution.
- Redaction par pattern à l'écriture : `password|token|secret|…` → `***REDACTED***`.
- Permissions `0600` sur les fichiers de transcripts.

## 3. Sous-commandes de monitoring

| Commande | Rôle |
| --- | --- |
| `achat runs list` | Liste tous les run IDs avec type, intention et date de création. |
| `achat status RUN_ID` | État one-shot du run et de chaque étape (statut, tentative, horodatage). |
| `achat status RUN_ID --watch` | Rafraîchi chaque seconde ; à utiliser dans un second terminal pendant un run. |
| `achat show RUN_ID ETAPE` | Historique des tentatives d'une étape : statut, horodatages, résultat complet. |
| `achat transcript RUN_ID [--raw] [--last N]` | Timeline de la capture du run ; `--raw` imprime le JSONL redacté stocké ; `--last N` limite la sortie. |
| `achat stop RUN_ID` | Demande l'arrêt au prochain jalon (interruption propre de l'agent LLM). |
| `achat resume RUN_ID` | Reprend un run arrêté depuis la première étape inachevée. |
| `achat retry RUN_ID ETAPE` | Relance une étape en nouvelle tentative, invalide les résultats aval. |
| `achat rotate-transcripts [--max-bytes N] [--dry-run]` | Gzip les transcripts dépassant la limite (10 MiB par défaut) en `.jsonl.N.gz` et tronque le fichier live ; `--dry-run` ne fait que rapporter. |

## 4. Tokens de contrôle à deux phases

- `achat issue-token RUN_ID {stop,resume,retry} [--etape ETAPE] [--ttl 300]` : phase 1, imprime un token à usage unique dont le sha256 est stocké.
- Les actions mutantes (`stop`/`resume`/`retry`) n'acceptent le token que s'il est valide, inutilisé et non expiré.
- Sans token, les actions mutantes sont refusées et renvoient vers la CLI : aucune action mutante n'est déclenchée sans confirmation opérateur séparée.

## 5. Logs et codes de sortie

- Fichier `achat.log` dans le répertoire de travail (niveau INFO, DEBUG avec `--verbose`) ; la console affiche WARNING+ sauf en `--verbose`. Git-ignoré.
- Code de sortie `0` en cas de succès (effets durables), `1` avec un message `ERROR: …` sanitizé en cas d'échec.
- Les messages d'erreur ne contiennent jamais de chemins locaux ni de credentials.

## 6. GUI de monitoring locale (optionnel)

- `achat monitor [--interval SECONDES]` : fenêtre tkinter locale (stdlib uniquement).
- Liste live des runs, statut par run, visionneuse de transcript avec tail live (équivalent `tail -f`, plafond 1000 lignes, réinitialisé à la rotation, redaction à la lecture).
- Polling read-only, aucun listener réseau, aucune interface web.
- La seule action mutante (interruption d'un run géré par la console) passe derrière une boîte de confirmation modale (`default="no"`).
- Cible accessibilité WCAG 2.2 AA : utilisable au clavier (F5 rafraîchir, Ctrl+I interrompre).
- **Exécution distante obligatoire** : le client GUI doit pouvoir tourner (a) sous **WSL** (WSLg, DISPLAY fourni par Windows) et (b) en **SSH avec X11 forwarding** (`ssh -X` / `ssh -Y`, `DISPLAY=localhost:10.0` typique). Le client utilise simplement la variable `DISPLAY` de l'environnement ; aucune hypothèse d'affichage local n'est faite. Aucun serveur X embarqué, aucune interface web.
- **Windows natif obligatoire** : le client GUI doit aussi tourner en natif sur Windows (tkinter utilise l'affichage Windows natif, aucune variable `DISPLAY` requise ; `SYSTEMROOT`/`SYSTEMDRIVE`/`USERPROFILE`/`APPDATA`/`LOCALAPPDATA`/`COMSPEC`/`PATHEXT` sont dans l'env allowlist de la sandbox).
- Sortie `1` avec `Error: …` si tkinter ou l'affichage est indisponible (DISPLAY absent ou injoignable sous Linux/WSL/SSH, session Windows sans bureau), sans tentative de fallback réseau.

## 7. Serveur MCP (optionnel)

- `achat mcp` : serveur MCP stdio (JSON-RPC 2.0 newline-delimited, stdlib uniquement).
- Outils read-only exposés : `runs_list`, `status`, `show`, `transcript`.
- Les outils mutants (`stop`/`resume`/`retry`) exigent un token deux phases valide (cf. §4) ; sans token ils sont refusés avec `isError: true` et un renvoi vers la CLI.

## 8. Tests (sans auth, sans réseau)

- Redaction des transcripts : patterns sensibles remplacés par `***REDACTED***`, y compris en `--raw`.
- Permissions `0600` sur les fichiers de transcripts.
- Rotation des transcripts (gzip + troncature, `--dry-run`).
- Refus des actions mutantes sans token valide / avec token expiré ou déjà utilisé.
- Codes de sortie `0`/`1` et messages d'erreur sanitizés (aucun chemin local, aucun credential).
- Rendu du tail live du monitoring (plafond 1000 lignes, réinitialisation à la rotation).
