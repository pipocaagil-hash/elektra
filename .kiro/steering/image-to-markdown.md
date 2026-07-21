---
inclusion: manual
---

# Skill: Transcribe Image to Markdown

When the user attaches an image and asks to transcribe, extract text, or convert it to Markdown (in English or Portuguese), follow these steps:

1. **Read the image carefully** — identify all visible text, structure, headings, lists, tables, code blocks, and any other content.
2. **Preserve structure** — use appropriate Markdown syntax:
   - Headings (`#`, `##`, `###`) for titles and sections
   - Bullet lists (`-`) or numbered lists (`1.`) where applicable
   - Tables (`| col | col |`) for tabular data
   - Code blocks (` ``` `) for code or monospaced content
   - Bold/italic for emphasis that was visually prominent
3. **Transcribe faithfully** — do not paraphrase or summarize unless the user explicitly asks. Reproduce the content as-is.
4. **Handle mixed languages** — if the image contains Portuguese or English (or both), transcribe in the original language of the image. Do not translate unless asked.
5. **Output format** — return the transcribed content inside a Markdown code block so the user can copy it cleanly, followed by a plain-text version below if helpful.
6. **Ask for clarification** only if the image is too blurry or ambiguous to read accurately.

## Trigger phrases (English and Portuguese)

This skill applies when the user says things like:
- "transcribe", "transcribe this", "transcribe this image"
- "convert to markdown", "convert to .md"
- "extract text from image"
- "document this", "document this image", "document this screen"
- "transcrever", "transcreva", "transcreva isso", "transcreva esta imagem"
- "converta para markdown", "converta para .md"
- "extraia o texto da imagem"
- "passe para .md"
- "documente isso", "documente esta tela", "documente esta imagem"

## Auto-activation rule

If the user posts an image **and** the message contains any of the trigger words above (in any language), apply this skill automatically without waiting to be explicitly referenced with `#image-to-markdown`.
