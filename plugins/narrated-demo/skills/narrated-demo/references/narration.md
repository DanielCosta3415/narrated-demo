# Narration and timing

Codex of the current session reads evidence and authors semantic units; scripts only transform contracts. In tutorial introduce narrator and purpose, explain fields in simple language, orient before action, comment during useful long actions, confirm after. Dora reference: “Olá, o meu nome é Dora e neste vídeo irei demonstrar...”. Alex must introduce Alex. Narrator is synthetic, not evidence of a real attendee.

Preserve official spelling in text_display; use separately verified phonetic forms in text_tts or a project lexicon. Expand dates, money and acronyms understandably without changing meaning. A project's product names and foreign terms belong in its own lexicon, not global defaults.

Prepare normal-speed source spans. The lead hold covers preparatory speech and its readability window. The scheduler centers commentary when the action exceeds the commentary window by more than four seconds. Otherwise commentary starts 0.1 seconds into the action. The after phase waits for both the action and the commentary window to finish. Holds provide reading time. Never atempo audio to force fit. Rewrite or extend visuals.

Greeting and closing are authored units linked to an appropriate still frame; don't claim unseen implemented integrations. Short demo may omit during commentary. Reuse valid capture for revise-narration, but regenerate affected captions, sync and QA.

Check the speaker's name and grammatical agreement in both `text_display` and `text_tts`. Switching profiles leaves authored words unchanged.

| Profile | Introduction | Closing |
|---|---|---|
| Dora | Olá, o meu nome é Dora… | Obrigada por acompanhar. |
| Alex | Olá, o meu nome é Alex… | Obrigado por acompanhar. |

## How do I check the last action?

Use the [fixture example](../assets/units.example.json) only after matching its steps to your capture. For the full three-step example, say “A página mostra a confirmação do pedido fictício” only after observing the final message. Avoid claiming that a server stored data. In demo mode, after is optional. The scheduler reserves the longer of the full action including its lead and the speech windows, plus an ending margin. Confirm the last state visually.
