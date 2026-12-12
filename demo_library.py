import os

from flowos_swarm.library import Library

BOOK = (
    "/workspace/.vibe/tool-results/ocr/"
    "f9da8b9c7d940e96a37061666b5709a0bbafe69265ce72cf3686899af8404351/transcript.md"
)

QUERIES = [
    "What is the Discovery Gate and why does nothing enter delivery without validation?",
    "Why does FlowOS use a Weekly Sync instead of a daily standup?",
    "What must a Retrospective always produce?",
    "What is the rule for AI in FlowOS?",
]


def main() -> None:
    lib = Library()
    if os.path.exists(BOOK):
        with open(BOOK, encoding="utf-8") as fh:
            added = lib.add_document("FlowOS-Book.pdf", fh.read())
        print(f"Library indexed: {added} chunks from FlowOS-Book.pdf\n")
    else:
        lib.add_document("FlowOS-Book.pdf", "The Discovery Gate: no task enters delivery without validation.")
        print("Library indexed: fallback excerpt (book transcript not found)\n")

    for q in QUERIES:
        print(f"Q: {q}")
        answer = lib.grounded_answer("FlowOSSwarm", q)
        print(f"A: {answer[:600]}\n")


if __name__ == "__main__":
    main()
