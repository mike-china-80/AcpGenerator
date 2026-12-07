# Spec achat_web — the `achat` web-purchase component (V1)

| Key | Value |
| --- | --- |
| Component version | v1.0 |
| Date | 2026-12-07 |
| Deliverable | The `achat_web` package: a model-driven web-purchase command-line tool, V1, fixture-only path |
| Environment | DEV |

This file is the single live text of the `achat` web-purchase component. It is
reached from `spec/acpgen_and_monitor.spec` section 11.4, and it states every
clause of the component's behaviour; the release authority states none of them.
It carries a `Component version` row and no release-version row, because the
release version has exactly one home and this file is not it.

The component's monitoring and observability clauses live in exactly one text,
`spec/monitoring.spec`; no clause of that behaviour is repeated here, and no
item below governs it.

Each item below carries one RFC 2119 keyword and one `*Check:*` line. An item is
read as a whole: its identifier is stable, its check is the measurement that
fails when the item is broken, and a check whose subject does not exist yet
reads `Not Tested` rather than a pass. The families are the ten seats of the
plan's section 8.2, in its order.


### 1 Requirements

**AW-R-30 (the key sets are pinned literals).** The purchase document's two key sets SHALL be pinned once to enumerated literals — eleven top-level document names and fourteen offer names — and a set verified only against a constant the implementation itself defines is not a pin.
*Check:* `python -m unittest discover -s tests -t tests -p "test_web_console.py" -k Formats` → both equalities hold in both directions on a produced document and on a produced offer, with a twelfth document name and a fifteenth offer name each reddening; a set read from the module under test reddens.

**AW-R-32 (an unauthorised departure is asked, not taken).** A departure from a request clause that no recorded decision and no operator answer authorises SHALL be raised as a written operator question before the plan is submitted.
*Check:* `grep -c 'DEV-WEB-1\|DEV-WEB-2\|DEV-WEB-3\|DEV-WEB-4' docs/plans/achat-web-cli-intake.md` equals the count of those rows carrying a non-empty authorisation cell and a reopen condition, so the difference is 0; a departure row added without an authorising decision reddens.

**AW-R-33 (published trace matrix).** Every acceptance check SHALL cite the request clause whose behaviour it verifies, and every request acceptance criterion and named request clause carries at least one owning check in the published trace matrix.
*Check:* `python -m unittest discover -s tests -t tests -p "test_achat_web_spec.py"` → the row universe is asserted non-empty first and every unit of request §5, §6, §7, §10 and §14 is claimed by at least one row; a unit matched by no row reddens.

**AW-R-34 (the consignment register carries the recommendation).** A post-implementation recommendation that no released requirement covers SHALL be consigned forward as one `CR-nn` item of the release authority's consignment register, through that register's own six-field set; an item missing a field is not consigned and no item outlives its expiry.
*Check:* `python -m unittest discover -s tests -t tests -p "test_spec_truthup.py"` → the register heading occurs once, its field column equals exactly the six declared names, and the region holds zero items and zero evidence cells; a seventh field name or a planted item reddens.

**AW-R-35 (the next release line is opened, not extended).** The work SHALL open the next release line: the release document, the authority's release-version row, the pinned literal and the predicate that reads the document move in one landing, and no capability is added to the published line.
*Check:* `python -m unittest discover -s tests -t tests -p "test_release_docs.py"` → the number `delivery.spec_release('.')` returns names a file present under `docs/releases/`, exactly one release-version row exists under `spec/`, and a document no predicate reads reddens.

**AW-R-36 (one written row per reserved capability).** Each reserved capability SHALL be signed as one written row with a unique identifier, one owner, one reopen condition and one dated UTC instant, restated cell-identically in the task note and in the release document; an identifier a published carrier already holds is not reused.
*Check:* `python -m unittest discover -s tests -t tests -p "test_web_reservations.py" -k Rows` → four reservation rows, owners drawn from the two permitted roles, four full `YYYY-MM-DDTHH:MM:SSZ` instants, and no identifier reused from a published carrier; a bare date, an empty owner or a duplicated identifier reddens.

**AW-R-37 (every component specification has one owner).** Every file under `spec/` that carries a component-version row and no release-version row SHALL have exactly one accountable owner named by `AGENTS.md`, extending the monitoring component's rule and never replacing it.
*Check:* `python -m unittest discover -s tests -t tests -p "test_web_ownership.py" -k Predicate` → zero unnamed component specifications, with the set derived from the file enumeration rather than typed; deleting either owner row reddens.

**AW-R-38 (recorded pages live in their own subtree).** Recorded fixture pages SHALL live in their own subtree, read-only to agents, one provenance row per file, disjoint from the synthetic canon.
*Check:* `find tests/fixtures/web/operator -type f | wc -l` equals the provenance row count and is at least 1, and no file of that subtree appears under the synthetic canon; a page without its row reddens.

**AW-R-39 (the scrub review precedes the commit).** Before the recorded corpus is committed the redaction review SHALL record one resolvable review identifier, and the corpus carries no cookie, session value, order reference, e-mail address, account name or third-party personal name.
*Check:* a scan over the corpus reads zero hits across the eight scrub families, a planted page reproduces eight of eight, and each recorded identifier resolves to a note under `docs/tasks/`; deleting one pattern drops the control to seven.

**AW-R-40 (no claim a reservation leaves unimplemented).** Documentation MUST NOT assert a request §11 bullet that a signed reservation leaves unimplemented, and every clause it states is stated with that reservation's identifier in the same sentence.
*Check:* `grep -c 'satisfies §11' docs/achat-web-cli.md` → 0 and `grep -c 'BLK-WEB-' docs/achat-web-cli.md` → 4; a §11 sentence naming no reservation identifier reddens.

**AW-R-41 (one supersession sentence, four identical restatements).** The supersession SHALL be stated once, in one sentence naming the payment reservation identifier, and restated byte-identically in the guide, the release document, the closing task note and the intake deviation row.
*Check:* `grep -c 'DEV-WEB-1' docs/achat-web-cli.md docs/plans/achat-web-cli-intake.md docs/tasks/achat-web-cli-i8.md` reads one per carrier, the four carriers' sha256 of the sentence line are equal, and every supersession occurrence shares its sentence with the payment reservation identifier; a restatement naming a cart step reddens.

**AW-R-42 (four declared status words, three assignable).** `statut` SHALL keep the request's four declared words and exactly three assignable ones; `commande` is assigned by no path and rendered nowhere, a planted value is refused before the update, and `confirme` means an authorisation recorded with nothing executed.
*Check:* `python -m unittest discover -s tests -t tests -p "test_web_models.py"` → three reached values, the difference of the declared and assignable sets exactly one name, and a planted out-of-domain value raising before the write; a refusal that records `confirme` reddens.

**AW-R-43 (gate 1 has three outcomes).** Given the analysed retained set and a terminal, gate 1 SHALL present rank 1 with its score, integer price, vendor and delivery mode and offer exactly three outcomes: confirm rank 1, select another retained offer by its rank, or abort. The selected offer inherits the confirmed role only, and an offer that carries no analysis is listed below the ranked block and is not selectable.
*Check:* `python -m unittest discover -s tests -t tests -p "test_web_gates.py" -k GateOneMatrix` (plan §8.1 AC-34) → the accepted input language, the rank bound, the inherited field set and the refusal triple; an out-of-range answer accepted as rank 1 reddens.

**AW-R-44 (gate-1 input is a choice, not an edit).** Gate-1 input MUST NOT be read as an edit: the accepted language is the confirm tokens, the ranks shown, the abort tokens and end of input, and nothing in it changes criteria, budget, plan, fetch, an offer field, a quantity or the ranking.
*Check:* parser token-set equality, with `2:3`, `2 299.99`, `budget=200` and `2x` each reddening; a free-text override accepted as a substitution reddens.

**AW-R-45 (superseded units are re-cited).** Every acceptance row whose request unit this component supersedes or narrows SHALL be re-cited to the surviving behaviour, and no row cites the superseded cart step.
*Check:* `sed -n '/^### 8.1/,/^### 8.2/p' docs/plans/achat-web-cli-plan.md | grep -c '§7.8'` → 0, and the terminal gate row cites the surviving clauses with the payment reservation identifier; a row citing the cart step reddens.

**AW-R-46 (one retry on invalid gate-1 input).** Invalid gate-1 input SHALL be retried exactly once before the run aborts, so that a typing error is separated from an intentional abort and the reddening control stays deterministic.
*Check:* two reads for one invalid answer and three for two, with rc 3 at the second; an unbounded retry raising `StopIteration` reddens.

**AW-R-47 (the confirmed offer has an identity of its own).** The run document SHALL carry the confirmed offer's identity and delivery mode in `offre_confirmee_id`, `rang_confirme` and `mode_livraison`, because after a substitution the recommendation no longer names the confirmed offer.
*Check:* `python -m unittest discover -s tests -t tests -p "test_web_console.py" -k Formats` → the eleven-name document key set, and a rank-2 run reporting an `offre_confirmee_id` different from the recommendation's offer identity; a run recording only the recommendation reddens.

**AW-R-48 (the purchase command is its own entry point).** The purchase component SHALL install as one console script plus a module entry point and leave the shipped monitoring script's entry point byte-unchanged, because the command token the request names is already held by that script.
*Check:* `python -m unittest discover -s tests -t tests -p "test_web_cli.py" -k DryRun` → the script table gains exactly one entry pointing at the purchase entry module and the monitoring entry is unchanged; a second entry re-pointing the taken token reddens.

**AW-R-49 (the run's status, never an order status).** The report and the console SHALL carry the run's own status word in place of the request's order-status element, so the token `commande` is rendered nowhere.
*Check:* `python -m unittest discover -s tests -t tests -p "test_web_report.py" -k SelfContained` → one of the three assignable status words on every rendered page and zero occurrences of the order-status token in the rendered output; a page rendering it reddens.

**AW-R-50 (every option and every precedence rule has a row).** Every option the request's interface clause names and every precedence rule SHALL be asserted by a named acceptance row with a planted control, never by an increment's preview prose.
*Check:* `python -m unittest discover -s tests -t tests -p "test_web_cli.py" -k DryRun` → the option set equals the eight named options and the explicit budget wins over a contradicting model criterion; dropping one option from the asserted set reddens.

### 2 Architecture

**AR-01 (the base is an identity, absorbed by merge).** Every increment branch SHALL be cut from the base commit the plan records by full identity, never from a branch head, and a later tip is absorbed by merge rather than by moving the base.
*Check:* `git merge-base --is-ancestor <recorded base> <branch head>` exits 0 for every increment branch and the base object equals the recorded one; a branch cut from a moving head reddens.

**AR-02 (one authority write, then its re-pin).** A run SHALL make at most one write to the release authority, and the re-pin commit follows that write and names the blob it produced.
*Check:* `python -m unittest discover -s tests -t tests -p "test_spec_blob_pin.py"` → the branch carries exactly two commits touching the authority path and its pin, the write first; a re-pin naming an earlier blob reddens.

**AR-03 (the pin pair is recomputed where it is published).** The pin pair SHALL be recomputed from the merged authority blob on the integration branch, and no increment branch carries a pair that a concurrent landing superseded.
*Check:* `sha256sum spec/acpgen_and_monitor.spec` on the integration tree equals the pinned digest and `wc -l` equals the pinned line count; a stale pair reddens.

**AR-04 (no release-version row under a component document).** A component specification and the request document MUST NOT carry a release-version row, and a component-version cell is never a bare version token.
*Check:* `grep -cE '^\| *Version\b' spec/achat-web.spec` → 0, `grep -cE '^\| *Component version' spec/achat-web.spec` → 1, and exactly one release-version row exists under `spec/`; a planted release-version row reddens.

**AR-05 (no dormant module for a reserved capability).** A deferred capability MUST NOT land as a dormant module, a standby import or a disabled flag, because a reservation is text plus a seam an exercised path already calls.
*Check:* `python -m unittest discover -s tests -t tests -p "test_web_static_scans.py"` → no declared module names a reserved transport library and the declared set equals the reachable set; a standby module reddens.

**AR-06 (recorded fixtures are off the canonical path).** Operator-recorded fixtures MUST NOT sit on the canonical path, and no acceptance row's expected value is derived from them.
*Check:* `ls tests/fixtures/web` lists the three subtrees, and the row set contains zero expected values citing the operator subtree; a row derived from it reddens.

**AR-07 (the nine step names are one literal).** The nine run step names SHALL be one literal tuple in one module, each name passing the component validator.
*Check:* `python -m unittest discover -s tests -t tests -p "test_web_models.py"` → one declaration, nine names in order, each accepted by the validator; a tenth name or a second declaration reddens.

**AR-08 (the base exit codes are not re-declared).** The purchase component MUST NOT re-declare any of the four exit codes the monitoring package owns, and it imports the error leaf that carries them.
*Check:* `python -m unittest discover -s tests -t tests -p "test_web_gates.py" -k ExitTable` → zero base-code declarations under the purchase component and exactly one exit constant reading `3`; a second declaration reddens.

**AR-09 (the terminal gate and the sanitiser are borrowed).** The terminal gate and the printable sanitiser MUST NOT be re-implemented in the purchase component: both come from the sibling presentation module, whose wrapping helper is never called.
*Check:* `python -m unittest discover -s tests -t tests -p "test_achat_static_scans.py"` → the presentation module is in the import set and the call scan for its wrapping helper returns an empty list; a local re-implementation reddens.

**AR-10 (no exit code without a producing state).** An exit code SHALL exist only if one exercised state emits it, so the table is closed and carries no reserved member.
*Check:* `python -m unittest discover -s tests -t tests -p "test_web_gates.py" -k ExitTable` → the observed code set equals the declared table and every declared constant has a producer; a declared code with no producer reddens.

**AR-11 (no fetch worker touches the store).** A fetch worker MUST NOT touch the run store, because the store is bound to the thread that created it; the overlap oracle is a barrier plus an in-flight ledger.
*Check:* `python -m unittest discover -s tests -t tests -p "test_web_static_scans.py"` → no store operand reaches a submitted callable and the write is observed on the owning thread; a sleep-based oracle reddens.

**AR-12 (the renderer takes its date).** The report renderer SHALL be `render(document, date)` with no ambient clock read, so one injected date fixes the bytes.
*Check:* `python -m unittest discover -s tests -t tests -p "test_web_report.py" -k Determinism` → the signature equality and zero clock calls in the renderer; a `date.today()` read reddens.

**AR-13 (a set equality is measured where the set is complete).** A file-set equality SHALL be measured where the set is complete: containment with a non-empty universe at the landing that first creates a member, exact equality at the landing that creates the last one.
*Check:* `python -m unittest discover -s tests -t tests -p "test_web_static_scans.py" -k ImportBoundary` (plan §8.1 AC-12) → the containment assertion runs first and the equality at the last creating landing; an equality over an incomplete set reddens.

**AR-14 (dependencies are merged and recorded).** A branch SHALL merge each dependency it declares and record the merged object in its task note, and no dependency is awaited across an integration.
*Check:* `git merge-base --is-ancestor <recorded dependency> <branch head>` exits 0 for every dependency the task note records; a rebased or awaited dependency reddens.

**AR-15 (the offer key set, fourteen names).** The offer key set SHALL be the request's offer keys after the integer-price, integer-note and content-derived-identity renames, plus the offer identity, the delay, the review count and the delivery mode — fourteen names, closed and sorted.
*Check:* `python -m unittest discover -s tests -t tests -p "test_web_models.py" -k OfferKeys` → the fourteen-name sorted equality against a produced offer set, the four-code delivery domain, and the four negative controls; a fifteenth name, a prose mode or a mode derived from the delay reddens.

**AR-16 (no golden is silently ignored).** A golden artefact MUST NOT be named so that an ignore rule matches it, because such a name silently untracks the file the comparison reads.
*Check:* `git check-ignore` exits 1 for every file the regeneration helper writes; a golden named after the default report pattern reddens.

**AR-17 (the reverse boundary is an AST equality).** The reverse boundary SHALL be measured as an AST equality: no module of the monitoring package names or imports the purchase package.
*Check:* `python -m unittest discover -s tests -t tests -p "test_achat_static_scans.py"` → zero reverse edges over a complete universe, with a planted importer reddening; a textual search in place of the equality reddens.

**AR-18 (a measurement names its tree).** A baseline row SHALL cite the tree it was measured at, and a value whose tree is named nowhere is withdrawn rather than carried.
*Check:* `python -m unittest discover -s tests -t tests -p "test_achat_web_spec.py"` → every quoted measurement in the rule set names the tree or the landing it was measured at; a row naming a former tip reddens.

**AR-19 (a stored URL is compared redacted).** A stored URL SHALL be compared in its redacted form, because the redaction pass rewrites the query tail of the bytes that were written.
*Check:* `python -m unittest discover -s tests -t tests -p "test_web_models.py"` → redacting a token-bearing URL returns the masked tail and the comparison uses that form; a comparison against the raw bytes reddens.

**AR-20 (the declared set is fifteen, everywhere).** The declared module set SHALL be exactly fifteen in one literal, and every carrier of that count agrees with it.
*Check:* `python -m unittest discover -s tests -t tests -p "test_web_static_scans.py"` → the literal's length is fifteen, the plan's enumeration comma-splits to the same fifteen names, and the count is never read from prose; a sixteenth name reddens.

**AR-21 (one literal, one creating landing).** The declared set SHALL live in exactly one literal, the configuration module's `DECLARED_MODULES`, and the file-set equality is measured at the greatest landing that creates a member of that set.
*Check:* `python -m unittest discover -s tests -t tests -p "test_web_static_scans.py" -k ImportBoundary` → one declaration, every name mapping to a file, and the equality landing equal to the latest member landing; a second declaration reddens.

**AR-22 (one declaration site for exit 3).** Exit `3` SHALL have exactly one declaration site, `EXIT_DECLINED` in the purchase component's error module, and both gates translate into it.
*Check:* `python -m unittest discover -s tests -t tests -p "test_web_gates.py" -k ExitTable` → one exit constant reading `3` under the purchase component and no bare numeric return of it outside that constant; a second declaration site reddens.

**AR-23 (a gate refusal is not a usage error).** A gate refused for want of a terminal MUST NOT route through the inherited terminal gate unchanged, whose interactive error carries exit code `2`: the refusal is a gate refusal and exits `3` without reading input.
*Check:* `python -m unittest discover -s tests -t tests -p "test_web_gates.py" -k ExitTable` → a non-terminal gate run yields `3` with zero reads, and the unwrapped call reddens at `2` (plan §8.1 AC-09).

**AR-24 (every declared module is reachable).** Every declared module SHALL be import-reachable from the package's entry module, so an unreachable module is not declared and no module carries a seam that no path calls.
*Check:* `python -m unittest discover -s tests -t tests -p "test_web_static_scans.py" -k ImportBoundary` → closure equality with zero orphans, the closure resolved by the shared resolver; a planted unreferenced module reddens.

**AR-25 (the import equality reads triples).** The import-set equality SHALL be measured on `(level, module, name)` triples, never through a helper that truncates a dotted name at its first separator.
*Check:* `python -m unittest discover -s tests -t tests -p "test_achat_static_scans.py"` → exact equality against the five declared import members, with the truncating helper path red on correct code as its positive control.

**AR-26 (the payment guard is an absence).** The payment guard SHALL be proven as an absence: no function transitively called from gate 2 reaches a transport.
*Check:* `python -m unittest discover -s tests -t tests -p "test_web_gates.py" -k NoTransport` (plan §8.1 AC-05) → the gate-2 closure intersects no member of the transport set and a planted call reddens.

**AR-27 (the scan support grows beside its old helpers).** The static-scan support module MUST NOT be generalised in place: the triple reader is added beside the existing helpers, because ten test modules read them and a rewrite reddens correct oracles.
*Check:* `python -m unittest discover -s tests -t tests -p "test_achat_static_scans.py"` → the three existing helpers are byte-unchanged and the new reader is additive; a dotted rewrite of an existing helper reddens.

**AR-28 (the delivery code is parsed once).** The delivery code SHALL be parsed at exactly one site — where a page becomes an offer — carried unchanged by normalization, and never parsed, defaulted or re-derived by extraction, by the score or by the deduplication key.
*Check:* `python -m unittest discover -s tests -t tests -p "test_web_models.py" -k OfferKeys` → one parse site in the offer-producing module, and a second site, a defaulted code, or a mode entering the score or the deduplication key each redden.

**AR-29 (one closure resolver).** The import closure SHALL be resolved by one shared resolver in the static-scan support module, so that the two assertions needing a closure cannot derive it twice.
*Check:* `python -m unittest discover -s tests -t tests -p "test_achat_static_scans.py"` → both consumers call the one resolver and neither re-derives name-to-path resolution; a second traversal implementation reddens.

**AR-30 (every key present, null the only absence).** Every document key SHALL be present on every terminal document, `null` being the only marker of absence, so the key-set equality holds on a run that matched nothing and on one that failed.
*Check:* `python -m unittest discover -s tests -t tests -p "test_web_console.py" -k Formats` → the eleven-name equality on three terminal documents, with the recommendation's own two-name key set pinned beside it; an omitted name on a failure document reddens.

**AR-31 (the absence proof runs in a child interpreter).** The zero-transport proof SHALL run in a child interpreter whose audit hook is installed before the first import of the purchase component, and its result is compared as set equality over the five audited transport names.
*Check:* `python -m unittest discover -s tests -t tests -p "test_web_gates.py" -k NoTransport` → the recorded set equals the planted control's set and no parent-process audit stream is read; a hook installed after the first import reddens.

**AR-32 (the token prohibition is scoped to this work's carriers).** A bare acceptance-check or operator-decision token MUST NOT appear in the carriers this work writes under `spec/`: they write the plan-qualified form, because the release authority cites such tokens for other checks.
*Check:* `python -m unittest discover -s tests -t tests -p "test_achat_web_spec.py"` → zero bare tokens in the component specification, with the release authority's own non-zero count read as the control; a bare token added to the component specification reddens.


### 3 Security

**IS-SEC-01 (no live egress on any exercised path).** Every page this component
reads SHALL arrive through the recorded transport seam: no module of `achat_web`
constructs a socket, an HTTP client, a browser session or a subprocess, and the
dotted module `urllib.request` is parsed in exactly one module and one function.
A fixture is therefore the only transport ever instantiated, and no data file
carries a live endpoint.
*Check:* `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_web_static_scans` → `OK`; `git grep -l 'urllib.request' -- achat_web` → `achat_web/fetch.py` and no other path.

**IS-SEC-02 (the egress reservation bounds every claim).** This component SHALL
be described as fixture-only: `robots.txt`, per-domain throttling and an
identifiable User-Agent are unimplemented, so every sentence it carries about
request §11 names `BLK-WEB-EGRESS` in the same sentence, and none reads the
fixture path as evidence of egress conformance.
*Check:* `grep -c 'BLK-WEB-EGRESS' spec/achat-web.spec` → at least 1; `git grep -c 'satisfies §11 as a whole' -- spec docs` → 0.

**IS-SEC-03 (a provider call fails closed).** A provider selected through
`ACHAT_LLM_PROVIDER` SHALL run over a recorded transport: without a credential
the path fails closed with rc 1 before any state write, no live provider client
is constructed anywhere in the package, and `BLK-WEB-LLM` bounds the claim.
*Check:* `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_web_providers` → `OK`; `git grep -li 'mistralai' -- achat_web | wc -l` → 0.

**IS-SEC-04 (no payment rail, one terminal token).** The package SHALL contain
no payment rail, no payment adapter and no order path: the only authority to act
is the literal `pay` read from a terminal at gate 2, a bypass of that gate is a
Critical finding, and `BLK-WEB-PAY` bounds the claim.
*Check:* `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_web_gates -k NoTransport -k PaymentGuard` → `OK`; `git grep -liE 'paypal|stripe|adyen' -- achat_web | wc -l` → 0.

**IS-SEC-05 (no rendered measurement is claimed).** A rendered, visual or
assistive-technology measurement SHALL NOT be claimed: contrast, 200 percent
text, 320 pixel reflow, text spacing, focus visibility, target size and
browser-side resolution stay unmeasured, and every purchase accessibility row
states `blocked (BLK-WEB-RENDER-ACHAT)`.
*Check:* `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_design_checklist` → `OK`; `git grep -l 'blocked (BLK-WEB-RENDER-ACHAT)' -- docs/design | wc -l` → at least 1.

**IS-SEC-06 (eight scrub families before the commit).** Every operator-recorded
file SHALL be scrubbed of eight families before it is committed - cookies and
`Set-Cookie`, session identifiers, CSRF values, bearer, basic and API tokens
with `Authorization`, personal data, tracking parameters, absolute local paths,
and e-mail addresses with order identifiers - with one line-anchored pattern per
family and a planted control that reproduces eight of eight.
*Check:* `find tests/fixtures/web/operator -type f | wc -l` → at least 1 before any hit is read; `grep -rEli 'set-cookie|sessionid|csrf|bearer |utm_|gclid=|/mnt/|[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}' tests/fixtures/web/operator | wc -l` → 0, against a planted tree that reproduces eight of eight.

**IS-SEC-07 (one provenance row per file, inside the bounds).** Each corpus file
SHALL carry one `PROVENANCE.md` row - scheme and host, redacted path, UTC
retrieval stamp, recording seat, browser and user agent, the authorisation
sentence with the commit that carries it, the `robots.txt` note at retrieval,
the digest of the scrubbed bytes, scrubber version, reviewer and review commit -
within twelve files, 64 KiB each and 512 KiB in total, `text/html` UTF-8 only.
*Check:* `find tests/fixtures/web/operator -type f -not -name PROVENANCE.md | wc -l` → at least 1 and equal to the body-row count of `tests/fixtures/web/operator/PROVENANCE.md`; `find tests/fixtures/web/operator -size +64k | wc -l` → 0.

**IS-SEC-08 (the writer and the scrub reviewer are different seats).** The
committer of the corpus SHALL NOT be its scrub reviewer: the review is recorded
by a seat other than the seat that recorded the pages, and the reviewer cell
differs from the recording-seat cell in every row.
*Check:* `grep -c 'reviewer' tests/fixtures/web/operator/PROVENANCE.md` → 1, one column declared once; a row whose reviewer equals its recording seat reddens the landing's provenance oracle.

**IS-SEC-09 (the corpus stays out of the package and out of `spec/`).** The
recorded corpus SHALL live under `tests/fixtures/web/operator/` only - never
under `spec/`, `docs/`, `achat/` or `build/` - and stays outside the packaging
include set.
*Check:* `git ls-files tests/fixtures/web/operator | wc -l` → at least 1; `grep -c 'operator' pyproject.toml` → 0.

**IS-SEC-10 (a re-issue consumes its own landing).** A re-issued accepted risk
SHALL name the landing that publishes it as consumed, scope its earlier event to
the authority file `spec/acpgen_and_monitor.spec` rather than to the directory,
re-arm only on the next landing that touches that file's security clause set,
and add, delete or rename no field row.
*Check:* `grep -c 'consumed and does not count' spec/acpgen_and_monitor.spec` → 1; `grep -c 'write under the authority' spec/acpgen_and_monitor.spec` → 1; `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_release_docs` → `OK`.

**IS-SEC-11 (the re-issued instant sits between the bounds).** `SE-2`'s expiry
SHALL read one full `YYYY-MM-DDTHH:MM:SSZ` instant, strictly later than every
non-ceiling bound of the release and strictly earlier than the delegated ceiling
that `SE-1` keeps; no bound is derived from another bound's date.
*Check:* `grep -c '2027-02-06T00:00:00Z' spec/acpgen_and_monitor.spec` → 1 and `grep -c '2027-03-06T00:00:00Z' spec/acpgen_and_monitor.spec` → 1; `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_release_docs` → `OK`.

**IS-SEC-12 (a register row cites the verdict in force, not its own blob).** The
consignment register's `Evidence` cell SHALL cite the ITSO verdict identifier
together with the blob that verdict was issued at, never the blob the row's own
landing produces; a row without that citation is void and consigns nothing.
*Check:* `sed -n '/^### 11\.3 /,/^## 12\./p' spec/acpgen_and_monitor.spec | grep -cE '[0-9a-f]{40}'` → 0; `grep -c '^| Evidence |' spec/acpgen_and_monitor.spec` → 1.

**IS-SEC-13 (the supersession carries its own deviation identifier).** The cart
supersession SHALL be one deviation row whose identifier is distinct from the
four `BLK-WEB-` reservations, whose expiry reads `none`, and which carries one
reopen condition naming `BLK-WEB-PAY`.
*Check:* `grep -c 'DEV-WEB-1' docs/plans/achat-web-cli-intake.md` → at least 1; `grep -cE '^\| .REG-[0-9]{2}. ' docs/plans/achat-web-cli-intake.md` → 14, so a fifth register row reddens.

**IS-SEC-14 (no payment datum, rail or order exists in the tree).** The tree
SHALL contain no payment rail, no bank credential and no order: fifteen declared
modules, five imported sibling names, an empty payment-vocabulary scan, zero
transport constructions on every path including an accepted `pay`, and
`confirmation_paiement` false everywhere.
*Check:* `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_web_gates -k NoTransport -k PaymentGuard` → `OK`; `git grep -liE 'iban|cvv|card_number' -- achat_web | wc -l` → 0.

**IS-SEC-15 (the redaction and logging duties survive the absent surface).**
Redaction SHALL keep its duties once the action surface leaves V1: the payment
sentinel stays in the leak scan, a URL is traced in the transcript and in the
report and never inside the envelope, and no emitted artefact renders the token
`commande`.
*Check:* `git grep -c 'commande' -- achat_web docs/design | wc -l` → 0; `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_web_report -k SelfContained` → `OK`.

**IS-SEC-16 (a shortened acceptance is disclosed, a re-key is not a re-issue).**
A landing that shortens an instant the operator granted SHALL state that
shortening as a consequence of the approval, and a cell whose instant does not
move is described as re-keyed rather than as a new date.
*Check:* `grep -c '28 days earlier' docs/plans/achat-web-cli-plan.md` → at least 1; `grep -c 're-keyed' docs/plans/achat-web-cli-plan.md` → at least 1.

**IS-SEC-17 (a voided verdict is corrected in the landing that voids it).** The
published release document that certifies a security verdict SHALL be corrected
inside the existing `Security status` cell - adding no table row, no new
identifier and no capability word - in the landing that voids the verdict, and
the corrected cell states that no verdict is in force for any later blob.
*Check:* `grep -c '^| Security status' docs/releases/*.md` → 1 in exactly one document; `grep -c 'NO VERDICT IS IN FORCE' docs/releases/*.md` → 1 in that same document.

**IS-SEC-18 (the zero-transport proof is a filtered set over a window).** The
absence of a transport SHALL be proven in a child interpreter whose audit hook
is installed before the first import of `achat_web`, compared as a set equality
over the five audited transport names, with a planted control reproducing that
same set; a byte already on an open socket stays outside the proof, so the claim
is "no live egress on any exercised path".
*Check:* `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_web_gates -k NoTransport` → `OK`; `git grep -c 'addaudithook' -- tests | wc -l` → at least 1.

**SEC-PIN-1 (a consigned item names an owner, a closing check and an expiry).** A
clause that consigns a security recommendation forward SHALL route it into the
register's own six fields - subject, owner, acceptance check, expiry instant,
reopen trigger and evidence - with one accountable role and one dated instant
per item, and an item missing a field stays open and is not consigned.
*Check:* `sed -n '/^### 11\.3 /,/^## 12\./p' spec/acpgen_and_monitor.spec | grep -cE '^\| (Subject|Owner|Acceptance check|Expiry \(UTC\)|Reopen trigger|Evidence) \|'` → 6.

**SEC-PIN-2 (no clause decides the delivery gate for the ITSO).** A
specification MUST NOT state that an unremediated finding does not block the
delivery of a release: the gate stays with the Project Lead, and the
zero-tolerance decision rules of `agents/itso.md` §3 stay intact.
*Check:* `tr '\n' ' ' < spec/acpgen_and_monitor.spec | grep -o 'does not block the delivery' | wc -l` → 0 once the owed revision rewrites the pointer clause, 1 today, recorded as `ITSO-I0B-03` in note `i0b`.

**SEC-PIN-3 (a consigned item is bounded by one dated instant).** A consigned or
reserved item SHALL be bounded by one full `YYYY-MM-DDTHH:MM:SSZ` expiry instant;
the register's opening clause points at the register and is never a bound, so no
item inherits its life from an environment row.
*Check:* `grep -cE '^\| Expiry \(UTC\) \| .?[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z' spec/acpgen_and_monitor.spec` → 2; an expiry cell carrying a bare date reddens.

**SEC-PIN-4 (a check never counts its own quoting).** Every acceptance line SHALL
match text that the line itself does not contain, so no count is satisfied by
the pattern it quotes.
*Check:* `grep -c "grep -c 'DEV environment" spec/acpgen_and_monitor.spec` → 0, with 1 at the authority's pre-retirement text as the positive control.

**SEC-PRE-1 (a pre-implementation finding is not consigned by a later clause).** A
finding raised before the implement pass MUST NOT be consigned by a
post-implementation clause: it carries its own time-bound reservation, with one
owner, one dated expiry and one reopen condition, before that pass runs.
*Check:* `grep -cE '^\| .BLK-WEB-[A-Z-]+ \|' spec/achat-web.spec` → 4, one per reservation row, and `git grep -c 'BLK-WEB-' -- spec/acpgen_and_monitor.spec` → 3 unchanged by this work.

**SEC-PRE-2 (a reservation is signed at the class its finding carries).** A
pre-implementation reservation SHALL be signed at the class its finding carries -
three time-bound acceptances under `agents/itso.md` §5 and one Low consignment -
and is neither a bypass of rule 8 nor a consignment of a Medium or a High
finding.
*Check:* `grep -cE '^\| .BLK-WEB-[A-Z-]+ .*2027-' spec/achat-web.spec` → 4, so a row signed without a dated expiry or a fourth row signed as High reddens.

**SEC-ADV-1 (a verdict records every advisory source it consulted).** Every
security verdict SHALL record each consulted advisory source with its feed, its
UTC stamp and its reachability, and stays withheld while any source of the
minimum set of `agents/itso.md` §1 is unreachable.
*Check:* `git grep -c 'UNREACHABLE' -- docs/plans docs/tasks | wc -l` → at least 1; `git grep -c 'REACHED' -- docs/plans | wc -l` → at least 1.

**SEC-V4-03 (a Critical, KEV or late High finding is never consignable).** A
finding that is Critical, listed in the CISA KEV catalogue, or rated High after
the DEV verdict SHALL NOT be consigned forward: it blocks the delivery of that
release, and any row that recorded it consigns nothing.
*Check:* `grep -c 'zero-tolerance decision rules' spec/acpgen_and_monitor.spec` → 1, the carve-out this rule preserves; the floor itself is owed in the authority as `ITSO-I0B-03` of note `i0b`, whose landing takes `grep -c 'never consignable' spec/acpgen_and_monitor.spec` from 0 to 1.

**SEC-V4-04 (a row without its verdict citation is void).** A `CR-nn` row SHALL
cite the ITSO verdict identifier and the blob it was issued at in its `Evidence`
cell, and a landing that consigns nothing records the empty state in words
rather than leaving a blank row.
*Check:* `sed -n '/^### 11\.3 /,/^## 12\./p' spec/acpgen_and_monitor.spec | grep -c '^\*\*CR-'` → 0, the register opening empty; `sed -n '/^### 11\.3 /,/^## 12\./p' spec/acpgen_and_monitor.spec | grep -c '^| Evidence |'` → 1.

**SEC-V4-05 (the landing that touches the clause set records the expiry status).**
A landing that writes the authority's security clause set SHALL record the
resulting `SE` status limb by limb, with the command for each limb, the reading
applied and the role that decided it.
*Check:* `grep -c 'limb' docs/tasks/achat-web-cli-i0b.md` → at least 3; `grep -c 'spec_release' docs/tasks/achat-web-cli-i0b.md` → at least 1.

**SEC-V4-11 (no payment datum, and a card sentinel in every scan).** No payment
datum SHALL be constructed into a stored or an emitted value - the guarantee
belongs to the writer, not to the redactor - and every leak scan carries a
card-number sentinel, because the shared redactor returns a card number, a
spaced card number and an IBAN in clear.
*Check:* `git grep -liE 'pan|cvv|iban' -- achat_web | wc -l` → 0; `git grep -liE 'pan|cvv|iban' -- tests | wc -l` → at least 1.

**SEC-V4-12 (secrets come from the environment, and no dotfile is opened).** A
secret SHALL be read from the process environment only and never from a file, so
the loader opens no dotfile; `.env` is listed in `.gitignore` in the same
landing that first names it.
*Check:* `git grep -liE 'dotenv|open\(.*\.env' -- achat_web | wc -l` → 0.

### 4 Data

**DBA-08 (four scalars live in the envelope, not in a column).** The run record
SHALL NOT gain a column for `phase`, `dry_run`, `statut` or `schema_version`:
these four live in the terminal attempt's code-only result envelope, and the
package declares no table of its own.
*Check:* `git grep -ciE 'CREATE TABLE|ALTER TABLE' -- achat_web | wc -l` → 0; `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_web_console -k Formats` → `OK`.

**DBA-09 (a reservation never copies an accepted risk's earlier event).** No
reservation SHALL copy `SE-2`'s earlier event, because a landing that moved the
release version would expire all four at once; each names one distinct
executable predicate as its reopen condition.
*Check:* `grep -c 'Expiry, earlier event' spec/achat-web.spec` → 0; `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_web_reservations -k Rows` → `OK`.

**DBA-10 (a register row carries a run-state cell that cites no missing row).**
Every register row SHALL carry a run-state cell reading `no-run-row` with one
parenthesised scope, and no row cites a store row that does not exist or implies
that this request is persisted.
*Check:* `grep -cE '^\| .REG-[0-9]{2}. .*no-run-row \([^)]*\)' docs/plans/achat-web-cli-intake.md` → 14.

**DBA-11 (the fingerprint covers the schema text and the identity triple).** The
run store's schema SHALL be asserted by a digest over the normalized
`sqlite_master` text together with the triple `(application_id, user_version,
journal_mode)`, because a list of table names detects neither a moved column nor
a changed default or check constraint.
*Check:* `git grep -lE '\b[0-9a-f]{64}\b' -- tests | xargs -r grep -l 'journal_mode'` → the landing's state module; a name-only table list reddens the digest.

**DBA-12 (the recorded corpus is bounded and unpackaged).** The recorded corpus
SHALL satisfy, at one landing: one provenance row per file with the file count
equal to the row count and at least one file, zero hits over the eight scrub
families, at most twelve files of 64 KiB each and 512 KiB in total, `text/html`
UTF-8 only, deletion in the commit that deletes the extractor a page exercises,
exclusion from the package, and no acceptance expectation derived from it.
*Check:* `find tests/fixtures/web/operator -type f | wc -l` → at least 1 and equal to the body-row count of `tests/fixtures/web/operator/PROVENANCE.md`; `grep -c 'operator' pyproject.toml` → 0.

**DBA-13 (the envelope is a redaction fixpoint of four scalar families).** The
terminal envelope SHALL carry codes, integers, booleans and 64-hex digests only,
and is a redaction fixpoint: the redacted serialization equals the
serialization, and the document parses as JSON before and after the read-side
pass.
*Check:* `git grep -c 'redact_text' -- achat_web | wc -l` → at least 1; `git grep -c 'sort_keys=True' -- achat_web | wc -l` → at least 1.

**DBA-14 (the package defines no secret key set of its own).** The package SHALL
take its redaction from the shared monitoring module and define no secret key
literal and no masking rule of its own, so one key set governs every purchase
artefact.
*Check:* `git grep -c 'SECRET_KEYS' -- achat_web | wc -l` → 0; `git grep -c 'redact' -- achat_web | wc -l` → at least 1.

**DBA-15 (four step words on the purchase path).** On the purchase path the
store SHALL receive only `pending`, `running`, `passed` and `failed`, asserted
over the written rows rather than over the writer's vocabulary, and the word
`stopping` is written by no purchase path.
*Check:* `git grep -c 'stopping' -- achat_web | wc -l` → 0; `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_web_cli -k DryRun` → `OK`.

**DBA-16 (no step is left open at exit).** No step SHALL be left `pending`,
`running` or `stopping` when a run reaches a terminal state, in the store as in
the envelope.
*Check:* `git grep -c 'finish_attempt' -- achat_web | wc -l` → at least 1; `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_web_cli -k DryRun` → `OK`, with a run of nine terminal steps.

**DBA-17 (a digest carries its recipe and its object set).** A pinned digest
SHALL state the recipe and the object set it was taken over, so a digest
computed over the `SCHEMA` text alone is named as the wrong set instead of being
quoted as the store's fingerprint.
*Check:* `git grep -cE 'sha256.*sqlite_master' -- tests | wc -l` → at least 1.

**DBA-18 (a run comparison excludes the run id and the log line).** The
comparison required by `plan §8.1 AC-06` SHALL cover a declared file-set
snapshot per run - state database path, report path and transcript paths -
together with the report bytes and the JSON stdout, and never a whole state
root, whose run identifier and log line differ between two runs.
*Check:* `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_web_providers -k EnvSwitch` → `OK`; a state-root-wide snapshot reddens.

**DBA-19 (a register cell is scoped to this request and to the run kind).** The
register's run-state cell SHALL read `no-run-row` followed by a scope naming this
request and the run kind `achat-web`, and the earlier wording `no-run-row (SE-2
residual 3)` is superseded by this rule.
*Check:* `grep -cE '^\| .REG-[0-9]{2}. .*no-run-row \(this request, kind achat-web\)' docs/plans/achat-web-cli-intake.md` → 14, and the artefact's current wording reads 0 until the cell is corrected.

**DBA-20 (every expiry is a full instant).** Every expiry this specification
states SHALL be one full `YYYY-MM-DDTHH:MM:SSZ` instant, never a bare date, a
relative phrase or a release-version row.
*Check:* `grep -cE '^\| .*Expiry.*2027-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z' spec/achat-web.spec` → at least 4, the four signed reservations; an expiry cell carrying a bare date reddens.

**DBA-21 (the envelope carries the report digest, not its path).** The envelope
SHALL carry `rapport_sha256` as a 64-hex digest in place of the report's path,
which can hold a user name while a digest cannot.
*Check:* `grep -c 'rapport_sha256' spec/achat-web.spec` → at least 1; `git grep -c 'rapport_path' -- achat_web | wc -l` → 0.

**DBA-22 (four declared status words, three assigned).** `statut` SHALL declare
the request's four words and assign exactly three: the difference is `commande`,
which no path assigns and no artefact renders.
*Check:* `grep -c 'commande' spec/achat-web.spec` → at least 1; `git grep -c 'commande' -- achat_web | wc -l` → 0.

**DBA-23 (the delta moves no schema fact).** This work SHALL leave the schema,
`user_version`, the nine step names and the identity gate unchanged, so a run of
kind `achat-web` is stored by the existing `record.Store` with no migration.
*Check:* `git grep -ciE 'PRAGMA|CREATE TABLE|ALTER TABLE|USER_VERSION' -- achat_web | wc -l` → 0; `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_suite_size` → `OK`.

**DBA-24 (redaction on the object graph, base defects registered).** Redaction
SHALL be applied to the object graph before serialization with
`sort_keys=True`, and the two base defects of the shared redaction helpers stay
registered rather than cited as repaired here.
*Check:* `git grep -c 'redact.safe' -- achat_web | wc -l` → 0; `git grep -c 'redact_text' -- achat_web | wc -l` → at least 1.

**DBA-25 (the writer refuses an out-of-domain status before the write).** The
writer SHALL refuse a status outside the three assignable values before the
`UPDATE` is issued, because a planted `commande` is itself a redaction fixpoint
and the schema carries no check constraint that could stop it.
*Check:* `git grep -c 'UsageError' -- achat_web | wc -l` → at least 1; `git grep -c 'CHECK' -- achat_web | wc -l` → 0.

**DBA-26 (the envelope holds the confirmed identity and no descriptive field).**
The envelope SHALL hold `offre_confirmee_id` and `rang_confirme` as its only
offer-derived names, both derived at acceptance, and carries neither the
delivery mode nor a title, a vendor, a URL or a justification.
*Check:* `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_web_console -k Formats` → `OK`, with the excluded-name scan recursive over nested mappings.

**DBA-27 (the terminal envelope is one twenty-name equality).** The terminal
envelope SHALL be one literal equality of twenty names - thirteen scalar facts,
both confirmation booleans and the five pipeline counters - each named once,
with `null` as the only marker of an absent value.
*Check:* `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_web_gates -k PaymentGuard` → `OK`; `grep -c 'sources_failed' spec/achat-web.spec` → at least 1.

**DBA-28 (fourteen offer names, one four-code domain, one parse site).**
`OFFER_FIELDS` SHALL be the fourteen names of the offer key set in one sorted
literal, of which `mode_livraison` is one of the four codes `standard`,
`express`, `pickup`, `unspecified` or `None` - code only, never prose, never
derived from `delai_jours`, normalised to `unspecified` when unrecognised,
outside the dedup key and outside the score - and parsed in exactly one module.
*Check:* `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_web_models -k OfferKeys` → `OK`; `git grep -l 'mode_livraison' -- achat_web` → one path.

**DBA-29 (the run scalar is derived at acceptance).** The run document's
`mode_livraison` SHALL be derived from the confirmed offer at acceptance -
`null` before acceptance, `unspecified` when that offer carries none - with
`mode_livraison` null if and only if `offre_confirmee_id` is null on every
emitted document, and the emitter refuses an out-of-domain value before the
`UPDATE`.
*Check:* `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_web_console -k Formats` → `OK`, the null pair observed on the dry run; `grep -c 'mode_livraison' spec/achat-web.spec` → at least 1.


### 5 Implementation

The purchase component is fifteen modules — `__init__`, `__main__`, `errors`, `config`, `models`, `cli`, `fetch`, `sources`, `normalize`, `extract`, `providers`, `rank`, `console`, `report` and `pipeline` — and carries no action module under any name. The rules below bind the landing mechanics of the release-authority write, the module surface, the two key sets, the gate and exit surfaces, and the two renderings. Every `*Check:*` below carries a runnable command naming either a test module the plan creates or the work already ships, or a repository predicate; `<landing>` names the commit whose diff is measured and `<parent>` the commit it is measured against, and `<pin>` names the commit that writes the pin constants.

**DV-01 (the authority write and its re-pin are two commits).** The write of the release authority and the re-pin of its constants SHALL be two commits of one landing, because a writing commit cannot carry the blob identifier it produces and a pin naming itself resolves to nothing.
*Check:* `python -m unittest discover -s tests -t tests -p "test_spec_blob_pin.py"` reads the runner's summary line exactly `OK` with `skipped=0`; a constant naming an unreadable commit reaches the skip path and prints `OK (skipped=1)`.

**DV-02 (the pin names a commit that already carries the blob).** `PINNED_COMMIT` SHALL be the full 40-hex identifier of the commit that carries the pinned bytes, so both locator assertions execute instead of skipping to a green summary.
*Check:* `pinned_blob(PINNED_COMMIT, DOCUMENT_AUTHORITY)` in `tests/test_spec_blob_pin.py` returns a pair rather than `None`, and `grep -cE '^PINNED_COMMIT = "[0-9a-f]{40}"' tests/test_spec_blob_pin.py` → 1.

**DV-03 (one constant of the truth-up module moves).** Of `tests/test_spec_truthup.py` only the item range SHALL move, from fourteen to fifteen; the amended-block table, the label list and the expected-label set stay as they are, because no inserted block lands inside a declared region.
*Check:* `python -m unittest discover -s tests -t tests -p "test_spec_truthup.py"` → `OK`, and `git show <landing> --format= -- tests/test_spec_truthup.py | grep -c '^[-+][^-+]'` → 2, one removed and one added line.

**DV-04 (the register heading sits between the run-entry block and the tests part).** The register heading SHALL be inserted after the last line of the run-entry block and before the tests heading; placed earlier, the accepted-risk region of the release-document test absorbs the new rows and its cell equality fails.
*Check:* `grep -c '^### 11\.' spec/acpgen_and_monitor.spec` → 4 after the write, with 2 at the plan's base commit as the positive control.

**DV-05 (one keyword and one check per item, nothing else uppercase).** Neither the new item nor the register heading SHALL carry a second keyword: every item carries exactly one keyword and exactly one check line, so the document-wide keyword count equals the item count.
*Check:* `grep -cE '^\*\*R-A-[0-9]{2} \(' spec/acpgen_and_monitor.spec` and the count of keyword-bearing item lines read equal, fifteen and fifteen after the write.

**DV-06 (a check never quotes the literal it counts).** A check line SHALL NOT spell the retired phrase it greps, because a pattern matching its own text can never reach zero; the phrase stays in the item body and the check carries the anchored pattern only.
*Check:* `grep -c '^\*\*DEV environment' spec/acpgen_and_monitor.spec` → 1 at the plan's base and 0 after the write, while the unanchored phrase reads 2 at the base and is never used as the predicate.

**DV-07 (the authority stays LF-only).** The write SHALL keep the authority's line endings and its final newline, because the pin hashes worktree bytes against a committed blob through one constant.
*Check:* `python -B -c "print(open('spec/acpgen_and_monitor.spec','rb').read().count(b'\r\n'))"` → 0.

**DV-08 (the changelog bullet sits inside the open changed block).** The bullet SHALL be appended inside the first existing changed block, adding no heading, so no anchor below it moves for a carrier that reads its position later.
*Check:* `git show <landing> --format= -- CHANGELOG.md | grep -cE '^\+#{2,3} '` → 0 and `git show <landing> --format= -- CHANGELOG.md | grep -c '^@@'` → 1, one insertion point above the security heading.

**DV-09 (the ownership landing precedes the component specification).** The ownership bullet naming the component specification's owner SHALL land before the file it names, so the ownership predicate never reports a component specification no document owns.
*Check:* `python -m unittest discover -s tests -t tests -p "test_web_ownership.py" -k Predicate` reports one unnamed component specification on a tree carrying the specification without the bullet, and zero after the ownership landing.

**DV-10 (an operator page is never an expectation).** A page of the operator corpus MUST NOT be an input to a golden, to an acceptance value or to a report fixture: goldens are regenerated from the synthetic canon, and the corpus is neither packaged nor ignored by git.
*Check:* `grep -c 'fixtures' .gitignore` → 0 and `git check-ignore tests/fixtures/web/operator` exits 1, so the tree never silently untracks the corpus.

**DV-11 (the preview command is the module, not the script name).** A preview instruction SHALL name `python -m achat_web` until an installation puts the console script on the path, because the editable finder maps top-level packages from a static table.
*Check:* `grep -rl 'achat-web --help' docs/ | wc -l` → 0, and `python -m achat_web --help` exits 0 from the repository root at its landing.

**DV-12 (the number is re-checked before it is opened).** Opening a release number SHALL include a re-reading of every document that already names it, because a withdrawn plan may already spend the number this work intends to take.
*Check:* `grep -cE 'v2\.[0-9]+\.[0-9]+' docs/plans/acpgen2-plan.md` is non-zero, so the number is checked against the record rather than assumed.

**DV-13 (a counted literal's fate is decided in the commit that rewrites it).** The commit rewriting a clause that carries a counted literal SHALL record that literal's post-write value beside its pre-write value as the control, and no later landing derives one from the other.
*Check:* `git show <parent>:spec/acpgen_and_monitor.spec | grep -c 'DEV environment'` → 2 and `grep -c '^\*\*DEV environment' spec/acpgen_and_monitor.spec` → 0 at the landing, both values quoted with their commands in the same note.

**DV-14 (a hunk is anchored on heading text, never on a line number).** The register insertion SHALL be located by the tests heading's own text, because the clause replacement above it moves every line below.
*Check:* `git show <landing> --format= -- spec/acpgen_and_monitor.spec | grep -c '^ ## 12\. Tests'` → 1, the heading carried as an unchanged context line of the insertion.

**DV-15 (the component pointer is a numbered heading).** The pointer to the component specification SHALL be a numbered heading, because the design locator resolves by exact heading equality and a keyword-free sentence carries no locator.
*Check:* `python -m unittest discover -s tests -t tests -p "test_design_checklist.py"` resolves the new heading exactly once and reads the declared heading set unchanged at nine.

**DV-16 (a token prohibition is measured on the diff).** The prohibition on release-version literals, reservation identifiers and plan-decision tokens in the authority write SHALL be asserted over the added and the removed lines, never over the whole file, which legitimately carries all three families.
*Check:* `git show <landing> --format= -- spec/acpgen_and_monitor.spec | grep -cE '^[-+].*(v2\.[0-9]+\.[0-9]+|BLK-WEB-)'` → 0, the plan-decision family of the same prohibition reads 0 on the same lines, and the whole-file count stays non-zero as the control.

**DV-17 (a field claim is an exact set where the sets differ).** A register whose field set is shorter than the accepted-risk table's SHALL assert that set by equality, naming the two fields it omits, rather than by containment in the larger set.
*Check:* `python -m unittest discover -s tests -t tests -p "test_spec_truthup.py"` asserts the six field names exactly and the two omitted names absent; a containment claim over a six-name subset reddens.

**DV-18 (the authority diff is confined to its declared anchors).** The authority write SHALL touch its declared anchors only — the replaced clause range, the register insertion, the component pointer and the accepted-risk block — so every changed line is attributable and no unrelated line is reflowed.
*Check:* `git show <landing> --format= -- spec/acpgen_and_monitor.spec | grep -c '^@@'` → 4, one hunk per declared anchor.

**DV-19 (the re-pin proof is the summary line).** The re-pin SHALL be proven by the runner's summary line reading exactly `OK`, because a skip reddens nothing and a gate that reads skip markers cannot see it.
*Check:* `python -m unittest discover -s tests -t tests -p "test_spec_blob_pin.py" | grep -cx 'OK'` → 1.

**DV-20 (the packaging hunk lands with the first importing module).** The package-include hunk SHALL land in the same commit as the first test module importing the purchase package, because the suite-size check derives its allowlist from that entry rather than from a typed list.
*Check:* `python -m unittest discover -s tests -t tests -p "test_suite_size.py"` → `OK` and `grep -c 'achat_web' pyproject.toml` → 1.

**DV-21 (a new test module puts the repository root on the path first).** Every new test module SHALL insert the repository root and the tests directory before it imports the purchase package, because the editable finder does not map that package and an import-first module fails collection.
*Check:* `grep -L 'REPO_ROOT' tests/test_web_*.py` prints no path, and a planted module importing the package before that insertion fails under discovery from the tests directory.

**DV-22 (exactly two packaging hunks, and the corpus stays unpackaged).** `pyproject.toml` SHALL change in two hunks only — the console script and the package include — and the recorded corpus stays outside the distribution because it lives under the tests directory.
*Check:* `git show <landing> --format= -- pyproject.toml | grep -c '^@@'` → 2, and the include list carries three entries.

**DV-23 (the module count is one number, fifteen).** The purchase package SHALL declare one module set of fifteen names in one literal, with no action module under any name, and every other statement of the count derives from that literal.
*Check:* `git ls-tree -r --name-only HEAD achat_web/ | wc -l` → 15 and `python -m unittest discover -s tests -t tests -p "test_web_static_scans.py"` reads the declared set equal to the files on disk.

**DV-24 (the justification wrapper is local).** The justification renderer SHALL NOT call the shared presentation wrapper — which exists and mis-indents every continuation line — and it wraps instead of truncating, at the width minus its own label prefix, with continuation lines indented by that prefix length.
*Check:* `grep -cE 'presentation\.wrap|redact\.safe' achat_web/*.py` → 0, while `grep -c '^def wrap' achat/presentation.py` → 1 shows the prohibited function exists and the prohibition is not vacuous.

**DV-25 (no new skip decorator).** A purchase test module SHALL NOT carry a skip decorator or a skip call, so the suite's recorded skip set does not move and a host-limited gap stays a recorded limitation instead of a green skip.
*Check:* `grep -rn 'skipIf\|skipUnless\|skipTest' tests/test_web_*.py | wc -l` → 0.

**DV-26 (no new dependency).** The component SHALL NOT add a dependency: the fetch, parse and provider paths are written against the standard library over a recorded transport, and the dependency list keeps its single entry.
*Check:* `sed -n '/^dependencies/,/^\]/p' pyproject.toml | grep -c '"'` → 1.

**DV-27 (the pin module keeps its line endings).** The re-pin SHALL preserve the pin module's CRLF bytes, because the authority is LF and that module is not, and a normalizing write rewrites every line of it.
*Check:* `python -B -c "print(open('tests/test_spec_blob_pin.py','rb').read().count(b'\r\n') > 0)"` → `True`, and the landing's diff of that module touches the constant lines only.

**DV-28 (the retirement pattern is anchored on the item marker).** The retirement count SHALL be taken with a pattern anchored on the retired item's opening marker, so the pattern cannot match the check line that states it, and the pre-write value is its positive control.
*Check:* `grep -c '^\*\*DEV environment' spec/acpgen_and_monitor.spec` → 1 at the plan's base and 0 after the write, while the unanchored phrase reads 2 at the base.

**DV-29 (one substitution, three carriers, one commit).** The accepted-risk substitution SHALL be byte-identical in the authority, the release document and the closure note, and those cells land in one commit written by two roles, so no intermediate tree is red.
*Check:* `python -m unittest discover -s tests -t tests -p "test_release_docs.py"` → `OK`; an authority-only substitution reddens both cell equalities.

**DV-30 (exit three has one declaration site).** The declined-gate exit code SHALL be declared once, in the component's error module, and both gates translate into it, while the monitoring error module stays byte-unchanged and declares no such constant.
*Check:* `python -m unittest discover -s tests -t tests -p "test_web_gates.py" -k ExitTable` reads exactly one declared exit constant in the component and its value three, and `git show <landing> --format= -- achat/errors.py | wc -l` → 0.

**DV-31 (the file-set equality is an equality with the import closure).** The declared module set SHALL be compared by set equality with the files on disk and with the abstract-syntax import closure in `(level, module, name)` triples, asserted non-empty first and measured at the landing that creates the last module.
*Check:* `python -m unittest discover -s tests -t tests -p "test_web_static_scans.py" -k ImportBoundary` → `OK`; a module carrying a docstring only and a module no path imports each redden.

**DV-32 (the pay step keeps its name and changes its producer).** The payment step SHALL keep the name it holds in the nine-name step tuple and record the read outcome of gate 2, constructing no transport and writing the payment confirmation false on every path, an accepted one included.
*Check:* `grep -c "'pay'" achat_web/models.py` → 1 and `python -m unittest discover -s tests -t tests -p "test_web_gates.py" -k PaymentGuard` → `OK`.

**DV-33 (gate 1 is one pure parser with one retry).** Gate 1 SHALL be a single parser that reads one line, accepts the confirm tokens or a rank of the retained set, re-asks once after one diagnostic line naming the refused token, and then refuses; no flag other than the gate-1 flag satisfies it.
*Check:* `python -m unittest discover -s tests -t tests -p "test_web_gates.py" -k GateOneMatrix` counts one, two and three prompts for zero, one and two invalid answers; a parser reading three times or accepting an out-of-range rank reddens.

**DV-34 (the payment guard is proven as an absence).** The zero-transport proof SHALL be a filtered set equality over the five audited transport names, recorded in a child interpreter whose audit hook is installed before the package's first import; bytes written on an already-open socket lie outside its scope.
*Check:* `python -m unittest discover -s tests -t tests -p "test_web_gates.py" -k NoTransport` → `OK`; the planted control reproduces the same set and a planted socket construction adds a name and reddens.

**DV-35 (the document key set is one literal, and the delivery mode sits in both sets).** `JSON_KEYS` SHALL be one literal eleven-name tuple carrying the confirmed-offer identity and the delivery-mode scalar, `OFFER_FIELDS` carries that scalar as its fourteenth name, and the redaction envelope carries neither name.
*Check:* `python -m unittest discover -s tests -t tests -p "test_web_models.py" -k Keys` reads both sets by equality in both directions; a delivery mode written into the envelope reddens the recursive excluded-name scan.

**DV-36 (the key sets are enumerated, never counted).** Both key sets SHALL be carried as enumerated name lists in the specification and in the modules, with the four deliberately absent document keys — the intention, the user confirmation, the payment confirmation and the report path — stated absent with their reason.
*Check:* `python -m unittest discover -s tests -t tests -p "test_web_models.py" -k Keys` reads eleven document names and fourteen offer names by equality and reads the four absent names absent; a count standing in place of a list reddens.

**DV-37 (every file of a multi-writer landing has one named writer).** A landing whose files are declared disjoint SHALL name exactly one writer per path in the ownership table, and a test module created at a release landing names its writer there.
*Check:* `git show <landing> --name-only --format=` yields six paths, each resolved to one ownership row, and `grep -c 'test_web_reservations' docs/plans/achat-web-cli-plan.md` is non-zero for the release landing.

**DV-38 (the delivery code has one parse site).** The delivery mode SHALL be parsed at the seam where a page becomes an offer and carried unchanged afterwards; no other module parses, defaults or re-derives it, and the run scalar is derived once, at acceptance.
*Check:* `grep -c 'mode_livraison' achat_web/extract.py` → 0 with one parse site at the source seam; a value derived from the delivery-days field, or a second parse site, reddens.

The five findings adopted from the developer seat bind the landing sequence of the authority write and the mechanics of the static scans.

**F-DEV-01 (the pin constants are the measured pair).** The pin SHALL name the authority's blob digest and line count as the re-pin commit carries them, with the pinned commit set to the most recent commit that wrote the authority.
*Check:* `test "$(git show <pin>^:spec/acpgen_and_monitor.spec | sha256sum | cut -d' ' -f1)" = "$(grep '^AUTHORITY_SHA256' tests/test_spec_blob_pin.py | cut -d'"' -f2)"` exits 0.

**F-DEV-02 (the write is pinned by the next commit).** A landing that writes the authority SHALL carry its re-pin in the next commit, so the last authority write and the last pin write form one landing and no authority write is left unpinned.
*Check:* `test "$(git rev-parse <pin>^)" = "$(git log --format=%H -1 -- spec/acpgen_and_monitor.spec)"` exits 0.

**F-DEV-03 (one declaration site for the pin constants).** The pin constants SHALL have one writing role and one declaration site, so no second file asserts the pair and no second role edits it.
*Check:* `grep -rl --include='*.py' 'AUTHORITY_SHA256' achat/ achat_web/ tests/ | wc -l` → 1.

**F-DEV-04 (the packaging hunks land with the first importing module).** Both packaging hunks SHALL land in the commit that adds the first test module importing the purchase package, which requires the command-line module and its entry function to exist at that landing.
*Check:* `python -m unittest discover -s tests -t tests -p "test_suite_size.py"` → `OK` and the landing's file list carries `pyproject.toml` together with that first module; splitting them reddens a run from a clean extraction.

**F-DEV-05 (the network scan matches dotted module names).** The network-import scan SHALL match the dotted module name by walking the import and from-import aliases, never the top-level name a truncating helper returns, because that helper reduces a dotted import to its first segment.
*Check:* `python -m unittest discover -s tests -t tests -p "test_web_static_scans.py" -k ImportBoundary` reads the network set as exactly the fetch module and `grep -c '"urllib.request"' tests/test_web_static_scans.py` is non-zero; the truncating helper's output on the same file names the first segment only, which is the control.


### 6 Verification

**T-01 (one invocation per row).** Every row of the acceptance instrument SHALL carry one invocation in its command cell, and that invocation is the row's only admissible evidence. A criterion written as a sentence in that cell names no result a reader can re-run.
*Check:* `grep -cE '^\| `AC-[0-9]{2}` \| [^|]+ \| `' docs/plans/achat-web-cli-plan.md` → 34.

**T-02 (no empty or dashed control cell).** A row whose command cell stated a criterion SHALL have been replaced by an invocation plus an executed control, and no row leaves its control cell empty.
*Check:* `grep -cE '^\| `AC-[0-9]{2}`.*\| — \|' docs/plans/achat-web-cli-plan.md` → 0, against the thirty-four rows of `T-01` as the non-empty universe.

**T-03 (one row per identifier, three non-empty cells).** The acceptance set SHALL hold exactly one row per identifier of plan §8.1, each with a non-empty expected cell, control cell and landing cell.
*Check:* `grep -cE '^\| `AC-[0-9]{2}` \|' docs/plans/achat-web-cli-plan.md` → 34 and `grep -oE '^\| `AC-[0-9]{2}`' docs/plans/achat-web-cli-plan.md | sort -u | wc -l` → 34.

**T-04 (every increment carries a row, every row a real landing).** Every increment of plan §4 SHALL be the landing of at least one row, and each landing cell names an increment listed in that table.
*Check:* `grep -oE '^\| `I[0-9]+[a-z]?` \|' docs/plans/achat-web-cli-plan.md | wc -l` → 14 and `grep -cE '^\| `AC-[0-9]{2}`.*\| `I[0-9]+[a-z]?`' docs/plans/achat-web-cli-plan.md` → 34.

**T-05 (a file-set equality only on a complete set).** A file-set equality SHALL be measured only at the landing where the declared module set is complete, a partial assertion at an earlier landing being labelled containment in that same row.
*Check:* `grep -cE '^\| `AC-[0-9]{2}`.*\| `I2a`, `I3`, `I7` \|' docs/plans/achat-web-cli-plan.md` → 1, that row naming containment at its first stage and equality at its last.

**T-06 (a control is an executed mutation or a raising oracle).** A control SHALL be an executed mutation or a raising oracle, and a control described in prose counts as no control.
*Check:* `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_web_report` → `OK` with the raise-injecting clock patch in place throughout the render and a `date.today()` mutant reddening the date comparison.

**T-07 (a field set is asserted exactly).** A register's field set SHALL be asserted as an exact equality with its declared names, never as containment of a larger set, and a retired field's absence is asserted in the same check.
*Check:* `sed -n '/^### 11\.3 /,/^## 12\./p' spec/acpgen_and_monitor.spec | grep -cE '^\| (Subject|Classification|Owner|Expiry \(UTC\)|Reopen trigger|Evidence) \|'` → 6 and the same region's `grep -c '^| Residual scope'` → 0.

**T-08 (a counted literal is asserted at the written value).** A counted literal SHALL be asserted at the value the landing's own text produces, its pre-write value being named as the positive control of the same check.
*Check:* `grep -c '^\*\*DEV environment' spec/acpgen_and_monitor.spec` → 0 and the same anchored pattern at the base commit named in the plan's Base row → 1.

**T-09 (every exit code names its producing state).** Every value of the closed exit table SHALL name the state that produces it and be produced by an exercised path of a test.
*Check:* `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_web_gates -k ExitTable` → `OK`, the exercised set `{0, 1, 2, 3, 130}`, and no withdrawn fourth value in the declared table.

**T-10 (one sentinel per secret family, a card number included).** A secret scan SHALL plant one sentinel per family the component can meet, a payment-card number among them, and report the set it scanned.
*Check:* `grep -c 'sentinel' docs/plans/achat-web-cli-plan.md` → 3 with `grep -c 'PAN sentinel' docs/plans/achat-web-cli-plan.md` → 1.

**T-11 (a row whose subject is absent reads Not Tested).** A row whose subject does not exist at the tree it is quoted from SHALL read `Not Tested` there instead of a pass.
*Check:* `grep -c 'Not Tested' docs/plans/achat-web-cli-plan.md` → 3 and `grep -c 'scanned ≥ 1' docs/plans/achat-web-cli-plan.md` → 2, each guarded row asserting a non-empty universe first.

**T-12 (a count is quoted from its own command).** A count SHALL be quoted only from the exact command run at the commit it names, with its module list enumerated; a sum of per-module runs, a module-selective run presented as the suite and a predicted count are all inadmissible.
*Check:* `cd tests && ../.venv/Scripts/python.exe -B -m unittest discover -s . -p "test_*.py" -t .` is the only admissible source of the suite total, and every other quoted total names the one module of its own run.

**T-13 (overlap is a barrier plus a ledger).** The parallel-fetch overlap assertion SHALL be a barrier plus an in-flight ledger, never an elapsed-time measurement.
*Check:* `grep -c 'threading.Barrier' docs/plans/achat-web-cli-plan.md` → 1 with the ledger reporting `max_in_flight ≥ 2` and no elapsed-time assertion in the row.

**T-14 (a new heading is checked against the pin's heading set).** A heading added to the authority SHALL be checked against the pin's declared heading set, whose size stays at its measured value.
*Check:* `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_spec_blob_pin` → `OK` with an empty heading-set delta (`missing 0 / stray 0 / duplicated 0`).

**T-15 (a fingerprint is taken on a file-backed store).** A schema fingerprint SHALL be taken on a file-backed store, because an in-memory store reports its journal mode as `memory` and hides the shipped one.
*Check:* `grep -c ':memory:' docs/plans/achat-web-cli-plan.md` → 2, both naming the in-memory store as the rejected site of the fingerprint.

**T-16 (a host-limited measurement is unverified, never a pass).** A measurement the host cannot perform SHALL be reported as unverified with its reason and its reservation identifier.
*Check:* `grep -c 'unverifiable' docs/plans/achat-web-cli-plan.md` ≥ 1 and `grep -c 'Pass' docs/plans/achat-web-cli-plan.md` → 2, neither occurrence carrying a measurement result.

**T-17 (no property-based, mutation or coverage evidence).** Property-based, mutation and coverage evidence SHALL NOT be claimed on a host that carries none of those tools, their absence being recorded as a verification limitation.
*Check:* `grep -c 'hypothesis' docs/plans/achat-web-cli-plan.md` → 1 and `grep -c 'coverage' docs/plans/achat-web-cli-plan.md` → 2, both naming the tool as absent from the host.

**T-18 (a refuted measurement is replaced, not carried).** A measurement a later pass refutes SHALL be replaced at its own carrier, and the replacement names the commit it was taken at.
*Check:* `grep -c 'withdrawn' docs/plans/achat-web-cli-plan.md` ≥ 1, with every remaining quoted total in plan §1 naming its commit.

**T-19 (the guard is proven by absence).** The payment guard SHALL be proven as an absence: a non-empty module universe asserted first, a zero-hit transport-construction scan over the closure reachable from the CLI entry, and both confirmation booleans false on every exercised path, an accepted `pay` included.
*Check:* `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_web_gates -k NoTransport` → `OK`, and a planted `socket.socket()` inside the gate-2 closure reddens the scan.

**T-20 (one declaration site for the declined code).** The declined exit code SHALL have exactly one declaration site in the purchase package, and every gate translates into that constant instead of returning its literal.
*Check:* `grep -rn 'EXIT_DECLINED' achat_web` → one declaration plus the gate call sites, and `grep -rn 'return 3' achat_web` → 0.

**T-21 (four declared statuses, three assigned).** The status vocabulary SHALL be declared with four values and assigned three, and the run document carries one twenty-name envelope equality with a recursive excluded-name scan.
*Check:* `grep -c 'DECLARED_STATUTS' docs/plans/achat-web-cli-plan.md` → 1 and `grep -c 'ASSIGNABLE_STATUTS' docs/plans/achat-web-cli-plan.md` → 1.

**T-22 (a count-neutral substitution in an accepted-risk cell).** A value substitution in an accepted risk's cells SHALL leave the item's keyword and check counts unchanged, so the substitution cannot be read as a new rule.
*Check:* `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_spec_truthup` → `OK` with the item, keyword and check totals of the authority unchanged by the substitution.

**T-23 (an accepted risk is not born expired).** A re-keyed earlier-event cell SHALL name the landing after the one that publishes it, so the re-issued risk is not born expired.
*Check:* `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_release_docs` → `OK` with the three-carrier cell equality green and no cell naming the version row its own landing writes.

**T-24 (the same-sentence rule over the claim carriers).** Every conformance or supersession sentence SHALL share its sentence with the reservation identifier it depends on, and the carrier set is asserted non-empty before any sentence is judged.
*Check:* `grep -c 'five committed carriers' docs/plans/achat-web-cli-plan.md` → 1, the carrier set asserted as a path-set equality rather than a hit count.

**T-25 (the register opens empty and its field names are exact).** The consignment register SHALL open empty at the landing that creates it, its field column carrying exactly the six declared names and no deviation identifier appearing in the region.
*Check:* `sed -n '/^### 11\.3 /,/^## 12\./p' spec/acpgen_and_monitor.spec` → zero `CR-` items and zero `DEV-WEB-` tokens in the region.

**T-26 (two labels, two offers).** A substitution at gate 1 SHALL leave rank 1 labelled as recommended and mark the selected offer distinctly, both markers living inside the offer row.
*Check:* `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_web_report -k SelectedMarker` → `OK` with one `Recommended` marker and one selected-state word per matching row.

**T-27 (the full gate-1 matrix).** The gate-1 matrix SHALL exercise every accepted token, every rank, the abort tokens and both retry depths, so that no answer outside the accepted language advances the run.
*Check:* `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_web_gates` → `OK`, prompt counts 1, 2 and 3 for zero, one and two invalid answers.

**T-28 (each amended row records what moved).** A reconciliation of the acceptance set SHALL record, row by row, what each amended row now asserts, and the set stays closed at thirty-four rows with no thirty-fifth row.
*Check:* `grep -c 'confirmed unchanged' docs/plans/achat-web-cli-plan.md` ≥ 1 and `grep -cE '^\| `AC-[0-9]{2}` \|' docs/plans/achat-web-cli-plan.md` → 34.

**T-29 (no row names a module no landing creates).** No acceptance row SHALL name a test module that no named landing creates, the creating landing being named by the row that runs it.
*Check:* `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_achat_web_spec` → `OK`, its module audit reporting zero names that no landing of plan §4 creates.

**T-30 (a moved row is re-measured at its new landing).** No row SHALL keep a landing whose tree lacks the module or the artefact the row asserts, and no earlier landing's evidence carries over to a moved row.
*Check:* `grep -cE '^\| `AC-[0-9]{2}`.*\| `I[0-9]+[a-z]?`' docs/plans/achat-web-cli-plan.md` → 34 with each landing naming an increment whose plan §4 cell lists the module the row runs.

**T-31 (the row arithmetic is quoted from the plan that carries it).** The row count, the amended-row count and the moved-landing count SHALL each be quoted from the plan revision that carries them, never from an earlier revision's arithmetic.
*Check:* `grep -c 'thirteen are amended' docs/plans/achat-web-cli-plan.md` → 1 and `grep -c 'three landing cells moved' docs/plans/achat-web-cli-plan.md` → 1.

**T-32 (a command cell is an invocation, not a phrase).** A command cell SHALL be an invocation, and a cell naming only a file or a section is replaced by the invocation that reads it.
*Check:* `grep -c 'not approvable' docs/plans/achat-web-cli-plan.md` → 2, the refusal naming the defect class of each rejected row rather than a decision.

**TST-01 (both commit cells).** Every row SHALL carry the base it was cut from and the landing it was measured at, and a row stating one of the two is not evidence.
*Check:* `grep -c '`Cut from` is always' docs/plans/achat-web-cli-plan.md` → 1 and `grep -cE '^\| `AC-[0-9]{2}`.*\| `I[0-9]+[a-z]?`' docs/plans/achat-web-cli-plan.md` → 34.

**TST-02 (a counted literal is line-anchored on its subject).** A count SHALL be taken with a pattern anchored at the head of the line it counts, because an unanchored pattern matches its own check line and can never reach zero.
*Check:* `grep -cE '^\*\*R-A-15 \(' spec/acpgen_and_monitor.spec` → 1 while the unanchored `grep -c 'R-A-15'` reads 2 or more, that unanchored count including the line which states it.

**TST-03 (a non-empty universe before any content assertion).** A scan whose subject may be absent SHALL assert a non-empty universe before asserting anything about the contents, and reads `Not Tested` where the universe is empty.
*Check:* `grep -c 'scanned ≥ 1' docs/plans/achat-web-cli-plan.md` → 2, each guarded row asserting it as its first assertion.

**TST-04 (no pass for a host-limited measurement).** A measurement needing a browser, a terminal, real network or a live model SHALL read as partial or not tested beside its reservation identifier.
*Check:* `grep -c 'Host: unverifiable' docs/plans/achat-web-cli-plan.md` → 1 and `grep -c 'BLK-WEB-RENDER-ACHAT' docs/plans/achat-web-cli-plan.md` ≥ 1, the reservation named in the same row as the limitation.

**TST-05 (evidence binds to the commit and the blob).** Verification evidence SHALL bind to the commit that produced it and to the blob it was measured at, and a changed commit or blob voids every quotation until the check is re-executed.
*Check:* `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_spec_truthup test_release_docs` → `OK` at the landing commit, with no carrier quoting a verdict issued at an earlier blob.

**TST-06 (a set or count assertion enumerates its members).** A check that asserts a set or a count SHALL enumerate the members it asserts, because a cardinality alone cannot distinguish a substitution inside the set.
*Check:* `grep -c 'OFFER_FIELDS' docs/plans/achat-web-cli-plan.md` ≥ 1, each key-set assertion naming its members beside its cardinality.

**TST-07 (a skipped test is not a pass).** A verification run whose summary line carries a skip SHALL NOT be quoted as green for the check that skip covers.
*Check:* `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_spec_blob_pin` → summary line exactly `OK`, because a skipped anchor prints `OK (skipped=1)` and hides an unreachable pinned commit.

### 7 Governance

**TL-10 (a governed statement holds at the tip it names).** A governance statement about the tree SHALL hold at the tip it names, and a statement refuted at its own tip is corrected in the same revision instead of being carried.
*Check:* `grep -c 'snapshot at authorship' docs/plans/achat-web-cli-plan.md` → 1, with every row of plan §1 naming the commit it was measured at.

**TL-11 (a zero count carries a live pattern as its control).** A count asserted as zero SHALL be paired with a control universe in which the same pattern is not zero, and a pattern that matches inside its own carrier is treated as refuted.
*Check:* the added lines of the authority write carry no reservation or operator token (`grep -cE '^\+.*(BLK-WEB-|OD-)'` on the diff → 0), while the whole file reads 29 for the same pattern as the live control.

**TL-12 (a stated count equals its artefact).** A stated count of rows, identifiers or seats SHALL equal the artefact it counts, and a disagreeing pair is corrected rather than reconciled in prose.
*Check:* `grep -c 'one writer' docs/plans/achat-web-cli-plan.md` ≥ 1, the ownership table naming exactly one writer role per path and its stated path count equal to the rows it lists.

**TL-13 (a criterion is refused where an invocation is required).** A review pass SHALL refuse a draft whose command cells state criteria in place of invocations.
*Check:* `grep -cE '^\| `AC-[0-9]{2}` \| [^|]+ \| `(test -f|grep|cd tests|…)' docs/plans/achat-web-cli-plan.md` → 34.

**TL-14 (the security owner rules which landing fires an earlier event).** Which landing fires an accepted risk's earlier event SHALL be ruled by the security owner, with the ruling and its reason recorded in the landing's own note.
*Check:* `grep -c 'consumed' docs/plans/achat-web-cli-plan.md` ≥ 1, each ruling naming its deciding role and the limb it applies.

**TL-15 (an obligation met after the approval is a named deviation).** An obligation that cannot be met before the approval SHALL be recorded as a named deviation with an owner, no expiry and a reopen condition, never asserted as met.
*Check:* `grep -c 'DEV-WEB-4' docs/plans/achat-web-cli-plan.md` ≥ 1 with the deviation row in `docs/plans/achat-web-cli-intake.md` carrying `class: process` and a reopen condition.

**TL-16 (the consultation record names the attempt that produced the revision).** A consultation record SHALL name the run attempt and the revision it actually produced.
*Check:* `grep -c 'attempt 4' docs/plans/achat-web-cli-plan.md` → 2, the attempt named beside the revision it produced.

**TL-17 (a verdict no record carries is treated as not issued).** A phase gate verdict SHALL be recorded where it can be read back, and a verdict that no record carries is treated as not issued.
*Check:* `grep -c 'gate table' docs/plans/achat-web-cli-plan.md` → 3, each verdict naming its document and the blob it was issued at.

**TL-18 (an automatic resolution names its determining rule).** A decision resolved without the operator SHALL name the rule that resolved it.
*Check:* `grep -c 'determining rule' docs/plans/achat-web-cli-plan.md` → 1, every automatic row of plan §2 naming its rule beside the decision.

**TL-19 (a claim about coverage carries its command).** A claim that no test reads a file SHALL carry the command that measured it.
*Check:* `grep -c 'creates the first' docs/plans/achat-web-cli-plan.md` → 1, the ownership rule naming the check that first reads the file.

**TL-20 (a tree scan recurses).** A scan claimed over a tree SHALL recurse, and the command it quotes shows the recursion rather than a single-level glob.
*Check:* `grep -c 'unowned' docs/plans/achat-web-cli-plan.md` → 1, the allocation naming every previously unowned path and the enumeration that produced it quoting the recursive form.

**TL-21 (a citation resolves by heading at its blob).** Every citation into a specification SHALL resolve by heading at the blob it is quoted at, and a line-numbered citation is replaced by its heading.
*Check:* `grep -c 'by heading' docs/plans/achat-web-cli-plan.md` → 1, every authority citation in plan §7 resolving on heading text.

**TL-22 (the frame includes every required seat).** A consultation frame SHALL include every seat the shipped dimension requires, a design seat being required wherever the task ships a dialogue or a visual deliverable.
*Check:* `grep -c 'ten seats' docs/plans/achat-web-cli-plan.md` → 1, the frame naming every seat and reporting none unavailable.

**TL-23 (supersede, never delete).** A request clause the release does not implement SHALL be superseded by a named deviation rather than deleted, and the request file stays byte-unchanged.
*Check:* `grep -c 'DEV-WEB-1' docs/plans/achat-web-cli-plan.md` ≥ 1 and `git log --oneline -1 -- spec/achat-web-cli.spec` naming the operator's own commit and no later landing.

**TL-24 (every refusal keeps the recommended status).** The status vocabulary SHALL keep the request's four declared words and assign exactly three, and each refusal at either gate leaves the run at the recommended status with the declined exit code.
*Check:* `grep -c 'keeps `recommande`' docs/plans/achat-web-cli-plan.md` → 4, each refusal path named beside the status it leaves in place.

**TL-25 (gate 2 survives and the action surface does not).** The terminal payment gate SHALL survive while the action surface does not: nine steps, no action module, no dormant module and no seam that no path calls.
*Check:* `git ls-tree -r --name-only HEAD -- achat_web | grep -c 'actions'` → 0 at the landing that declares the module set, with `grep -c 'nine steps' docs/plans/achat-web-cli-plan.md` ≥ 1.

**TL-26 (gate 1 has three outcomes and one refusal code).** Gate 1 SHALL offer exactly three outcomes — confirm rank 1, substitute another retained offer by its rank, or abort — and every refusal carries the declined exit code, a missing terminal included.
*Check:* `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_web_gates -k GateOneMatrix` → `OK` with rank 1 keeping its recommended label after a substitution.

**TL-27 (a substitution stays inside the retained set).** A substitution at gate 1 SHALL stay inside the retained ranked set, no criteria edit, second fetch, editable offer field or free-text override counting as a substitution.
*Check:* `grep -c 'Accepted answers' docs/plans/achat-web-cli-plan.md` → 1, the frozen prompt line carrying the accepted language once and the gate parser's token set equal to it.

**TL-28 (a re-issue is count-neutral).** A re-issue of an accepted risk's cells SHALL be a count-neutral substitution: no new item, no second keyword and no second check line.
*Check:* `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_spec_truthup` → `OK` with the item, keyword and check totals unchanged by the substitution.

**TL-29 (a re-issue does not re-arm itself).** A re-issued earlier event SHALL name its issuing landing as consumed and scope itself to the single authority file, and its expiry is a full instant.
*Check:* `grep -c 'consumed' spec/acpgen_and_monitor.spec` ≥ 1 inside the re-issued cells, both cells carrying a full `YYYY-MM-DDTHH:MM:SSZ` instant.

**TL-30 (the closed acceptance set, with its supersession recorded).** The acceptance set SHALL stay closed at thirty-four rows with no thirty-fifth row; the count of amended rows this item stated is superseded by the reconciliation that follows it, and the supersession is recorded in place rather than the item deleted.
*Check:* `awk '/^\*\*TL-30 /,/^\*Check:\*/' spec/achat-web.spec | grep -c 'superseded'` → 1 and `grep -cE '^\| `AC-[0-9]{2}` \|' docs/plans/achat-web-cli-plan.md` → 34.

**TL-31 (a supersession sentence names its reservation).** Every supersession or conformance sentence SHALL name, in the same sentence, the reservation identifier it depends on, and no machine-emitted artefact carries the order status as a status value.
*Check:* `grep -c 'BLK-WEB-PAY' docs/plans/achat-web-cli-plan.md` ≥ 1 with every supersession occurrence sharing its sentence with that identifier, and zero occurrences of the order status in the assignable vocabulary.


### 8 Design

These rules bind the terminal dialogue, the static report and the design records that carry them. Every artefact names one committed path and one writer, and it is committed before the code it specifies.

**PD-01 (one purchase pointer in the authority).** A keyword-free purchase pointer SHALL exist under the release authority as the single heading `### 11.4 Component specification of the purchase component`, reachable before any purchase design page lands. No purchase page derives from another heading of the authority, and a sentence is not a pointer, because the locator resolves by exact heading equality.
*Check:* `grep -c '^### 11\.4 Component specification of the purchase component$' spec/acpgen_and_monitor.spec` → 1, and `test_design_checklist` resolves each purchase page's `Derived from:` line to that one heading; a paraphrased or sentence-shaped pointer reddens.

**PD-02 (a committed carrier, never a preview).** Every design check SHALL read a committed carrier under `docs/design/`, and no check reads `build/previews/**`, a path the repository ignores and therefore keeps empty.
*Check:* `git check-ignore build/previews` exits 0 while `git ls-files 'docs/design/**' | wc -l` ≥ 1, and each design check's cited path is tracked; a check citing a preview path reddens.

**PD-03 (a hanging indent, never the shipped wrap).** The justification SHALL wrap with a hanging indent of eight characters — the label prefix, repeated on every continuation line — copying the shape of the selected-offer wrapping in `acpgen/selection.py`. It does not route text through `achat.presentation.wrap`, which indents every line by the same two characters.
*Check:* `test_web_console` asserts that a 200-character justification reads a first-cell lead strictly smaller than each continuation's, and that lines fit 77, 114 and 198 columns at 80, 120 and 200; routing the text through `achat.presentation.wrap` reddens every line at once.

**PD-04 (one writer for the two design modules).** One writer SHALL own `tests/test_design_checklist.py` and `tests/test_design_asbuilt.py`, and each closed equality of those modules — the `surface:` markers, the as-built pages, the demo expected set, `COMPONENT_NAMES` and the checklist rows — grows in the same commit as the purchase rows it counts.
*Check:* `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_design_checklist test_design_asbuilt` → `OK`, and the ownership record carries one row per module; growing a purchase row without its equality reddens.

**PD-05 (one status vocabulary, one failure vocabulary).** `statut` SHALL be drawn from the request's four declared words and `motif_echec` from one declared closed set stated only beside `echec`. No fifth status word and no second failure vocabulary appears in a rendered artefact.
*Check:* `test_web_models` asserts the declared set of four, the assignable set of three and the failure vocabulary as one closed set; a fifth word in any report byte set, or a second motif set, reddens.

**PD-06 (both prompts committed verbatim).** Both gate prompts SHALL be committed verbatim in `docs/design/achat-web-gates.md`, with one confirmation token and one legend line, before the code that prints them.
*Check:* `test_web_gates` compares each printed block against the committed block byte for byte; a paraphrase, a second token or a second legend line reddens.

**PD-07 (the render reservation is its own row).** The render reservation SHALL be one row, `BLK-WEB-RENDER-ACHAT`, scoped to the purchase report, owned by `tester`, expiring `2027-02-04T00:00:00Z`, carrying no earlier event and never written into a published release document.
*Check:* `test_web_reservations` reads that row from the reservation table; a reused bare identifier or an earlier-event cell in it reddens.

**PD-08 (the pointer is one numbered heading in one place).** Hunk C SHALL be one numbered heading placed after the consignment register and before the authority's test section, while the enumerated heading set the design locator declares stays unchanged.
*Check:* `grep -c '^### 11\.' spec/acpgen_and_monitor.spec` → 4 after the authority write, with 2 before it as the control, and `test_design_checklist` reports no missing, stray or duplicated heading.

**PD-09 (gate 2's offer line and its words).** Gate 2's prompt SHALL name the scored offer's product, vendor, integer price and delivery mode, and carry the words `payment` and `pay`. Its first line differs from gate 1's first line, so the two surfaces are never confused.
*Check:* `test_web_gates` asserts both first lines and the four offer fields; a dropped score, a missing delivery mode or a first line equal to gate 1's reddens.

**PD-10 (six columns, one derivation rule).** The console SHALL render six columns in order at 80, 120 and 200 columns, each line equal to the sum of the pinned widths plus two characters per separator, with no cell dropped at any width.
*Check:* `test_web_console` recomputes `Σ widths + 2 × 5` per width — 77, 114 and 198 — and asserts each line at or below its width; a typed total that disagrees with the recomputation reddens (plan §8.1 AC-07).

**PD-11 (one score function, two channels).** One function SHALL produce both score renderings: `N/5` in the console, and in the report the filled and hollow star pair inside an `aria-hidden` span beside a visible `N out of 5`. An offer that could not be analysed renders the dash, never a zero.
*Check:* `test_web_report` asserts five score cells per offer row and the visible text beside the hidden glyphs, and `test_web_console` asserts the dash for an unanalysed offer; a second scoring function, or a `0/5` on an unanalysed offer, reddens.

**PD-12 (document structure asserted on bytes).** One acceptance row SHALL assert the report's document structure from its own bytes — one title, a language attribute, scoped column headers, no external reference — while every rendered review subject reads `blocked (BLK-WEB-RENDER-ACHAT)`.
*Check:* `test_web_report` asserts the five structural items on a constructed document; a stylesheet link, an `@import` or a conformance word beside a rendered subject reddens.

**PD-13 (purchase checklist rows keyed apart).** A purchase checklist row SHALL carry its own `ACW-nn` key and a state cell written in words, and never reuse a subject key that the blocked verdict map already pins.
*Check:* `test_design_checklist` reads one key per row and a row count re-measured at that landing, with the pre-landing baseline of 56 rows quoted as the control; a duplicated pinned key collapses the verdict map and reddens.

**PD-14 (one writer per design test, one asserted set per family).** The two design test modules SHALL each have one named writer, and each new artefact family — the gate page, the report page, the as-built page, the review record, the demo set — carries its own asserted file set in the landing that introduces it.
*Check:* the ownership record carries one row per module and `test_design_asbuilt` compares each declared set with the files on disk; an unasserted file or a second writer reddens.

**PD-15 (standard error fits the narrow budget).** Every line the purchase console writes to standard error SHALL fit 80 display columns, the 120- and 200-column widths binding the six-column table on standard output alone.
*Check:* `test_web_console` asserts per-line width over the captured standard error of a degraded run, including the `WARNING:` line, the gate diagnostic line and the epilogue line; a planted 96-column warning reddens.

**PD-16 (the page set is derived from the render entry point).** The report page set SHALL be the arms of the single render entry point — two statuses plus three failure motifs, five pages — with the failure motif present exactly when the status is `echec`. Abort, dry run, decline and a confirmed rank are cells of those pages, not pages.
*Check:* `test_web_report` derives the page set from the entry point and asserts five pages with the motif invariant; an added cart page, or a failure page whose status is not `echec`, reddens.

**PD-17 (no emitted artefact carries the order state).** A machine-emitted artefact MUST NOT carry `commande` as a `statut` value. The token survives in exactly three documentary places: the declared vocabulary, the supersession deviation row, and the permitted claim sentence with its restatements.
*Check:* a value sweep over the report bytes, the console output and the JSON document — `grep -c 'commande' <artefact>` over each — reads 0, and `grep -c 'commande' docs/achat-web-cli.md` reads exactly 3; a fourth place, or an emitted value, reddens.

**PD-18 (gate 1 is five static lines with a rendered bound).** Gate 1's prompt SHALL be committed byte-identical as five static lines, with the rank bound and the offer line rendered from the run, so the bound is never a typed number.
*Check:* `test_web_gates` renders a three-offer run and reads `2-3`; a hard-coded bound or a sixth static line reddens.

**PD-19 (one bounded retry, one epilogue line).** The gate retry SHALL be declared and bounded at one, and every path that stops a run at a gate prints exactly one epilogue line naming the outcome and the report path, with no exit code in that prose.
*Check:* `test_web_gates` counts 1, 2 and 3 prompts for zero, one and two invalid answers and reads one epilogue per refusal; an unbounded retry or a second epilogue line reddens.

**PD-20 (gate 2 reads one literal).** Gate 2 SHALL accept the lowercase literal `pay` only, so `PAY` declines, refuse `--yes`, and fail closed without a terminal.
*Check:* `test_web_gates` feeds `pay`, `PAY`, `y`, `yes`, an empty line, end of input and a pipe; only `pay` on a terminal passes, and every other token leaves the run at `recommande` with the report rendered.

**PD-21 (the marker rides the rank cell).** The selected-offer marker SHALL ride the existing rank cell in both channels under one legend line naming all four states, never as a seventh column and never by colour alone.
*Check:* `test_web_console` and `test_web_report` assert the rank-cell states in both channels; a seventh column reddens the six-column width equality, and a dropped recommendation label reddens the report row.

**PD-22 (the delivery mode is an offer fact and a derived scalar).** The delivery mode SHALL be one code from the closed four-value vocabulary on every offer, rendered per offer at both gates, with the run document's own scalar derived from the confirmed offer and `null` before acceptance.
*Check:* `test_web_models` asserts the four-code domain plus the empty case on each offer and the null scalar before acceptance, and the bi-conditional that the scalar is `null` if and only if the confirmed-offer identity is `null` holds on every emitted document (plan §8.1 AC-15); a prose value or a fifth code reddens.

**PD-23 (the artefacts are written as recorded, before the code).** The design artefacts SHALL be committed before the code they specify, each carrying the six-column wireframe at 80, 120 and 200 with its empty, degraded and unanalysed states, and the checklist count re-measured at that landing.
*Check:* `test_design_checklist` and `test_design_asbuilt` are green in the commit that ships the console renderer, with the pre-landing row count quoted as the control; a landing that ships the renderer first reddens the artefact row.

**PD-24 (the report's content model is bound to an artefact).** The report's content model SHALL be bound to `docs/design/achat-web-report.md`: the request's six column headers in order, the status bands, the `confirme` sentence *authorisation recorded; nothing was executed and no order was placed*, and the reading order.
*Check:* `test_web_report` asserts that sentence and the column order on a constructed `confirme` document (plan §8.1 AC-32); a missing sentence, a reordered header set or a conformance word reddens.

**PD-25 (the marker's text channel).** The report SHALL render the marker's state as a word in the offer row, with every glyph inside an `aria-hidden` span and an adjacent visible span carrying `recommended` or `selected at gate 1`, that visible span's class declared once inside the file's single inline style. An `aria-label`, a title, a pseudo-element, an image, a class name or a colour change is not the sole carrier.
*Check:* `test_web_report` asserts the state word inside the row and zero `aria-label` (plan §8.1 AC-32); a glyph-only marker, or a state carried by colour, reddens.

**PD-26 (the tone equality grows in the commit that ships the console).** The commit that ships `achat_web/console.py` SHALL grow the closed design equalities — the console module set gaining that path, the surface error-code pattern gaining the purchase refusal prefix, the quoted-template floor re-measured, the purchase templates quoted in the interaction guidelines.
*Check:* `test_design_checklist` reddens on the shipped console while the equality is unextended and passes once it is extended; a pinned obligation with no carrier reddens `test_achat_web_spec`.

**PD-27 (one carrier and one writer per artefact, with the as-built page).** Every purchase artefact SHALL name one committed path and one writer in the ownership record, including `docs/design/as-built/achat-web.md` with the marker `as-built: achat-web` and a review page carrying its own required-phrase constant — commit, digest, line count, widths, exit code and self-guided pass — while the demo directory carries no `.md` page.
*Check:* `test_design_asbuilt` asserts one marker per declared page and the demo directory's index exclusion; a page without its marker, or a `README.md` under the demo directory, reddens.

### 9 Documentation

These rules bind the task notes, the guide, the release documents and the register. A claim-capable carrier states a reserved topic beside its identifier, and no carrier gains a capability.

**DOC-01 (one note per increment).** Every increment SHALL carry exactly one task note, and the set of fourteen notes is enumerated in the plan rather than discovered at the closing landing.
*Check:* `ls docs/tasks/achat-web-cli-*.md | wc -l` → 14 at the closing landing, each earlier landing owning its own `test -f`; a fifteenth increment without a note reddens the set difference.

**DOC-02 (a note names its increment and its two commit cells).** A note SHALL be named for the increment it records and carry both commit cells — the commit it was cut from and the commit it was measured at — so a reader reproduces its table instead of trusting it.
*Check:* `grep -cE '^\| (Cut from|Measured at) \|' docs/tasks/achat-web-cli-i8.md` → 2, and the note-name set equals the increment-label set; a note describing an increment it does not name reddens.

**DOC-03 (a check names a carrier a landing creates).** A `*Check:*` in a note or in a claim carrier SHALL name a path that a named landing creates, and it reads `Not Tested`, never a pass, while that path does not exist.
*Check:* `test -f` on the cited path at that landing, and `grep -c 'Not Tested'` ≥ 1 in the note whose carrier is still absent; a check citing an ignored preview path reddens.

**DOC-04 (writer and reviewer are different roles).** A note MUST NOT be written by the role that approves the dimension it reports, so a verification table is reproduced by the tester, a security or reservation table is countersigned by its owner, and a pin triple is countersigned by the specification custodian.
*Check:* the writer/reviewer map of the intake artefact yields 0 rows with one seat in both cells — `awk -F'|' '/^\| `i[0-9]/ {gsub(/ /,"",$3); gsub(/ /,"",$4); if ($3==$4) n++} END{print n+0}' docs/plans/achat-web-cli-intake.md` → 0; a self-reviewed note reddens.

**DOC-05 (the register is seeded once).** The decisions register SHALL be seeded once, in the intake artefact, and restated byte-identically by every later carrier that carries it.
*Check:* `diff` of the register block between the intake artefact and each later carrier → 0 lines; a divergent reworded row or a reseeded extra row reddens.

**DOC-06 (the release version is derived, never typed).** A carrier that names the release version SHALL take it from `delivery.spec_release('.')` at its own landing and never type it, and a withdrawn plan's mention is quoted as history with the number that plan's own text carries.
*Check:* `python -B -c "from orchestration import delivery; print(delivery.spec_release('.'))"` names the release document present after the release landing and no document before it; a typed version literal in a carrier's name or in a pinned constant reddens `test_release_docs`.

**DOC-07 (the release document has a committed reader).** The release document SHALL be read by a committed predicate from the landing that creates it, so the document never exists without a reader.
*Check:* the predicate fails before the release landing and passes at it, its `test -f` subject being the document path; a document whose only reader is a human reddens the predicate row.

**DOC-08 (a correction of fact has its own landing).** A correction of fact in a published document SHALL have its own landing, one named writer and a check that reddens on the parent commit, and it lands with the change that makes it true rather than after it.
*Check:* the corrected cell scan reads 0 on the parent commit and at least 1 at the landing, `test_release_docs` green in both directions; deferring the correction reddens the check at the landing that voids the statement.

**DOC-09 (a note under `spec/` records the risk status limb by limb).** A note that lands under `spec/` SHALL record the accepted-risk status limb by limb, with the command for each limb and the role that decided the reading.
*Check:* three limb lines, each carrying its command — the derived release value, the locator count and the bypass statement — plus the deciding role; `test_spec_truthup` and `test_spec_blob_pin` green in that same landing.

**DOC-10 (the report home is worded once).** The report home SHALL be worded identically in the guide, the monitoring reference and the release document, and a run never creates a reports directory under the tool's state root.
*Check:* `test -f` of the report at the documented default path and `test ! -d .achat-cli/reports` after a run; a divergent sentence in one of the three carriers reddens the wording comparison.

**DOC-11 (a citation of the pointer is verbatim).** A carrier that cites the purchase pointer SHALL cite the authority's heading text verbatim, because the locator resolves by exact heading equality and a prose paraphrase resolves to nothing.
*Check:* `test_design_checklist` resolves each citation to exactly one heading; a paraphrased citation reddens the locator.

**DOC-12 (a reserved topic is cited by its identifier in the same sentence).** A reserved topic SHALL be cited by its reservation identifier within the same sentence, and a sentence that names a reserved topic alone is not a citation.
*Check:* every occurrence of a reserved clause number shares its sentence with one of the four reservation identifiers — `grep -c 'BLK-WEB-' docs/achat-web-cli.md` reads 4 as the universe control — with the scan asserting a non-empty universe first; a sentence joined to its identifier by a semicolon alone reddens.

**DOC-13 (a contribution record names its own provenance).** A contribution record SHALL name the run, the step, the attempt and the status that produced it, so a reader can reach the record's own evidence.
*Check:* `grep -cE '^\| (Run|Step|Attempt|Status) \|' docs/plans/achat-web-cli-contributions.md` → 4 with every cell non-empty; a placeholder cell reddens.

**DOC-14 (a count is quoted from one enumerated command).** A documentation count SHALL be quoted from one command whose module list is enumerated, and a module-selective run is never presented as the suite total.
*Check:* `test_suite_size` reproduces the discovery total's floor from the same discovery command; a sum of per-module runs quoted as the suite reddens.

**DOC-15 (the ownership landing names one writer and one path).** The ownership landing for the planning document SHALL name one writer and one path, and the ownership record carries exactly one row for that file.
*Check:* the ownership table holds exactly one row naming `AGENTS.md` and `test_web_ownership` reads its three component specs; a second row reddens.

**DOC-16 (the correction lands before the version exists).** The correction of fact in the published release document SHALL land before any version branch, version tag or citation of the coming release exists.
*Check:* `git merge-base --is-ancestor <the correction's landing> <the version branch's first commit>` exits 0; a version branch cut before it reddens the ancestry assertion.

**DOC-17 (no reservation row copies the release-wide earlier event).** A reservation row MUST NOT copy the release-wide earlier event that the accepted-risk rows carry, because such a row expires in the landing that publishes it.
*Check:* `grep -c 'Expiry, earlier event' spec/acpgen_and_monitor.spec` → 2, being the two accepted-risk rows only, and `test_web_reservations` reddens on a fifth such cell.

**DOC-18 (the supersession is one deviation row).** The supersession SHALL be exactly one deviation row, `DEV-WEB-1`, naming the request's cart step and its action layer as one superseded action, with its authorising decision, one reopen condition and an expiry of `none`. It is neither a reservation row nor a register row.
*Check:* one `DEV-WEB-1` row with four non-empty cells in the intake table, 0 occurrences of that identifier in the authority, and `test_web_reservations` counting four reservation rows; a fifth reservation row reddens.

**DOC-19 (an accepted-risk re-issue is a whole-cell substitution).** An accepted-risk re-issue SHALL be a whole-cell substitution, prose included, in the authority and in both restating carriers, in one landing with one writer per file.
*Check:* `test_release_docs` compares the three cells cell by cell and reports them equal; an authority-only edit reddens both equalities and leaves a red intermediate tree.

**DOC-20 (the authority landing's note names its carriers).** The note of the authority landing SHALL name the three carriers of the substituted cell and the row that the closure note itself restates.
*Check:* the note names three paths and one restating row, and `test_release_docs`' carrier set read against that list reddens when a carrier is missing.

**DOC-21 (the release landing re-keys both earlier-event cells).** The release landing SHALL re-key both earlier-event cells in all three carriers in the same write that moves the version row, so a re-issued cell names the next version move and not the one that publishes it.
*Check:* the three cells name the next version move and `test_release_docs` is green at that landing; a cell naming the publishing landing is born expired and reddens.

**DOC-22 (the permitted sentence, verbatim, in every carrier).** The permitted claim sentence SHALL be replaced verbatim and the forbidden set extended, and a claim scan asserts its carrier set present and equal before it counts anything.
*Check:* the sentence's opening words appear once in each of the five named committed carriers — `grep -c 'V1 satisfies the fixture-only path'` → 1 in the intake artefact, the guide, the closing note, the release document and this document; a blanket-conformance sentence, or a carrier dropped from the set, reddens.

**DOC-23 (the guide states the intent, not a choice).** The guide SHALL state gate 1's intended behaviour as a decision and the three reachable status values, in its own section, so a reader learns the substitution bound without the specification.
*Check:* two sentences present in the guide — the substitution bound and the three values — `grep -c 'substitut' docs/achat-web-cli.md` is the command that finds the first — with a guide sentence offering a product outside the retained ranked set as the reddening control.

**DOC-24 (answered decisions are recorded as answered).** The answered operator decisions SHALL be recorded as answered, with no open marker left in the intake artefact or in the register.
*Check:* `grep -c '^\*\*open\*\*'` over the intake artefact and the register → 0; a pending marker, or a closed-set phrasing that names only part of the decisions, reddens.

**DOC-25 (the register seed is enumerated).** The register seed SHALL enumerate fourteen rows with the eight declared cells, and each answered decision owns one row.
*Check:* `grep -cE '^\| `REG-[0-9]{2}`'` over the intake artefact → 14 and a malformed-row count of 0; thirteen or fifteen rows reddens.

**DOC-26 (changelog bullets use the anchors of their landing).** A changelog bullet SHALL go inside the first group whose heading is measured at that landing, and a historical sentence is annotated in the file's own idiom rather than rewritten.
*Check:* `grep -n '^### ' CHANGELOG.md` measured at the landing, the bullet inside the first matching group, and no new group prepended above it; a bullet above the first group reddens.

**DOC-27 (reservations and deviations are two labelled tables).** The release document's reservation section SHALL be two labelled tables — the four reservation rows in §6.1 and the three request-clause deviation rows in §6.2, each deviation carrying an expiry of `none` and a reopen condition, with the process-class deviation in neither.
*Check:* `test_web_reservations` reads §6.1 only and finds four rows (plan §8.1 AC-23), and the deviation table is read by heading; a deviation row inside the reservation table reddens.

**DOC-28 (three measured corrections replace, never stand beside).** Three measured corrections SHALL replace the stale figures rather than stand beside them: the secret-key count, the withdrawn traceability oracle and the component-spec set.
*Check:* `python -B -c "from achat.monitoring.redact import SECRET_KEYS; print(len(SECRET_KEYS))"` → 19, `test_web_ownership` derives the component-spec set from the enumeration, and the withdrawn oracle appears in no row; a carrier stating two values for one measurement reddens.

**DOC-29 (the void-verdict cell is corrected in the landing that voids it).** The published release document's security-status cell SHALL be corrected inside the existing cell — adding no table row and marking its opening grant as corrected — and it carries no risk identifier, no ceiling instant, no field row and no capability word.
*Check:* `test_release_docs`' field window reads no added row and the cell carries the correction sentence; deleting the sentence reddens the cell scan, and adding a two-cell row reddens the field window.

**DOC-30 (the deviation carriers hold the same four rows).** The documentation carriers SHALL carry the deviations: the intake artefact holds four rows — three request-clause deviations with an expiry of `none` and one process-class deviation — and the release document restates the three request-clause rows in the same words as the guide.
*Check:* `grep -cE '^\| `DEV-WEB-[1-4]`'` → 4 in the intake artefact and 3 in the release document's deviation table, each row carrying its class or expiry cell; a fifth row without a class reddens.

**DOC-31 (the guide's content contract).** The guide SHALL carry the content contract: seven sections in order, ending with the permitted claim sentence verbatim.
*Check:* `grep -c '^## ' docs/achat-web-cli.md` reads 7 section headings in the declared order, and its last section's closing paragraph is equal to the permitted sentence; a dropped section or a paraphrased closing sentence reddens.

**DOC-32 (the notes' map and the claim universe).** The fourteen notes SHALL have one writer each from the declared map — four written by the documentation seat, ten by the increment's own artefact owner and reviewed by that seat — with the register restated by all fourteen and the deviation table restated only by the intake and the closing notes. The claim scan's universe is the five named committed carriers, compared as a path set, and the uncommitted plan is a review-time control rather than a carrier.
*Check:* `grep -l 'DEV-WEB-' docs/plans/achat-web-cli-intake.md docs/tasks/achat-web-cli-i8.md | wc -l` reads 2, the map covers fourteen rows, and the claim scan's path set equals the five; a sixth carrier, or a plan path inside the set, reddens.

**DOC-33 (the release landing's changelog entries).** The release landing's changelog SHALL gain exactly one `Added` entry and exactly one `Security` entry, one line each beneath the groups measured at that landing.
*Check:* the delta at that landing shows one `### Added` group and one `### Security` group with one bullet each; a second category, or a bullet outside a group, reddens.

### 10 Specification

These rules bind the texts this work writes under `spec/` — the authority amendment, the release landing and this document — together with the discipline test that polices them.

**SS-06 (the keyword sits on the operative obligation).** A normative item SHALL attach its single keyword to its operative obligation, and state a limit, a carve-out or a boundary case in keyword-free prose.
*Check:* `test_achat_web_spec` reads exactly one keyword per item and 0 in a planted limit-only sentence; a limit written with a second keyword reddens.

**SS-07 (a register's fields are its own header set).** An item that names a register's fields SHALL name them as that register's own header set, so the field list and the table cannot drift apart.
*Check:* `grep -cE '^\| (Subject|Classification|Owner|Expiry \(UTC\)|Reopen trigger|Evidence) \|' spec/acpgen_and_monitor.spec` → 6 and `test_spec_truthup` reads the same six names; a seventh field or a renamed one reddens.

**SS-08 (the retired literal is counted retired).** The retired literal SHALL be counted at its post-write value, and it is retired rather than restored to satisfy a count.
*Check:* `grep -c '^\*\*DEV environment' spec/acpgen_and_monitor.spec` → 0 after the authority write, with the pre-write value of that same anchored pattern as the positive control; a witness line reintroducing the item reddens.

**SS-09 (a design page derives from a heading).** A design page's `Derived from:` line SHALL name a heading line, and that heading does not enter the enumerated set of headings the locator polices.
*Check:* the locator resolves the pointer to 1 and `test_design_checklist` reports no missing, stray or duplicated heading; a prose pointer or a tenth declared heading reddens.

**SS-10 (a token prohibition is anchored on the diff).** A token prohibition on an authority write SHALL be anchored on the added and removed lines, with the whole-file occurrence count of the same pattern as its live control.
*Check:* `git show <the authority landing> --format= -- spec/acpgen_and_monitor.spec | grep -cE '^[+-].*(BLK-WEB-|DEV-WEB-|OD-[0-9])'` → 0, with the whole-file count of that pattern as the control; an unanchored scan that also reads 0 on the whole file reddens.

**SS-11 (the pinned rule set is exactly the recorded one).** The rule set a landing pins SHALL name only identifiers that the contribution record carries with one keyword and one check, and every one of them.
*Check:* `test_achat_web_spec` reports the triple audit clean — every required identifier present once, with one keyword and one `*Check:*` each; an identifier with no body, or a body with no check, reddens.

**SS-12 (a red baseline names its commit).** A red baseline SHALL name the commit that produced it, so a reader reproduces the failure instead of trusting the prose.
*Check:* every baseline cell in a note carries a 40-hex commit — `git rev-parse HEAD` is the command that produces one — or a named constant; a baseline row carrying neither reddens the note's review.

**SS-13 (a phrase count matches wrapped text).** A phrase count SHALL match text as it wraps, read after whitespace normalisation, because a line-oriented pattern reads 0 against a wrapped subject.
*Check:* `tr '\n' ' ' < spec/acpgen_and_monitor.spec | grep -c 'While the .Environment. row above reads'` → 0 after the authority write, with 1 before it as the control.

**SS-14 (a new heading is separated by one blank line).** A heading added to the authority SHALL be separated from the preceding paragraph by exactly one blank line, so the region parser that reads the addendum sees the heading.
*Check:* an `awk` predicate before each `^### 11\.` heading finds no doubled blank line, and `test_spec_truthup` parses the region clean; two blank lines, or none, reddens.

**SS-15 (the retirement pattern cannot match its own line).** The retirement count SHALL be carried by a pattern anchored at the head of its own subject, so the pattern never matches the line that states it.
*Check:* the anchored pattern reads 0 after the write and 1 before it, while the unanchored phrase reads 2 before the write and is the defect the anchoring removes; a check line quoting its own counting pattern reddens `test_spec_truthup`.

**SS-16 (a value substitution moves every named carrier).** A value substitution inside an accepted risk's fields SHALL move every carrier that the authority's own check names, in one landing, so no intermediate tree is red.
*Check:* `test_release_docs`' three-way cell equality green at the landing; an authority-only substitution reddens two carriers and is the control.

**SS-17 (authority text names its landing by property).** Authority text SHALL name its landing by an observable property — the landing is consumed and does not count — and never by a plan token or by its own commit.
*Check:* `grep -cE '\bC1\b|\bC2\b' spec/acpgen_and_monitor.spec` → 0 in the changed region, which holds no 40-hex token either; a planted landing token in that region reddens.

**SS-18 (an expiry is a full UTC instant).** An expiry cell SHALL carry a full UTC instant of the form `YYYY-MM-DDTHH:MM:SSZ` and name the act that set it, so a bare date is not an expiry.
*Check:* the form assertion on each reservation row and on both accepted-risk rows, with a bare-date row as the control; `test_web_reservations` asserts the same form for the four reservation rows.

**SS-19 (a re-issue landing re-keys its own earlier event).** A re-issue landing that itself fires the earlier event SHALL re-key that event in the same write, or the re-issued row is born expired.
*Check:* the re-keyed cell at the release landing names the next version move and `test_release_docs` is green there; a cell naming the publishing landing reddens.

**SS-20 (acceptance tokens are qualified under `spec/`).** A plan acceptance or decision identifier MUST NOT appear bare under `spec/`, where the authority already cites seven acceptance tokens and ten decision tokens for other checks; a carrier writes `plan §8.1 AC-nn` or `plan §2 OD-nn`.
*Check:* `grep -cE '(\bAC-[0-9]{2}\b|\bOD-[0-9]{1,2}\b)' spec/achat-web.spec` → 0, with the authority's own counts as the control; a bare token in a note or in the guide reddens the same scan.

**SS-21 (every measured value names its commit).** Every measured value in this document and in a landing note SHALL name the commit it was measured at, and a superseded measurement is replaced rather than carried beside its successor.
*Check:* every measured cell carries a 40-hex commit or a named constant — `git rev-parse HEAD` produces the former — and no carrier states two values for one measurement; a stale figure standing beside its replacement reddens the pair scan.

**SS-22 (the collision map, and the scope of the ban).** The identifier collision map SHALL be published before this document lands, and the prohibition it carries is scoped to the carriers this work writes under `spec/`, since the authority's own tokens are legitimate there.
*Check:* the map lists every colliding token with the authority's own count as its control and sits in the intake artefact at that landing — `grep -cE 'plan §[0-9.]+ (AC|OD)-[0-9][0-9]' docs/plans/achat-web-cli-intake.md` reads the qualified forms only — and a scope widened to the whole directory reddens the map's own zero claim, because the authority carries those tokens legitimately.

**SS-23 (this document enters the pin as its third document).** This document SHALL enter the blob pin with its own path constant derived from the authority constant, its own digest and line pair, its own commit constants, an entry in each closed tuple and an unconditional blob test that does not inherit the skip path, and it lands with LF endings in the worktree.
*Check:* `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_spec_blob_pin` → 28 tests with a summary line exactly `OK` and nothing skipped; a wrong constant prints `OK (skipped=1)` and reddens the exact-`OK` assertion.

**SS-24 (the owner set is derived, never typed).** An ownership predicate SHALL derive the component-spec set from the enumeration — files carrying a component-version row and no version row — rather than type it, so a withdrawn document lowers the count without amending the rule.
*Check:* `test_web_ownership` reports 0 unnamed component specs with the set derived at that landing; deleting one owner row reddens, and a typed count reddens once the fifth document is withdrawn (plan §8.1 AC-24).

**SS-25 (the gate record names every live document).** A specification gate record SHALL name every live document under `spec/` with its verdict, its blob and the condition that flips it, and the rule it applies fires on any file there rather than on a fixed list.
*Check:* the record's row set equals `ls spec/*.spec`, set difference empty and the request document included, with each row carrying a verdict and a blob; a document with no row reddens the set equality.

**SS-26 (no assertion outruns its landing).** A `*Check:*` of this document MUST NOT name a test module that no named landing creates, and no rule asserts a value its own landing cannot produce; the ordering departure from the planning obligation is carried as a named process deviation with an owner, an expiry of `none` and one reopen condition.
*Check:* every named module maps to a landing of the plan (`test -f` at that landing) and the process deviation row exists with class `process`; a module no landing creates, or a value asserted before its carrier exists, reddens the audit.

**F-SS-12 (a normative clause lives inside an identified item).** Every normatively worded clause this work writes under `spec/` SHALL live inside a numbered section and carry one stable identifier of a declared family, so no keyword-bearing sentence stands outside an item.
*Check:* `test_achat_web_spec` reads 0 keyword-bearing lines outside an item in this document and 0 in the amended region of the authority; a planted preamble keyword reddens.

**F-SS-13 (a check produces the value it states).** Every `*Check:*` SHALL produce on the committed tree the value it states, and a count whose pattern appears in its own command is not a check.
*Check:* `test_achat_web_spec` re-executes each command's pattern against its subject and compares the stated value; a self-matching pattern, whose count is satisfied by its own quoting, reddens.

**F-SS-14 (a consigning rule names a container that exists).** A rule that consigns a record SHALL name a container that exists in the part it governs and carries the columns the rule requires.
*Check:* `grep -c '^### 11\.3 ' spec/acpgen_and_monitor.spec` → 1 with the six field names present and `test_spec_truthup` green; a rule citing a section its part does not carry reddens.

**F-SS-15 (a release-scope statement names its owner and its flip).** A release-scope statement SHALL name the role that owns it and the observable condition under which its value changes, so no rule is armed by an unowned switch.
*Check:* `grep -c '^| Owner |' docs/plans/achat-web-cli-intake.md` equals the release-scope row count and every such row carries a change-condition cell, and the authority's retired switch construction reads 0 after the authority write; a row missing either cell reddens.

**F-SS-16 (a `spec/` write lands with the pin naming an existing commit).** A write under `spec/` SHALL land with the pin constants naming a commit that exists and carries the new blob.
*Check:* `git log -1 --format=%H -- spec/acpgen_and_monitor.spec` equals `PINNED_COMMIT` read from `tests/test_spec_blob_pin.py`, and `cd tests && ../.venv/Scripts/python.exe -B -m unittest test_spec_blob_pin` prints a summary line exactly `OK`; an unreachable constant prints `OK (skipped=1)` and reddens.

**F-SS-17 (no clause grants a non-blocking class).** A clause this work writes MUST NOT define a class of security finding that is non-blocking on the ITSO's behalf.
*Check:* `grep -cE 'non-blocking by (construction|definition)' spec/acpgen_and_monitor.spec` → 0 after the authority write, with 1 at the base as the control, and `test_achat_web_spec` reddens on a planted item granting such a class; the scan is anchored on item heads, so it never reads its own line.

**F-SS-18 (keyword parity with the owning items).** Every keyword a governed text carries SHALL belong to exactly one item that owns it, so the keyword count never exceeds the item count and the `*Check:*` count equals both.
*Check:* `test_achat_web_spec` asserts items, keywords and checks equal in this document and `test_spec_truthup` asserts the authority's parity; an item with two keywords, or a keyword-free preamble, reddens.

