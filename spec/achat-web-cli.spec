# Spécifications — CLI d'achat web pilotée par modèle (Mistral)

## 1. Vision

Application en ligne de commande qui permet à un utilisateur de décrire un besoin d'achat en langage naturel. Un agent basé sur un modèle Mistral planifie et pilote la recherche sur le web, analyse les fiches techniques des produits, compare les offres, et propose (puis exécute sur validation humaine) l'achat sur un site e-commerce. Le résultat est présenté à la fois en console et sous forme d'une **page web statique autonome** (sans serveur web).

## 2. Objectifs

- Recherche de produits sur le web à partir d'une intention exprimée en langage naturel.
- **Analyse des fiches techniques** de chaque produit retenu, avec attribution d'une **note sur 5 étoiles (*****)** justifiée par le modèle.
- Comparaison structurée des offres (prix, vendeur, délai, avis, note technique).
- Génération d'un **rapport HTML statique** (fichier autonome, ouvrable dans n'importe quel navigateur via `file://`, sans serveur web).
- Préparation du panier et passage de commande avec confirmation humaine systématique avant tout paiement.
- Fonctionnement testable de bout en bout sans clé API Mistral (mode mock).

## 3. Hors périmètre (V1)

- Paiement entièrement automatisé sans validation humaine.
- Gestion de comptes utilisateurs multi-utilisateurs.
- Application mobile / interface graphique native.
- Hébergement du rapport HTML sur un serveur web (le rapport est un fichier statique local).
- Achats sur sites nécessitant une authentification forte (ex: banques) — hors scope.

## 4. Architecture

```
CLI (typer)
   │
   ▼
Orchestrateur (boucle agent)
   │  ┌──────────────────────────────┐
   │  │ Agent LLM (Mistral API)      │── provider interchangeable (mock en test)
   │  │ - planification des étapes   │
   │  │ - analyse des fiches tech.   │
   │  │ - note ***** + justification │
   │  │ - décision de sélection      │
   │  └──────────────────────────────┘
   ▼
Moteur d'exécution déterministe
   - client HTTP / scraping (httpx + selectolax ou Playwright si JS requis)
   - extracteurs par site (Amazon, Cdiscount, autres via connecteurs)
   - extraction des fiches techniques (spécifications produit)
   - normalisation des offres (JSON Schema)
   ▼
Couche action
   - ajout au panier, checkout (avec garde-fou humain)
   ▼
Générateur de rapport
   - rendu d'une page HTML statique autonome (CSS inline, zéro dépendance externe)
```

### Principes

- **Séparation décision / exécution** : le LLM décide et note, le code exécute. Aucune action d'achat ne part d'une sortie LLM non validée.
- **Provider LLM interchangeable** : interface `LLMProvider` avec implémentations `MistralProvider` (production) et `MockProvider` (tests, sans auth).
- **Tolérance au scraping** : les extracteurs sont isolés par site ; un site cassé ne bloque pas les autres.
- **Rapport statique** : un seul fichier `.html` autonome, ouvrable hors ligne, sans serveur.

## 5. Rôle du modèle (agent Mistral)

Le modèle intervient à cinq endroits :

1. **Compréhension du besoin** : transformer "je veux un aspirateur robot pas cher pour grand appartement" en critères structurés (catégorie, budget max, critères prioritaires).
2. **Planification** : décider quelles sources interroger et dans quel ordre.
3. **Analyse des fiches techniques** : pour chaque produit retenu, lire la fiche technique extraite (puissance, autonomie, capacité, dimensions, etc.) et attribuer une **note sur 5 étoiles (*****)** accompagnée d'une justification textuelle. La note reflète l'adéquation du produit aux critères de l'utilisateur, pas seulement sa qualité intrinsèque.
4. **Interprétation** : face aux offres brutes, produire une comparaison notée (prix, vendeur, note *****) et un choix recommandé justifié.
5. **Génération d'actions** : produire la séquence d'actions d'achat (produit + vendeur + mode de livraison), soumise à confirmation.

## 6. Interface CLI

```
achat "<intention en langage naturel>" [options]

Options :
  --budget MAX          prix maximum TTC
  --vendeur NOM         restreindre à un vendeur
  --sources N           nombre max de sources interrogées (défaut 5)
  --dry-run             recherche + recommandation sans aucune action d'achat
  --yes                 valide automatiquement la recommandation (hors paiement)
  --format json|table   sortie console structurée ou lisible
  --rapport CHEMIN      génère le rapport HTML statique à l'emplacement donné
                        (défaut : ./rapport-<horodatage>.html)
  --no-rapport          désactive la génération du rapport HTML
```

Exemples :

```
achat "aspirateur robot silencieux pour 100m2" --budget 350 --dry-run
achat "écouteurs bluetooth ANC" --format json --rapport rapport.html
```

## 7. Flux nominal

1. L'utilisateur saisit son intention.
2. Le LLM traduit l'intention en critères structurés.
3. L'orchestrateur interroge les sources (extracteurs web) en parallèle.
4. Les offres sont normalisées et dédupliquées.
5. Pour chaque offre retenue (top N), extraction de la **fiche technique** puis analyse par le LLM : **note ***** + justification**.
6. Le LLM produit un classement comparatif (incluant les notes *****) + une recommandation justifiée.
7. L'utilisateur confirme (ou modifie) la recommandation.
8. L'app exécute l'ajout au panier puis demande une **confirmation explicite séparée** avant le paiement.
9. Génération du **rapport HTML statique** : intention, critères, tableau comparatif des offres avec notes *****, recommandation, statut de la commande.

## 8. Rapport HTML statique (sans serveur web)

- Un seul fichier `.html` autonome : CSS inline dans `<style>`, aucune ressource externe (pas de CDN, pas de font externe, pas de JS requis).
- Ouverture directe via `file://` dans Chrome/Firefox/Safari/Edge.
- Contenu : en-tête (intention, date, budget), critères retenus, tableau comparatif des offres (titre, prix, vendeur, disponibilité, **note ***** avec étoiles rendues en caractères ★/☆**, justification de la note), recommandation mise en évidence, statut final.
- Le rendu est déterministe (mêmes données → même HTML), testable par comparaison de fixtures.

## 9. Authentification (différée)

- **Pendant le développement et les tests** : aucun appel réel à l'API Mistral. `MockProvider` renvoie des réponses déterministes (y compris des notes ***** mockées). Aucune clé requise. Variable `MISTRAL_API_KEY` non nécessaire.
- **En production (quand le produit sera prêt)** : `MISTRAL_API_KEY` lu depuis l'environnement ou un fichier `.env` (non commité). Aucun secret en dur dans le code.
- Le provider actif est choisi par variable d'environnement : `ACHAT_LLM_PROVIDER=mock|mistral` (défaut `mock` tant que la clé n'est pas fournie).

## 10. Modèle de données

```json
{
  "intention": "...",
  "criteres": { "categorie": "...", "budget_max": 350, "priorites": ["prix", "autonomie"] },
  "offres": [
    {
      "titre": "...",
      "prix": 299.99,
      "devise": "EUR",
      "vendeur": "...",
      "url": "...",
      "disponibilite": true,
      "fiche_technique": { "autonomie_min": 120, "niveau sonore_db": 65, "surface_max_m2": 150 },
      "note_sur_5": 4.5,
      "justification_note": "Bonne autonomie pour 100m2, mais bruyant le soir.",
      "score": 0.92
    }
  ],
  "recommandation": { "offre_id": "...", "justification": "..." },
  "confirmation_utilisateur": false,
  "confirmation_paiement": false,
  "rapport_html": "rapport-2025-01-01.html",
  "statut": "recommande | confirme | commande | echec"
}
```

Contraintes : `note_sur_5` est un nombre entre 0 et 5 (pas de 0.5) ; `justification_note` non vide ; `fiche_technique` contient au minimum les champs pertinents pour la catégorie.

## 11. Sécurité et conformité

- Confirmation humaine obligatoire avant toute action financière.
- Jamais de stockage de credentials bancaires par l'app.
- `robots.txt` respecté ; rate limiting par domaine ; User-Agent identifiable.
- Secrets uniquement via variables d'environnement.
- Logs : aucune donnée de paiement, URLs et décisions tracées.
- Le rapport HTML ne contient pas de secrets ni de données de paiement.

## 12. Tests (sans auth)

- Tests unitaires du `MockProvider` (y compris notes ***** déterministes), de la normalisation des offres et du calcul des notes.
- Tests du rendu HTML statique : comparaison avec fixtures (HTML identique pour mêmes données), vérification de l'absence de ressources externes, validation que les étoiles ★/☆ sont présentes.
- Tests d'intégration du flux complet en `dry-run` avec fixtures HTML enregistrées (pas de réseau).
- Test de garde-fou : vérifier qu'aucun paiement n'est tenté sans `confirmation_paiement=true`.
- Tests du CLI (parsing des arguments, `--rapport`, `--no-rapport`, formats de sortie).

## 13. Stack proposée

- **Langage** : Python 3.11+
- **CLI** : typer
- **HTTP/scraping** : httpx + selectolax (Playwright en fallback pour sites JS)
- **LLM** : client officiel `mistralai` (production), mock interne (tests)
- **Rapport HTML** : génération par template Python (string.Template ou Jinja2 en rendu inline), zéro dépendance externe dans le HTML produit
- **Tests** : pytest + respx (mock HTTP) + fixtures
- **Qualité** : ruff, mypy

## 14. Critères d'acceptation V1

- `achat "..." --dry-run` fonctionne de bout en bout sans clé API et sans réseau réel (fixtures).
- Chaque offre retenue a une **note sur 5 étoiles avec justification** produite via le provider (mock en test).
- Un **fichier HTML statique autonome** est généré par défaut, ouvrable via `file://`, avec tableau comparatif et étoiles ★/☆.
- Le classement produit une recommandation justifiée.
- Aucune action d'achat n'est exécutée sans confirmation explicite.
- Passage en provider `mistral` possible par simple variable d'environnement, sans changement de code.

## 15. Références

- Le monitoring et l'observabilité de la CLI sont spécifiés séparément dans [monitoring.spec](monitoring.spec).
