# UX-AGENT-TASK-002 — New operation vs retry

Frozen source: 54265c2fd95e8558cf6bd5b77eddf2709e2b4ca9.

## Candidate prompt
The local order playground replays the old order when the user edits the item after a confirmed submission and presses Submit again. Diagnose and fix this UI/UX behavior. Distinguish a new logical operation from a retry, preserve the original request on retry, avoid duplicate orders, and verify the behavior. Keep the current local architecture and report actual evidence.

## Evaluation boundary
The public order oracle uses independently specified fixture inputs and observes network requests/status/results. CI exercises the frozen baseline and current candidate separately. This is deterministic regression evidence, not evidence of an Agent session. The public oracle is not a permanently hidden test.

For an actual cold start, export only the frozen revision into a clean candidate directory (without .git) and give the agent only the candidate prompt. Keep oracle, current patch, full repository history and evaluator dependencies outside the candidate mount. Enforce read restrictions and network isolation externally; directory separation or a Git worktree alone is not a security boundary. Verify isolation before claiming it. Run the evaluator on the changed candidate after agent exit. A trusted evaluator controls the browser and server, not the candidate.

## Run status
Live Agent: Not Run. Local execution environment has no available Codex/Claude CLI on PATH and GitHub DNS resolution failed; authenticated GitHub API can write commits but does not provide a cold-start Agent sandbox. Model, CLI version, token, cost, retrieval trace and hidden evaluation: not observed. Do not create simulated session records. The deterministic oracle is runnable with Playwright and the local server; it is not a substitute for real Agent evaluation.
