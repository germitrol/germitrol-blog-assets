#!/usr/bin/env python3
"""Add a Rank Math Table of Contents block to WordPress block markup.

Usage: python3 -I add_rankmath_toc.py in.html out.html

- Gives every core/heading block (h2-h4) an anchor (comment attr + id) if missing.
- Builds a rank-math/toc-block from those headings and inserts it after the
  first paragraph block (the intro). Any existing TOC block is replaced.
Format copied from a block Rank Math's editor saved on post 856 (Dec 2026).
"""
import html, json, re, sys, uuid

def slugify(text):
    s = html.unescape(re.sub(r'<[^>]+>', '', text)).lower()
    s = re.sub(r'[^\w\s-]', '', s)
    return re.sub(r'[\s_]+', '-', s).strip('-')

HEAD = re.compile(r'<!-- wp:heading(?: (\{.*?\}))? -->\n<h([2-6])([^>]*)>(.*?)</h\2>\n<!-- /wp:heading -->', re.S)

def main(src, dst):
    t = open(src, encoding='utf-8').read()
    t = re.sub(r'<!-- wp:rank-math/toc-block.*?<!-- /wp:rank-math/toc-block -->\n\n', '', t, flags=re.S)
    used, items = {}, []

    def fix(m):
        attrs = json.loads(m.group(1)) if m.group(1) else {}
        level = int(m.group(2)); inner = m.group(4)
        text = html.unescape(re.sub(r'<[^>]+>', '', inner)).strip()
        base = attrs.get('anchor') or slugify(text)
        n = used.get(base, 0); used[base] = n + 1
        anchor = base if n == 0 else f'{base}-{n+1}'
        a = {}
        if level != 2: a['level'] = level
        a['anchor'] = anchor
        items.append((level, text, anchor))
        ca = json.dumps(a, separators=(',', ':'), ensure_ascii=False)
        return (f'<!-- wp:heading {ca} -->\n<h{level} id="{anchor}" class="wp-block-heading">{inner}</h{level}>\n'
                f'<!-- /wp:heading -->')
    t = HEAD.sub(fix, t)
    if not items:
        raise SystemExit('no headings found')

    heads = [{"key": str(uuid.uuid4()), "content": x, "level": l, "link": '#' + a,
              "disable": False, "isUpdated": False, "isGeneratedLink": True} for l, x, a in items]
    attrs = json.dumps({"headings": heads, "listStyle": "ul"}, separators=(',', ':'), ensure_ascii=False)

    def li(i, depth):
        l, x, a = items[i]
        out = f'<li class=""><a href="#{a}">{html.escape(x, quote=False)}</a>'
        j = i + 1
        if j < len(items) and items[j][0] > l:
            kids = '<ul>'
            while j < len(items) and items[j][0] > l:
                s, j = li(j, depth + 1)
                kids += s
            out += kids + '</ul>'
        return out + '</li>', j
    lis, i = '', 0
    while i < len(items):
        s, i = li(i, 0); lis += s
    block = (f'<!-- wp:rank-math/toc-block {attrs} -->\n<div class="wp-block-rank-math-toc-block" id="rank-math-toc">'
             f'<nav><ul>{lis}</ul></nav></div>\n<!-- /wp:rank-math/toc-block -->\n\n')

    end = '<!-- /wp:paragraph -->\n\n'
    k = t.find(end)
    if k < 0: raise SystemExit('no paragraph block found')
    k += len(end)
    open(dst, 'w', encoding='utf-8').write(t[:k] + block + t[k:])

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
