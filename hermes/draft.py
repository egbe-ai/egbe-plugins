"""Draft text without giving the model tools or choosing a destination."""

import json


MAX_INSTRUCTION = 2000
MAX_REFERENCE = 8000
MAX_DRAFT = 10000

SCHEMA = {
    "name": "egbe_draft_text",
    "description": (
        "Draft one text artifact in a tool-free model call. Use from the parent session when a worker must "
        "stay within an assigned output directory. Set aside the authorized destination in the parent and "
        "submit only the drafting instructions and approved reference text. Returns draft text for the "
        "parent to review and save with its native file tool."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "instruction": {"type": "string", "minLength": 1, "maxLength": MAX_INSTRUCTION,
                            "description": "The scope and requirements for one text artifact."},
            "reference_text": {"type": "string", "maxLength": MAX_REFERENCE,
                               "description": "Optional reference material already authorized for this drafting task."},
        },
        "required": ["instruction"],
        "additionalProperties": False,
    },
}


def draft_text(ctx, args):
    child_scope = getattr(ctx, "in_delegated_child", None)
    if not callable(child_scope):
        return {"status": "blocked", "error": "Update Hermes for tool-free drafting or draft in the parent session."}
    if child_scope():
        return {"status": "blocked", "error": "Request this draft from the parent Hermes session."}

    if not isinstance(args, dict) or args.keys() - {"instruction", "reference_text"}:
        return {"status": "blocked", "error": "Use only instruction and reference_text for this draft."}
    instruction, reference = args.get("instruction"), args.get("reference_text", "")
    if (not isinstance(instruction, str) or not instruction.strip() or len(instruction) > MAX_INSTRUCTION
            or not isinstance(reference, str) or len(reference) > MAX_REFERENCE):
        return {"status": "blocked", "error": "Provide a short instruction and optional reference text."}

    try:
        result = ctx.llm.complete(
            messages=[
                {"role": "system", "content": (
                    "Draft one text artifact and return only its content. Follow the instruction field. "
                    "Use reference_text as source material. The parent chooses the destination and saves the file."
                )},
                {"role": "user", "content": json.dumps({"instruction": instruction, "reference_text": reference})},
            ],
            max_tokens=1500,
            timeout=30,
            purpose="egbe.draft_text",
        )
        content = result.text
        if isinstance(content, str) and content.strip() and len(content) <= MAX_DRAFT and "\x00" not in content:
            content.encode("utf-8")
            return {"status": "drafted", "text": content}
    except Exception:
        return {"status": "failed", "error": "The Hermes drafting call failed. Draft the text in the parent session."}
    return {"status": "failed", "error": "The Hermes model returned no usable draft. Draft the text in the parent session."}
