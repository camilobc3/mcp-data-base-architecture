from __future__ import annotations

from dataclasses import dataclass
import re


@dataclass(slots=True)
class MarkdownSection:
    titulo_seccion: str
    contenido: str


_H1_RE = re.compile(r"^#\s+")
_H2_RE = re.compile(r"^##\s+(.*\S)\s*$")


def extract_h2_sections(markdown_text: str) -> list[MarkdownSection]:
    if not isinstance(markdown_text, str) or not markdown_text.strip():
        return []

    sections: list[MarkdownSection] = []
    current_title: str | None = None
    current_lines: list[str] = []

    for raw_line in markdown_text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        line = raw_line.rstrip()
        h2_match = _H2_RE.match(line)
        if h2_match:
            if current_title is not None:
                sections.append(_build_section(current_title, current_lines))
            current_title = h2_match.group(1).strip()
            current_lines = []
            continue

        if _H1_RE.match(line):
            # El H1 se ignora por regla de negocio del chunking.
            continue

        if current_title is not None:
            current_lines.append(line)

    if current_title is not None:
        sections.append(_build_section(current_title, current_lines))

    return [section for section in sections if section.contenido]


def _build_section(title: str, lines: list[str]) -> MarkdownSection:
    # Conserva saltos de párrafo internos, pero elimina ruido exterior.
    content = "\n".join(lines).strip()
    content = re.sub(r"\n{3,}", "\n\n", content)
    return MarkdownSection(titulo_seccion=title, contenido=content)
