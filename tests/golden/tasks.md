# Golden tasks — prompt → expected tool call

Manual / scheduled ergonomics check. **Never blocks CI** (no LLM in the gate).
Run these against a real model to confirm the generated tools are easy for the
model to select and call correctly. Add a row per behavior you care about.

| # | Prompt | Expected tool | Expected args | Notes |
| - | ------ | ------------- | ------------- | ----- |
| 1 | "List the available pets." | `listPets` | `{}` | read-only |
| 2 | "Show me pet number 1." | `getPet` | `{ "petId": "1" }` | path param |
| 3 | "Add a pet named Rex." | `createPet` | `{ "name": "Rex" }` | write; not read-only |

## How to run

1. Start the server over stdio with the sample config.
2. For each row, send the prompt to a model connected to the server.
3. Confirm the model selects the expected tool with the expected arguments.

A mismatch means the tool's name/description/annotations need tuning in
`config/api.yaml` (or a curated tool in `tools/custom/`) — not a CI change.
