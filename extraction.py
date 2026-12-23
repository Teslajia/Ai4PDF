"""Stable paragraph identifiers and initial PDF geometry."""
import re

import pymupdf as fitz


def split_text(text, limit=2200):
    while len(text) > limit:
        cut = max(text.rfind('. ', 0, limit), text.rfind('。', 0, limit), text.rfind(' ', 0, limit))
        cut = cut + 1 if cut > limit // 2 else limit
        yield text[:cut].strip()
        text = text[cut:].strip()
    if text:
        yield text


def extract(doc, with_lines=False, progress=None):
    paragraphs, pages = [], []
    for number, page in enumerate(doc):
        if progress:progress('text',number+1)
        pages.append({'width': page.rect.width, 'height': page.rect.height, 'rotation': page.rotation})
        blocks = [b for b in page.get_text('dict')['blocks'] if b.get('type') == 0]
        width = page.cropbox.width
        # Respect full-width headings/figures, then read the left and right columns.
        left = [b for b in blocks if b['bbox'][2] < width * .58]
        right = [b for b in blocks if b['bbox'][0] > width * .42]
        if len(left) >= 3 and len(right) >= 3:
            wide = sorted([b for b in blocks if b not in left and b not in right], key=lambda b:b['bbox'][1])
            ordered, remaining = [], [b for b in blocks if b not in wide]
            for divider in wide:
                band = [b for b in remaining if b['bbox'][1] < divider['bbox'][1]]
                ordered.extend(sorted(band, key=lambda b:(b['bbox'][0] > width*.42, b['bbox'][1])))
                remaining = [b for b in remaining if b not in band]
                ordered.append(divider)
            blocks = ordered + sorted(remaining, key=lambda b:(b['bbox'][0] > width*.42, b['bbox'][1]))
        else:
            blocks.sort(key=lambda b:(round(b['bbox'][1]/4), b['bbox'][0]))
        # Some PDF producers emit a separate text block per visual line.
        # Join nearby lines of matching font and alignment before paragraph splitting.
        merged = []
        for block in blocks:
            if merged and block.get('lines') and merged[-1].get('lines'):
                previous = merged[-1]
                a, b = previous['lines'][-1], block['lines'][0]
                sa, sb = a['spans'][-1], b['spans'][0]
                gap = b['bbox'][1] - a['bbox'][3]
                same_style = sa['font'] == sb['font'] and abs(sa['size']-sb['size']) < .5
                if same_style and -.5 <= gap <= max(3,sa['size']*.65) and abs(a['bbox'][0]-b['bbox'][0]) < 4:
                    previous['lines'].extend(block['lines'])
                    previous['bbox'] = tuple(fitz.Rect(previous['bbox']) | fitz.Rect(block['bbox']))
                    continue
            merged.append(block)
        blocks = merged
        for block in blocks:
            groups, lines, previous = [], [], None
            for line in block.get('lines', []):
                text = ''.join(s['text'] for s in line['spans']).strip()
                if not text:
                    continue
                if previous and line['bbox'][1] - previous['bbox'][3] > max(4, (line['bbox'][3]-line['bbox'][1])*.55):
                    groups.append(lines); lines = []
                lines.append((text, line['bbox'], line)); previous = line
            if lines:
                groups.append(lines)
            for lines in groups:
                bounds = fitz.Rect(lines[0][1])
                for _, bbox, _ in lines[1:]:
                    bounds |= fitz.Rect(bbox)
                text = re.sub(r'(\w)-\s*\n(\w)', r'\1\2', '\n'.join(t for t, _, _ in lines))
                text = re.sub(r'\s+', ' ', text).strip()
                if not text:
                    continue
                for part in split_text(text):
                    paragraph = {'id': f'p{number+1}-{len(paragraphs)}', 'page': number+1, 'text': part, 'bbox':list(bounds)}
                    if with_lines:
                        paragraph['_lines'] = [line for _,_,line in lines]
                    paragraphs.append(paragraph)
    return paragraphs, pages
