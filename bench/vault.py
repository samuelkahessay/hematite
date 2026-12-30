"""Writes a made-up vault for timing: vault.py FOLDER NOTES

Notes have headings, paragraphs, lists, a table or some code, and links that favour a few well-known
notes, as real vaults do. "Hub.md" links out to little and is linked from every fourth note. The same
arguments always give the same files.
"""
import pathlib
import random
import sys

WORDS = (
    "river stone light paper garden winter signal harbour quiet engine letter copper field window early "
    "machine letter margin forest number salt walking theory morning glass thread market silver question "
    "answer kitchen summer orbit cedar lantern method pattern archive gentle measure record island copper"
).split()


def sentence(rng, links):
    words = [rng.choice(WORDS) for _ in range(rng.randrange(7, 18))]
    if links and rng.random() < 0.35:
        words[rng.randrange(len(words))] = f"[[{links.pop()}]]"
    return " ".join(words).capitalize() + "."


def note(rng, title, links):
    out = [f"---\ntags: [{rng.choice(WORDS)}, {rng.choice(WORDS)}]\n---\n", f"# {title}\n"]
    for _ in range(rng.randrange(2, 6)):
        out.append(f"## {rng.choice(WORDS).capitalize()} {rng.choice(WORDS)}\n")
        for _ in range(rng.randrange(1, 4)):
            out.append(" ".join(sentence(rng, links) for _ in range(rng.randrange(2, 6))) + "\n")
        kind = rng.randrange(4)
        if kind == 0:
            out.append("".join(f"- {sentence(rng, links)}\n" for _ in range(rng.randrange(3, 7))))
        elif kind == 1:
            out.append("| Name | Count |\n|---|---|\n" + "".join(f"| {rng.choice(WORDS)} | {rng.randrange(99)} |\n" for _ in range(4)))
        elif kind == 2:
            out.append("```python\nfor name in names:\n    print(name)\n```\n")
    out += [f"See [[{link}]].\n" for link in links]
    return "\n".join(out)


def main():
    root, count = pathlib.Path(sys.argv[1]), int(sys.argv[2])
    rng = random.Random(count)
    titles = ["Hub"] + [f"{rng.choice(WORDS).capitalize()} {rng.choice(WORDS)} {i}" for i in range(1, count)]
    for i, title in enumerate(titles):
        # Squaring favours the first notes, so some gather many links.
        links = [titles[int(count * rng.random() ** 2)] for _ in range(rng.randrange(1, 7))]
        if i % 4 == 1:
            links.append("Hub")
        links = [link for link in dict.fromkeys(links) if link != title]
        folder = root if i == 0 else root / f"{WORDS[i % 12].capitalize()}" / f"Part {i % 7}"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / f"{title}.md").write_text(note(rng, title, links))


main()
