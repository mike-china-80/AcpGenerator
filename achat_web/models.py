"""The two key sets, the nine step names and the document schema version.

These are the carriers ``AC-15`` and ``AC-07`` measure, and ``DV-36`` forbids
stating either set as a count: both are enumerated here, once, and the
specification enumerates the same names.

``OFFER_FIELDS`` is the fourteen-name offer key set of ``DBA-28`` - request
section 10's ten keys after the renames (``prix`` becomes ``prix_cents``,
``note_sur_5`` becomes ``note``) plus ``offre_id``, ``delai_jours``, ``avis`` and
``mode_livraison``. The delivery mode is a per-offer code, never prose and never
derived from ``delai_jours``.

``JSON_KEYS`` is the eleven-name document key set of ``DV-35`` and ``D-108``.
Four keys the request's model carries are deliberately **absent**: the intention,
the two confirmation booleans and the report path. The intention reaches the
report and the transcript, never the stored envelope, because the envelope is
redacted on the object graph and a free-text intention is the one field a user
can fill with anything; both confirmations are false on every path by rule, so a
stored copy would only assert what the guard already proves; and the report path
is a local filesystem location, which no stored document carries.
"""

#: The document schema version, distinct from the store's ``USER_VERSION``: this
#: is the version of the emitted document's shape, and it moves when a key moves.
SCHEMA_VERSION = 1

#: The nine steps of one purchase run, in pipeline order, as `D-64` pins them -
#: `criteria`, `plan`, `fetch`, `normalize`, `extract`, `rank`, `confirm`, `pay`,
#: `report`. The tuple is the run record's step vocabulary, so it is quoted from
#: the decision rather than invented here, and `pay` keeps its name across the
#: whole increment set (`DV-32`): it records the read outcome of gate 2 and
#: constructs nothing.
STEP_NAMES = (
    "criteria",
    "plan",
    "fetch",
    "normalize",
    "extract",
    "rank",
    "confirm",
    "pay",
    "report",
)

#: The fourteen offer names of ``DBA-28``, sorted.
OFFER_FIELDS = (
    "avis",
    "delai_jours",
    "devise",
    "disponibilite",
    "fiche_technique",
    "justification_note",
    "mode_livraison",
    "note",
    "offre_id",
    "prix_cents",
    "score",
    "titre",
    "url",
    "vendeur",
)

#: The eleven document names of ``DV-35``.
JSON_KEYS = (
    "schema_version",
    "dry_run",
    "phase",
    "statut",
    "motif_echec",
    "criteres",
    "offres",
    "recommandation",
    "offre_confirmee_id",
    "rang_confirme",
    "mode_livraison",
)

#: The recommendation's own two-name key set, pinned beside the document's.
RECOMMENDATION_FIELDS = ("recommandation_offre_id", "justification")

#: The closed delivery-mode domain of ``DBA-28``, plus ``None`` for an offer whose
#: page states no delivery mode at all.
MODE_LIVRAISON_CODES = ("standard", "express", "pickup", "unspecified")

#: The four document keys that are absent on purpose, with the reason stated in
#: this module's docstring (``DV-36``).
ABSENT_DOCUMENT_KEYS = (
    "intention",
    "confirmation_utilisateur",
    "confirmation_paiement",
    "rapport_html",
)
