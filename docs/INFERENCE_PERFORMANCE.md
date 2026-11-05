# JARVIS inference performance baseline (opt-in)

This phase measures real laptop inference speed before changing models, contexts,
or the operational conversation path. PR #10's short diagnostic proved local
generation and narrow fictional continuity, not real-world responsiveness.

## How to run on the Windows endpoint

1. Fetch this feature branch and close any old JARVIS dashboard instance.
2. Start the existing dedicated local Ollama service via the normal JARVIS
   launcher. Keep the existing pinned Gemma E4B on 127.0.0.1:11435.
3. From the repository root, open PowerShell and run the command below.

    .\.venv\Scripts\python.exe tools\benchmark_streaming_inference.py --run

The benchmark explicitly executes **two** fixed synthetic, no-tool prompts
targeting approximately 150 words each. It runs only when --run is supplied,
does not retry failed calls, and prints timings/counts only. It does **not**
save model text, touch private memory, start a cloud request, download a model,
change the pin, or perform an action. The current production chat route is
unchanged and remains non-streaming.

Results include end-to-end time to first visible generated text, total wall
time, token count, and Ollama's reported evaluation throughput and load/prompt
evaluation time when available. These are not the same measurement: stream
display latency can improve the user's perceived responsiveness without
increasing generation speed. A model can be already warm on either run.

## Qualification boundaries

The code uses the existing exact pinned-digest verification before probing;
one attempt means two fixed model requests, each limited to 256 output tokens
and a 240-second deadline. A missing pin, remote model, malformed stream,
tool response, or incomplete generation fails closed. Tests use simulated
responses; real hardware must still be checked.

The operator's first real conversational test took about 37.95 seconds.
After collecting these metrics, compare two to three **explicitly approved**
local candidate settings or models with the same prompt, context, and hardware.
Evaluate quality as well as time to first text, throughput, memory pressure and
completion reliability before replacing the pinned model. Do not delete the
prior model or silently retune the production endpoint.

Next implementation gate: add a separately controlled end-to-end streamed
UI response while retaining session lifecycle, CSRF, Stop/cancellation,
read-only/permission restrictions and complete-turn history commits.
Do not deploy partial text as verified action evidence.
