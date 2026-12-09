# Launch page: copy deck

Derived from: ## 22. The console's web surface and its two declared listeners (normative)

Owner: `ui_designer` (`agents/ui_designer.md`). Every string below is the English text
the page shows (`AGENTS.md`, "Language"). Each string is the exact text of its element.

| Element | Text |
| --- | --- |
| Heading | Launch a run |
| Intro | One confirmed launch creates one run, and this window then follows it: its steps, its transcripts and its plan. |
| Legend of the flow | Flow |
| Spec label | Spec file under spec/ |
| Typed request label | Typed request |
| Typed request help | A typed request is launched as its own run. An empty request launches the spec file above. |
| Project label | Project |
| Project first option | The console's own checkout |
| Developers label | Developers at once |
| Deliver label | Deliver at the end |
| Deliver help | When the run completes, its task branch is merged and pushed, as the gates of the command line allow. |
| Phase label | Phase |
| Branch label | Branch |
| Branch help | A request begins on its own task branch, created before its first step; leave this empty to let the console derive the name from the request. |
| Launch button | Launch |
| Confirmation | Confirm the launch of one run? |
| Refused launch | The launch could not act: {reason}. |
| Launched | Launched run {run id}. |
| Catalogue not read | This agent's model catalogue could not be read on this machine. |
| Refresh models | Refresh models |
| No agent found | Disabled: no agent executable was found on this machine, so no agent can be chosen. |

## Writing rules

- Labels are nouns; buttons are verbs.
- A refusal names the field and the cause in one sentence, and never repeats the
  value the person typed.
- A reason for a disabled control is a sentence on the page, never a tooltip alone.
- No text refers to a requirement number to a person reading the page.
