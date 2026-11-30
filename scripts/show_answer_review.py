"""Print the EXP-056 dialogues for human approval."""

from evalaware.blackbox.answer_review import load, preview

if __name__ == "__main__":
    print(preview(load()), end="")
