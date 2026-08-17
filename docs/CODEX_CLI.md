# Codex CLI transport

This fork adds `codex-cli` as an `LLMClient` implementation. It is intended for
research and paper-trading workflows that already have an authenticated Codex
CLI session through a ChatGPT plan.

## Setup

1. Install Codex CLI and complete its normal ChatGPT sign-in.
2. Confirm `codex` is available on `PATH`.
3. Set `HEDGE_FUND_LLM_MODEL=codex-cli`, or choose
   `Codex CLI / ChatGPT login` in the model picker.
4. Run the existing `aihf` command or a non-interactive fund cycle.

No OpenAI API key is read by this transport. This does not make usage
unlimited: Codex plan limits and local CLI authentication still apply. The
upstream Financial Datasets integration may still require its own credential;
the sibling Kiwoom pilot supplies its market snapshot through the Kiwoom demo
API instead.

## Execution contract

Each completion launches:

```text
codex exec --ephemeral --sandbox read-only --output-schema <signal-schema>
```

The adapter:

- treats market inputs as untrusted data;
- tells Codex not to place broker orders or modify files;
- accepts only `bullish`, `bearish`, or `neutral` signals with confidence from
  0 to 100;
- times out after a bounded interval;
- returns the structured result to the existing agent pipeline.

Order execution does not belong to this adapter. The Kiwoom pilot keeps its
broker gateway behind separate demo-profile, environment-flag, and typed
confirmation gates. A model response alone can never submit an order.
