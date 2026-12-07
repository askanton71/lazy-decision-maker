# LazyDecisionMaker (LDM)

LDM gives developers and product teams a security review while a change is still
being designed. It builds a reusable project profile and uses it to explain the
risks in a proposed feature, integration, or dependency. Each review includes a
verdict, the evidence behind the risks, mitigations, and questions for the team.

## Run the prototype

Requires Python 3.10+ and a model served by one of the providers below. The local
preset uses Ollama on port 11434. In these examples, replace MODEL with an
installed model ID and provide your own architecture, dependency, and task files.

```powershell
python ldm.py --provider local --model MODEL profile architecture.md dependencies.md |
    Set-Content -Encoding utf8 project.local.json
python ldm.py --provider local --model MODEL review --profile project.local.json task.md
```

The review command also accepts task text on standard input using a single
hyphen as the task path. Output is JSON. A successful command exits with zero
for every verdict, including high risk. Input, API, and response validation
errors exit with a nonzero status.

| Provider | API key environment variable |
| --- | --- |
| local | None |
| openai | OPENAI_API_KEY |
| anthropic | ANTHROPIC_API_KEY |
| openrouter (synthetic tests only) | OPENROUTER_API_KEY |

Only explicitly selected files become model input. With a hosted provider,
the selected documents or the generated project profile and task are sent to
that provider. Choose inputs suitable for sharing with the configured provider.
Review the generated project profile before reuse and regenerate it when the
system changes. Treat the verdict as advisory and use the mitigations to write
security acceptance criteria.

### OpenRouter is for synthetic tests only

OpenRouter receives the submitted content and can route it to different
third-party model providers, including fallback providers. Providers may have
different logging and retention policies. Sending actual tasks, internal
architecture, customer data, or project profiles through this route can expose
confidential information. For actual project reviews, use a local model or a
direct provider approved by your organization for that data.
[OpenRouter provider routing](https://openrouter.ai/docs/guides/routing/provider-selection)
[OpenRouter data collection](https://openrouter.ai/docs/guides/privacy/data-collection)

For each OpenRouter command, put `--allow-openrouter-test-data` before
`profile` or `review` to confirm that every input is synthetic. The CLI
requires this confirmation before reading inputs or sending an API request.
The flag records your confirmation for that run. It cannot verify the origin
of the input.

## Linear pilot

Use a Linear personal API key with only **Read** permission, scoped to the
pilot team. Load the key from a local secret store into the `LINEAR_API_KEY`
environment variable. Find the project UUID using Linear's **Copy model UUID**
command on the project page.

```powershell
python linear_snapshot.py --project-id PROJECT_UUID |
    Set-Content -Encoding utf8 linear-snapshot.local.json
python ldm.py --provider local --model MODEL profile linear-snapshot.local.json
```

The export reads the selected project's description, issues, statuses and
comments. It writes JSON to standard output and makes no changes in Linear.
The export command itself makes requests only to Linear. Use a smaller set
of project material for profiling if the snapshot exceeds the CLI input limit.
Keep exported workspace data and credentials out of Git.
[Linear API key permissions](https://linear.app/docs/api-and-webhooks)

### Review one Linear issue

The pilot uses local Ollama to assess the issue against the project overview
and completed work. Start with a preview. Add `--publish` to post the review
to that issue using a team-scoped key with **Read** and **Create comments**.

```powershell
python linear_review.py --project-id PROJECT_UUID --issue ISSUE_ID --model MODEL
python linear_review.py --project-id PROJECT_UUID --issue ISSUE_ID --model MODEL --publish
```

The comment has a stable ID for the issue. An already published review is
skipped, so repeated runs do not create a second review or replace the first.
The comment is posted under the API key owner's Linear account.

## Project direction

The CLI covers project profiling, on-demand review, Linear export and manual
publication of a review to a Linear issue.
The next milestone is to accept signed task-created events, queue reviews, and
post the result back to Linear. Planned connectors include Jira and Slack.
The same review flow should work across connectors, with project context and
model configuration scoped to each workspace.
