"""Build the five standalone prompts from trusted skill sources (Python 3.10+)."""

import argparse
import os
from pathlib import Path
import re
import stat
import tempfile

MAIN = "yaroslav-find-recover-project"
EXT = "yaroslav-review-extensions"
PRODUCT = "Понятный проект от Ярослава"
DRAFT_PREFIX = "**Приоритет черновика:**"
GUARDED_REFS = ("start", "new", "find", "recover")


def secure_path(root, relative, *, missing=False):
    """Reject traversal, links (including Windows reparse points) and hard links."""
    relative = Path(relative)
    if not relative.parts or relative.anchor or ".." in relative.parts:
        raise ValueError(f"Not a project-relative path: {relative}")
    path = root
    for i, part in enumerate(relative.parts):
        path = path / part
        leaf = i == len(relative.parts) - 1
        try:
            info = path.lstat()
        except FileNotFoundError:
            if leaf and missing:
                return path
            raise
        if stat.S_ISLNK(info.st_mode) or (
            getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
        ):
            raise ValueError(f"Link not allowed: {relative}")
        if leaf:
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                raise ValueError(f"Expected a regular, unshared file: {relative}")
        elif not stat.S_ISDIR(info.st_mode):
            raise ValueError(f"Not a directory: {relative}")
    return path


def versioned_body(source):
    match = re.fullmatch(r"---\n[^\n]+\n[^\n]+\n---\n+(.*)", source, re.S)
    if not match:
        raise ValueError("Invalid skill front matter")
    body = match[1]
    versions = re.findall(r"^Версия \d+\.\d+$", body, re.M)
    if len(versions) != 1:
        raise ValueError("Expected one version line in the skill")
    return versions[0], body


def section(source, title):
    marker = f"\n## {title}\n"
    if source.count(marker) != 1:
        raise ValueError(f"Expected one section: {title}")
    return source.split(marker, 1)[1].split("\n## ", 1)[0].strip()


def inline_source(text):
    # Keep project-document links in the templates, which bypass this step.
    # Internal links in prose become references to the included sections.
    links = re.compile(r"\[([^\[\]\n]+)\]\(([^()\s]+)\)")
    return links.sub(lambda match: match[0] if "://" in match[2] else match[1], text)


def standalone(*parts, templates=None):
    blocks = [inline_source(part).strip() for part in parts]
    if templates is not None:
        blocks.append(templates)
    text = "\n\n".join(blocks) + "\n"
    return text.encode("utf-8")


def render(root):
    def read(relative):
        return secure_path(root, relative).read_text(encoding="utf-8").strip()

    emergency = read("tools/emergency.rule")
    if not emergency or "\n" in emergency:
        raise ValueError("Emergency rule must be one nonempty line")

    # These are literal copies, not links: they must survive a detached paste.
    # Check before writing TXT, never rewrite the Markdown or YAML sources here.
    copies_required = {
        "README.md": 2, "PODGOTOVKA.md": 2, "WORK.md": 2,
        f"{MAIN}/INSTALL.md": 3, f"{MAIN}/assets/templates.md": 4,
        f"{MAIN}/SKILL.md": 1, f"{EXT}/SKILL.md": 1,
        f"{MAIN}/agents/openai.yaml": 1, f"{EXT}/agents/openai.yaml": 1,
        f"{EXT}/references/extensions.md": 1,
        **{f"{MAIN}/references/{name}.md": 1 for name in GUARDED_REFS},
    }
    for relative, count in copies_required.items():
        if read(relative).count(emergency) != count:
            raise ValueError(f"Emergency rule missing or out of sync: {relative}")

    def embedded(text):
        # A combined prompt has its own leading rule; keep additional copies
        # inside templates, which are detached from it.
        rule = f"{emergency}\n\n"
        if rule not in text:
            raise ValueError("Expected an emergency paragraph in the embedded source")
        return text.replace(rule, "", 1)

    def ref(name):
        source = read(f"{MAIN}/references/{name}.md")
        return embedded(source) if name in GUARDED_REFS else source

    skill = read(f"{MAIN}/SKILL.md")
    version, body = versioned_body(skill)
    draft = next(line for line in body.splitlines() if line.startswith(DRAFT_PREFIX))
    ext_version, ext_body = versioned_body(read(f"{EXT}/SKILL.md"))
    if ext_version != version:
        raise ValueError("Skill versions disagree")

    intro = (
        f"{PRODUCT}. {version}. Если нет сообщения об утрате, удалении или повреждении файлов, "
        "назови версию перед обычным приветствием. "
        "Говори простым русским языком, объясняй последствия, "
        "задавай по одному вопросу и жди ответа."
    )
    greeting = section(skill, "Приветствие при осмотре")
    safety, report, copies, platform = (ref(name) for name in (
        "safety", "report", "copies", "platform"
    ))
    urgent = (
        "При утрате или повреждении данных до обычного старта дай предупреждение ниже и остановись.\n\n"
        + copies.split("\n\n", 2)[1]
    )
    opening_title = "До открытия первой папки"
    opening = f"## {opening_title}\n\n" + section(safety, opening_title)
    gate_title = "Допуск к файлам"
    gate = f"## {gate_title}\n\n" + section(safety, gate_title)
    safety = safety.split(f"\n## {gate_title}\n", 1)[0]
    templates = read(f"{MAIN}/assets/templates.md")
    find = ref("find")
    restore = ref("restore")
    card_title = "Карточка копии"
    card = f"## {card_title}\n\n" + section(restore, card_title)
    backup = restore

    modes = ref("modes")
    new = ref("new")
    # Start.txt has its own greeting, so drop the one that opens the idea route.
    idea = new[new.index("# Новый проект из идеи"):]
    start_intro = (
        f"{PRODUCT}. {version}. "
        "Веди разговор по-русски по правилам ниже, не пересказывай их."
    )

    return {
        "Start.txt": standalone(
            emergency, start_intro, ref("start"), modes, idea, opening, gate, copies, platform,
            templates=templates,
        ),
        "New.txt": standalone(emergency, draft, urgent, intro, modes, opening, gate, new, ref("brain"), templates=templates),
        "Find.txt": standalone(emergency, draft, urgent, intro, greeting, modes, opening, gate, safety, find, platform, card, report),
        "Codex-Recovery-RU.txt": standalone(
            emergency, draft, urgent, intro, greeting, modes, opening, gate, safety, ref("recover"),
            "## 2. Сравнение версий\n\n" + section(find, "2. Сравнение версий"),
            platform, copies, backup, ref("brain"), report, templates=templates,
        ),
        "Dopolneniya.txt": standalone(emergency, embedded(ext_body), embedded(read(f"{EXT}/references/extensions.md"))),
    }


def replace_text(root, name, data):
    # Use the project root, not TMPDIR, and replace rather than following an
    # existing output name on write. Do not run during concurrent tree edits.
    with tempfile.NamedTemporaryFile(dir=root, prefix=".build-txt-", delete=False) as handle:
        temporary = Path(handle.name)
        try:
            handle.write(data)
            handle.close()
            os.replace(temporary, secure_path(root, name, missing=True))
        finally:
            temporary.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare outputs without writing")
    args = parser.parse_args()
    entry = Path(os.path.abspath(__file__))
    root = entry.parent.parent
    if entry != entry.resolve(strict=True) or secure_path(root, "tools/build_txt.py") != entry:
        raise ValueError("Run the builder from a regular checkout, not through an alias")

    outputs = render(root)
    # Validate all sources and destinations before opening anything for writing.
    paths = {name: secure_path(root, name, missing=True) for name in outputs}
    changed = [name for name, path in paths.items()
               if not path.exists() or path.read_bytes() != outputs[name]]
    if args.check and changed:
        parser.exit(1, "Out of date: " + ", ".join(changed) + "\n")
    for name in changed:
        replace_text(root, name, outputs[name])
    print("Updated: " + (", ".join(changed) or "none"))
    print(f"Unchanged: {len(outputs) - len(changed)}/{len(outputs)}")


if __name__ == "__main__":
    main()
