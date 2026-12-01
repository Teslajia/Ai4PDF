"""Recover simple inline scripts from PDF geometry, without guessing from prose.

The original paragraph text/IDs and translation cache keys stay unchanged. Only
unambiguous, math-font-backed tokens are offered for translation and display.
"""
from collections import Counter, defaultdict
import re

MATH_FONT = re.compile(r'(?:CMMI|CMSY|CMBX|MSAM|MSBM|MATH|SYMBOL|STIX)', re.I)
SYMBOLS = {'▽': r'\triangledown', '∇': r'\nabla', 'α': r'\alpha', 'β': r'\beta',
           'γ': r'\gamma', 'δ': r'\delta', 'θ': r'\theta', 'λ': r'\lambda',
           'μ': r'\mu', 'σ': r'\sigma', 'φ': r'\phi', 'ω': r'\omega',
           'Δ': r'\Delta', 'Σ': r'\Sigma', 'Ω': r'\Omega', '−': '-'}
BASE = re.compile(r'(?<![A-Za-z0-9_])([A-Za-zαβγδθλμσφωΔΣΩ▽∇])$')
SCRIPT = re.compile(r'[A-Za-z0-9αβγδθλμσφωΔΣΩ+−=,\-]{1,16}$')


def token_pattern(plain):
    return re.compile(r'(?<![A-Za-z0-9_\\])' + re.escape(plain) + r'(?![A-Za-z0-9_])')


def tex_chars(text):
    return ''.join(SYMBOLS.get(c, c) + (' ' if c in SYMBOLS and SYMBOLS[c].startswith('\\') else '') for c in text).strip()


def inline_math(lines, source):
    candidates = defaultdict(Counter)
    for line in lines:
        if abs(line.get('dir', (1, 0))[0] - 1) > .01:
            continue
        spans = line.get('spans', [])
        for index, base in enumerate(spans):
            # A superscript after a prose word may be a footnote, not a power.
            match = BASE.search(base['text'].rstrip())
            if not match or not base.get('origin') or not base.get('size'):
                continue
            letter = match[1]
            if not (MATH_FONT.search(base.get('font', '')) or letter in SYMBOLS
                    or (base.get('flags', 0) & 2 and base['text'].strip() == letter)):
                continue
            size = base['size']; x = base['bbox'][2]; baseline = base['origin'][1]
            plain = letter; scripts = {}; last = None
            for span in spans[index+1:]:
                value = span['text'].strip()
                if not value or not SCRIPT.fullmatch(value) or not span.get('origin'):
                    break
                delta = span['origin'][1] - baseline
                side = '^' if delta < -size*.12 else '_' if delta > size*.10 else None
                anchor = x if side == last else base['bbox'][2]
                if (side is None or not size*.35 <= span['size'] <= size*.85
                        or not anchor-size*.4 <= span['bbox'][0] <= anchor+size*.5):
                    break
                if side in scripts and (last != side or abs(span['origin'][1]-previous_y) > size*.08):
                    break
                scripts[side] = scripts.get(side, '') + value
                plain += value; last = side; previous_y = span['origin'][1]
                # Sub- and superscripts can start at the same x coordinate.
                x = span['bbox'][2]
            if scripts:
                tex = tex_chars(letter) + ''.join(side+'{'+tex_chars(value)+'}' for side,value in scripts.items())
                candidates[plain][tex] += 1
    result = []
    for plain, forms in candidates.items():
        occurrences = len(token_pattern(plain).findall(source))
        # Do not reinterpret a token if the paragraph also uses it as ordinary
        # text, or uses the same flattened spelling for different formulas.
        if len(forms) == 1 and 0 < occurrences <= sum(forms.values()):
            result.append({'plain': plain, 'tex': next(iter(forms))})
    return result


def translation_math_source(source, formulas):
    if not formulas:
        return source
    forms = defaultdict(set)
    for item in formulas:
        forms[item['plain']].add(item['tex'])
    replacements = {plain: next(iter(values)) for plain,values in forms.items() if len(values) == 1}
    if not replacements:
        return source
    pattern = re.compile(r'(?<![A-Za-z0-9_\\])(' + '|'.join(re.escape(s) for s in sorted(replacements, key=len, reverse=True)) + r')(?![A-Za-z0-9_])')
    # Respect explicit math/code supplied by a manual text edit.
    protected = re.compile(r'(`+)[\s\S]*?\1|\\\([\s\S]*?\\\)|\\\[[\s\S]*?\\\]|\$\$[\s\S]*?\$\$|\$[^\n$]+\$')
    parts = []; start = 0
    for match in protected.finditer(source):
        parts.append(pattern.sub(lambda m: r'\('+replacements[m[0]]+r'\)', source[start:match.start()]))
        parts.append(match[0]); start = match.end()
    parts.append(pattern.sub(lambda m: r'\('+replacements[m[0]]+r'\)', source[start:]))
    return ''.join(parts)
