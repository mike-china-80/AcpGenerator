# CLI d'achat web — miroir lisible par un humain (français)

> Derived from old_spec/achat-web-cli.spec — le fichier .spec est l'unique autorité ;
> ce miroir n'énonce aucune règle que le .spec n'énonce pas.

## Ce que c'est

Une application en ligne de commande où l'utilisateur décrit un besoin d'achat
en langage naturel. Un agent basé sur Mistral planifie et pilote la recherche
sur le web, analyse les fiches techniques des produits, compare les offres, puis
propose (et exécute après validation humaine) l'achat sur un site e-commerce. Le
résultat est présenté en console et sous forme de page HTML statique autonome.

## Objectifs

- Recherche de produits à partir d'une intention en langage naturel.
- Analyse des fiches techniques avec une note sur 5 étoiles justifiée, par
  produit.
- Comparaison structurée des offres (prix, vendeur, délai, avis, note).
- Rapport HTML statique autonome (ouverture via `file://`, sans serveur).
- Préparation du panier et passage de commande avec confirmation humaine
  systématique avant tout paiement.
- Testable de bout en bout sans clé API Mistral (provider mock).

## Hors périmètre V1

- Paiement entièrement automatisé sans validation humaine.
- Comptes multi-utilisateurs, application mobile, rapport hébergé, sites à
  authentification forte.

## Architecture en une image

```mermaid
flowchart LR
  CLI --> Orchestrateur --> LLM[agent Mistral - planifie, note, décide]
  Orchestrateur --> Moteur[moteur déterministe - http, extracteurs, offres]
  Moteur --> Action[panier, checkout - garde-fou humain]
  Orchestrateur --> Rapport[rapport HTML statique]
```

Le LLM décide et note ; le code exécute. Aucune action d'achat ne part d'une
sortie LLM non validée.

## Où sont les règles

Toutes les clauses normatives et critères d'acceptation sont dans
[old_spec/achat-web-cli.spec](achat-web-cli.spec). Le monitoring et le contrôle des
runs de ce CLI sont spécifiés dans [old_spec/monitoring.spec](monitoring.spec) ;
l'interface web/Docker au-dessus de l'ACP est hors périmètre, la section 2 de
la Part A de [old_spec/acpgen_and_monitor.spec](acpgen_and_monitor.spec)
n'admettant aucun écouteur réseau hormis la GUI locale de monitoring L5.
