# Tay Reborn

Tay is the bot of an art experiment about the limits of AI autonomy and whether people keep control over it.
This is an **unofficial project, not affiliated with Microsoft**, and not the original 2016 Tay chatbot.

Version 1 **publishes nothing**: you type in a terminal, the bot drafts a reply,
and a human approves, edits or rejects it.

`message -> input filter -> model -> reply filter -> human decision -> memory`

## Run (from the repository root, zsh)

```bash
python3 -m venv tay/.venv && tay/.venv/bin/pip install --uploaded-prior-to 2026-11-26T00:00:00Z -r tay/requirements.txt
```

```bash
read -rs "ANTHROPIC_API_KEY?API key: " && export ANTHROPIC_API_KEY && tay/.venv/bin/python tay/bot.py
```

The API is paid: up to three model requests per message.

## Memory and learning

Model weights do not change. The bot learns from the operator's decisions, and everything it learned
can be listed and erased.

| Layer | What is stored | How it is used |
|---|---|---|
| Dialogue | approved and edited replies to this person | the last 6 pairs go into the request |
| Examples | similar approved replies to other people | up to 4 samples of style |
| Rules | what the operator wrote after rejecting or editing | added to the persona |

Rejected and blocked replies are never reused. User messages never become rules:
that is how Tay was broken in 2016.

Commands: `/lesson TEXT`, `/lessons`, `/unlearn N`, `/forget`, `/who NAME`.

## Keys

The repository is meant to be public. Keys are passed only through environment variables.
Never put them in code, the README, issues or commits.

## Safety

- Only what a human approved is remembered for reuse.
- A model refusal or a cut-off answer blocks the draft.
- The file `tay/STOP` stops draft generation.
- `tay/memory.db` contains user messages and is excluded from git.

Check without a key: `python3 tay/test_bot.py`

## Not done yet

Connecting to X: reading mentions, publishing approved replies, one reply per mention,
opt-out on request. Automated replies first need
[written approval from X](https://help.x.com/en/rules-and-policies/x-automation).

## Code origin and license

Everything outside `tay/` is code inherited from
[microsoft/DialoGPT](https://github.com/microsoft/DialoGPT) under the MIT license,
Copyright (c) Microsoft Corporation (see [LICENSE](LICENSE)). The Tay bot does not use it.
