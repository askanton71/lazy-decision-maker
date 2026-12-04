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
| openrouter | OPENROUTER_API_KEY |

Only explicitly selected files become model input. With a hosted provider,
the selected documents or the generated project profile and task are sent to
that provider. Choose inputs suitable for sharing with the configured provider.
Review the generated project profile before reuse and regenerate it when the
system changes. Treat the verdict as advisory and use the mitigations to write
security acceptance criteria.

## Project direction

The CLI covers project profiling and on-demand review. The next milestone is a
Linear connector that accepts signed task-created events, queues reviews, and
posts the result back to the issue. Planned connectors include Jira and Slack.
The same review flow should work across connectors, with project context and
model configuration scoped to each workspace.
