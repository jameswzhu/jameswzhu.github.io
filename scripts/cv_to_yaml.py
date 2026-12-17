#!/usr/bin/env python3
"""Convert the moderncv LaTeX CV (resume_mix.tex) into _data/cv.yml for the website.

Usage:  python3 scripts/cv_to_yaml.py path/to/resume_mix.tex _data/cv.yml [--updated YYYY-MM-DD]

Reads \\section, \\subsection, \\cventry, \\shortentry and \\pubentry commands, in order.
Anything inside \\begin{comment} ... \\end{comment} is skipped, just like in the PDF.
"""
import argparse
import datetime
import html
import re
import sys

import yaml


# ---------------------------------------------------------------- LaTeX reading

def strip_comments(tex):
    """Drop % comments (but not \\%) and comment environments."""
    tex = re.sub(r'\\begin\{comment\}.*?\\end\{comment\}', '', tex, flags=re.S)
    return re.sub(r'(?<!\\)%[^\n]*', '', tex)


def read_group(tex, i):
    """tex[i] must be '{'. Return (content, index after the closing brace)."""
    assert tex[i] == '{'
    depth, j = 0, i
    while j < len(tex):
        c = tex[j]
        if c == '\\':
            j += 2
            continue
        if c == '{':
            depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0:
                return tex[i + 1:j], j + 1
        j += 1
    raise ValueError('unbalanced braces near: ' + tex[i:i + 80])


def read_args(tex, i, n):
    args = []
    for _ in range(n):
        while tex[i].isspace():
            i += 1
        a, i = read_group(tex, i)
        args.append(a)
    return args, i


def latex_to_html(s):
    """Convert the small set of LaTeX used in the CV into safe inline HTML."""
    s = ' '.join(s.split())                       # join wrapped lines
    out, i = [], 0
    while i < len(s):
        c = s[i]
        if c == '\\':
            m = re.match(r'\\([A-Za-z]+)\s*', s[i:])
            if m:
                cmd, i = m.group(1), i + m.end()
                if cmd in ('textbf', 'textit', 'emph', 'underline') and i < len(s) and s[i] == '{':
                    inner, i = read_group(s, i)
                    tag = {'textbf': 'strong', 'textit': 'em', 'emph': 'em', 'underline': 'u'}[cmd]
                    out.append(f'<{tag}>{latex_to_html(inner)}</{tag}>')
                elif cmd == 'href' and i < len(s) and s[i] == '{':
                    url, i = read_group(s, i)
                    text, i = read_group(s, i)
                    out.append(f'<a href="{html.escape(url, quote=True)}">{latex_to_html(text)}</a>')
                elif cmd == 'url' and i < len(s) and s[i] == '{':
                    url, i = read_group(s, i)
                    out.append(f'<a href="{html.escape(url, quote=True)}">{html.escape(url)}</a>')
                elif cmd in ('ae',):
                    out.append('æ')
                # other commands (spacing etc.) are dropped
                continue
            nxt = s[i + 1] if i + 1 < len(s) else ''
            if nxt in '&%$#_{}':
                out.append(html.escape(nxt)); i += 2; continue
            if nxt == '\\':                       # line break
                out.append(' '); i += 2; continue
            if nxt == ' ':
                out.append(' '); i += 2; continue
            i += 1
            continue
        if c == '$':                               # tiny math: superscripts like $^*$
            j = s.find('$', i + 1)
            math = s[i + 1:j] if j > i else ''
            m = re.fullmatch(r'\^\{?([^}]*)\}?', math.strip())
            out.append(f'<sup>{html.escape(m.group(1))}</sup>' if m else html.escape(math))
            i = j + 1 if j > i else len(s)
            continue
        if s.startswith('``', i):
            out.append('“'); i += 2; continue
        if s.startswith("''", i):
            out.append('”'); i += 2; continue
        if s.startswith('---', i):
            out.append('—'); i += 3; continue
        if s.startswith('--', i):
            out.append('–'); i += 2; continue
        if c == '~':
            out.append(' '); i += 1; continue
        if c in '{}':
            i += 1; continue
        out.append(html.escape(c, quote=False))
        i += 1
    return ' '.join(''.join(out).split())


# ---------------------------------------------------------------- conversion

ENTRY_ARGS = {'cventry': 6, 'shortentry': 6, 'pubentry': 6}
TOKEN = re.compile(r'\\(section|subsection|cventry|shortentry|pubentry)\s*(?=\{)')


def convert(tex):
    tex = strip_comments(tex)
    body = tex.split('\\begin{document}', 1)[-1]
    sections, sec, sub = [], None, None

    def current_entries():
        nonlocal sec, sub
        if sec is None:
            sec = {'title': '', 'groups': []}
            sections.append(sec)
        if sub is None:
            sub = {'title': '', 'entries': []}
            sec['groups'].append(sub)
        return sub['entries']

    pos = 0
    while True:
        m = TOKEN.search(body, pos)
        if not m:
            break
        kind = m.group(1)
        if kind in ('section', 'subsection'):
            (title,), pos = read_args(body, m.end(), 1)
            title = latex_to_html(title)
            if kind == 'section':
                plain = html.unescape(re.sub(r'<[^>]+>', '', title))
                sec = {'title': title, 'id': re.sub(r'[^a-z0-9]+', '-', plain.lower()).strip('-'), 'groups': []}
                sections.append(sec)
                sub = None
            else:
                if sec is None:
                    current_entries()
                sub = {'title': title, 'entries': []}
                sec['groups'].append(sub)
            continue
        args, pos = read_args(body, m.end(), ENTRY_ARGS[kind])
        a = [latex_to_html(x) for x in args]
        if kind == 'cventry':
            # {date}{institution}{role or degree}{location}{grade}{details}
            entry = {'date': a[0], 'title': a[1], 'subtitle': a[2], 'location': a[3],
                     'note': ' — '.join(x for x in (a[4], a[5]) if x)}
        elif kind == 'pubentry':
            # Publications: {date}{authors}{title}{}{}{venue}
            # Talks:        {date}{event}{talk title}{}{}{talk type}
            entry = {'date': a[0], 'title': a[2], 'subtitle': a[1], 'note': a[5]}
        else:
            # {date}{text}{}{}{}{note}
            entry = {'date': a[0], 'title': a[1], 'subtitle': ' '.join(x for x in a[2:5] if x), 'note': a[5]}
        current_entries().append({k: v for k, v in entry.items() if v})

    # drop empty groups/sections
    for s in sections:
        s['groups'] = [g for g in s['groups'] if g['entries']]
    return [s for s in sections if s['groups']]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('tex')
    ap.add_argument('out')
    ap.add_argument('--updated', help='date shown as "Last updated" (default: today)')
    opt = ap.parse_args()

    with open(opt.tex, encoding='utf-8') as f:
        sections = convert(f.read())
    if not sections:
        sys.exit('No CV sections found; refusing to write an empty CV.')

    updated = opt.updated or datetime.date.today().isoformat()
    data = {'updated': updated, 'sections': sections}
    header = ('# Generated from the Overleaf CV by scripts/cv_to_yaml.py.\n'
              '# Do not edit by hand: changes are overwritten the next time the CV syncs.\n')
    with open(opt.out, 'w', encoding='utf-8') as f:
        f.write(header)
        yaml.safe_dump(data, f, allow_unicode=True, sort_keys=False, width=1000)
    n = sum(len(g['entries']) for s in sections for g in s['groups'])
    print(f'Wrote {opt.out}: {len(sections)} sections, {n} entries')


if __name__ == '__main__':
    main()
