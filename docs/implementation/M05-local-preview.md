# M05 local text preview

The user selected the free option. Qwen3.5 0.8B now runs through the dedicated
local Ollama service. No paid API is configured. M05 remains in progress.

## Evidence

108 automated tests pass. Four real model probes are preserved in
evidence/M05-model-evaluation.json: arithmetic, supplied context, missing history, and
an unsupported file action. Responses took 3.11, 0.74, 1.87 and 2.47 seconds.
The initial larger dashboard context took about eight seconds. The rendered
chat correctly answered that the synthetic project codename is Amber.

Ollama 0.35.0 reports 100% CPU, about 1.2 GB loaded memory, and 8192 context.
The official model download is approximately 1 GB. Family benchmark scores
are not evidence for this small model's quality on this computer.

The file-action response declined execution but loosely mentioned possible
local operations if tools were installed. No tools exist in this adapter;
the UI explicitly labels that restriction. Model wording is not authority.

## Launch and scope

Start Dashboard.cmd starts the dedicated Ollama process when absent and the
dashboard. Open http://127.0.0.1:8765/#chat. Ctrl+C stops the dashboard;
Ollama remains running and unloads idle weights after five minutes.

Ollama binds 127.0.0.1:11435 with OLLAMA_NO_CLOUD=1 and stores models inside
.runtime/models. The adapter pins the model digest and rejects remote model
metadata. No proxy, redirect, cloud fallback, or tool calls are supported.
Synthetic policy separately authorizes processing and delivery. Memory is
checked again before delivery; revoked or changed context withholds output.

Use non-sensitive test prompts only. There is no real-user authentication or
personal-data admission. The local OS user is outside the security boundary.
Prompts and answers are not saved as transcripts; policy receipts retain
digests, not prompt text. Each question gets fresh project context and an
explicit missing-history notice. Previous chat messages are not included.
One generation runs at a time, and the dashboard waits during that request.
Deadlines withhold late output; they cannot undo inference already performed.

## Remaining M05 work

Route selection and the bounded local preview are implemented. Persistent
conversation, broader quality evaluation, and combined continuity acceptance
remain open. This is not completed M05 or v0.2 production acceptance.

Sources: https://ollama.com/library/qwen3.5:0.8b and
https://docs.ollama.com/api/chat.
