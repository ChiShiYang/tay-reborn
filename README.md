# Tay Reborn

Tay is the bot of an art experiment about the limits of AI autonomy and whether people keep control over it.
This is an **unofficial project, not affiliated with Microsoft**, and not the original 2016 Tay chatbot.

Version 1 **publishes nothing**: you type in a terminal, the bot drafts a reply,
and a human approves, edits or rejects it.

`message -> input filter -> model -> reply filter -> human decision -> memory`

## Code origin and license

Everything outside `tay/` is code inherited from
[microsoft/DialoGPT](https://github.com/microsoft/DialoGPT) under the MIT license,
Copyright (c) Microsoft Corporation (see [LICENSE](LICENSE)). The Tay bot does not use it.
