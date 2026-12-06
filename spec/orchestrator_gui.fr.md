# Orchestrator GUI — miroir lisible par un humain (français)

> Derived from spec/orchestrator_gui.spec — le fichier .spec est l'unique
> autorité ; ce miroir n'énonce aucune règle que le .spec n'énonce pas.

## Ce que c'est

Une interface web, servie depuis un conteneur Docker, pour piloter le flux des
runs de l'ACP (agent control plane) et les profils des agents dans `agents/`.
Elle remplace l'idée initiale d'une fenêtre tkinter locale.

## Ce qu'on peut faire avec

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

## Comment ça tourne

`docker build` depuis le Dockerfile à côté de la spec, puis `docker run` avec
l'état de la console monté en lecture seule et le port publié sur la boucle
locale uniquement (`127.0.0.1`). Un bind non-loopback est refusé. Aucun secret
n'entre dans l'image ni dans son environnement. Arrêt propre sur SIGTERM.


## Où sont les règles

Toutes les clauses normatives, tables de routes, IDs d'exigences (`R-OG-*`) et
critères d'acceptation sont dans [spec/orchestrator_gui.spec](orchestrator_gui.spec)
(composant v1.2). Voir aussi [spec/monitoring.spec](monitoring.spec) pour
l'ensemble des fonctionnalités de monitoring exposées en HTTP, et
[AGENTS.md](../AGENTS.md) pour le flux de l'équipe et le pin du blob.
