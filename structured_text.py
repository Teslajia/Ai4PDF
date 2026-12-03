"""Repair text blocks interrupted by inline fractions; keep stored IDs intact.

This is a derived reading/translation view. It never rewrites document.json or
state.json, and never assigns an old translation to a changed paragraph.
"""
from collections import Counter, defaultdict
from hashlib import sha256
import re
import secrets
from statistics import median

import pymupdf as fitz
from pdf_geometry import infer_gutter, column_of, visible_drawings
from inline_math import tex_chars

MATH = re.compile(r'CMMI|CMSY|CMBX|MSAM|MSBM|MATH|SYMBOL', re.I)
SYMBOLS = {'∈':r'\in ', '×':r'\times ', '−':'-', '≤':r'\le ', '≥':r'\ge ',
           'ℝ':r'\mathbb{R}', 'ℂ':r'\mathbb{C}', '{':r'\{', '}':r'\}'}


def plain(line):
    return ''.join(s['text'] for s in line['spans']).strip()


def key(line):
    return tuple(round(v,2) for v in line['bbox']), plain(line)


def normalize(text):
    text=re.sub(r'(\w)-\s*\n(\w)',r'\1\2',text)
    return re.sub(r'\s+',' ',text).strip()


def rect(items):
    r=fitz.Rect(items[0]['bbox'])
    for item in items[1:]:r|=fitz.Rect(item['bbox'])
    return r


def raw_lines(page):
    result=[]
    for block in page.get_text('rawdict',flags=fitz.TEXTFLAGS_RAWDICT & ~fitz.TEXT_PRESERVE_IMAGES)['blocks']:
        for line in block.get('lines',[]):
            line=dict(line,spans=[s|{'text':''.join(c['c'] for c in s['chars'])} for s in line['spans']])
            if plain(line) and abs(line['dir'][0]-1)<.01:result.append(line)
    return result


def visual_rows(lines,size,gutter):
    seeds=[];small=[]
    for line in lines:
        spans=[s for s in line['spans'] if s['text'].strip()]
        main=[c for s in spans if s['size']>=size*.88 for c in s['chars'] if c['c'].strip()]
        if not main:small.append(line);continue
        baseline=median(c['origin'][1] for c in main)
        col=column_of(fitz.Rect(line['bbox']),gutter)
        row=next((r for r in seeds if r['column']==col and abs(r['baseline']-baseline)<.65),None)
        if row:row['lines'].append(line)
        else:seeds.append({'baseline':baseline,'column':col,'lines':[line]})
    for line in small:
        box=fitz.Rect(line['bbox']);col=column_of(box,gutter)
        options=[]
        for row in seeds:
            b=rect(row['lines']);y=row['baseline']
            # A spanning prose row owns scripts inside its horizontal extent,
            # even when their small boxes fall on one side of an inferred gutter.
            # Keep separate column rows isolated; do not extend a spanning row
            # sideways to capture neighboring text.
            same_row_column=row['column']==col or (row['column']==-1 and b.x0<=box.x0 and box.x1<=b.x1+.5)
            if (same_row_column and y-size*1.25<=box.y0 and box.y1<=y+size*.55
                    and box.x0>=b.x0-size*.5 and box.x1<=b.x1+size*2):
                options.append((abs((box.y0+box.y1)/2-(y-size*.35)),row))
        if options:min(options,key=lambda item:item[0])[1]['lines'].append(line)
        else:seeds.append({'baseline':box.y1,'column':col,'lines':[line]})
    return seeds


def math_char(c):
    value=SYMBOLS.get(c, tex_chars(c))
    return value+' ' if re.fullmatch(r'\\[A-Za-z]+',value) else value


def row_text(row,bars,size):
    chars=[]
    for line in row['lines']:
        for span in line['spans']:
            roman_script=bool(re.search(r'CMR',span['font']) and span['size']<=size*.85 and re.fullmatch(r'[A-Za-z ]{1,16}',span['text']))
            math=(bool(MATH.search(span['font'])) or roman_script or bool(re.search(r'CMR',span['font']) and not re.search(r'[A-Za-z]{3}',span['text']))
                  or bool(span.get('flags',0)&2 and re.fullmatch(r'[A-Za-z0-9αβγδθλμσφωΔΣΩ]',span['text'].strip())))
            for c in span['chars']:
                tex=r'\mathrm{'+c['c']+'}' if roman_script and c['c'].isalpha() else math_char(c['c'])
                chars.append(c|{'size':span['size'],'math':(math or c['c'] in SYMBOLS) and bool(c['c'].strip()),'tex':tex})
    taken=set();units=[];complex_math=False
    # Real horizontal PDF strokes distinguish a fraction from adjacent scripts.
    for bar in bars:
        if not rect(row['lines']).intersects(bar+(-.1,-size,.1,size)):continue
        above=[];below=[]
        for i,c in enumerate(chars):
            b=fitz.Rect(c['bbox']);cx=(b.x0+b.x1)/2;cy=(b.y0+b.y1)/2
            if i in taken or not c['math'] or c['size']>size*.85 or not bar.x0-.3<=cx<=bar.x1+.3:continue
            if bar.y0-size*.85<cy<bar.y0:above.append(i)
            if bar.y0<cy<bar.y0+size*.85:below.append(i)
        if not above or not below:continue
        if any(chars[i]['size']>size*.7 for i in above+below):continue
        a=''.join(chars[i]['tex'] for i in sorted(above,key=lambda i:chars[i]['bbox'][0]))
        b=''.join(chars[i]['tex'] for i in sorted(below,key=lambda i:chars[i]['bbox'][0]))
        taken.update(above+below)
        units.append({'c':'','tex':r'\frac{'+a+'}{'+b+'}','math':True,'size':size*.7,
                      'origin':(bar.x0,bar.y0+size*.175),'bbox':list(rect([chars[i] for i in above+below]))})
        complex_math=True
    # A hat is drawn above, and may be emitted before or after its base glyph.
    for i,c in enumerate(chars):
        if i in taken or c['c'] not in ('ˆ','^','¯'):continue
        a=fitz.Rect(c['bbox'])
        options=[(j,d) for j,d in enumerate(chars) if j not in taken and j!=i and d['math']
                 and re.fullmatch(r'[A-Za-z]',d['c']) and a.x0<d['bbox'][2] and d['bbox'][0]<a.x1
                 and .5<d['origin'][1]-c['origin'][1]<size*.8]
        if len(options)==1:
            j,d=options[0];taken.update((i,j))
            units.append(d|{'tex':('\\bar' if c['c']=='¯' else '\\hat')+'{'+d['tex']+'}'})
    units.extend(c for i,c in enumerate(chars) if i not in taken)
    units.sort(key=lambda c:(c['bbox'][0],c['origin'][1]))
    spaced=[]
    for unit in units:
        if (spaced and not spaced[-1]['c'].isspace() and not unit['c'].isspace()
                and not (spaced[-1]['math'] and unit['math'])
                and unit['bbox'][0]-spaced[-1]['bbox'][2]>size*.24):
            spaced.append(unit|{'c':' ','math':False})
        spaced.append(unit)
    units=spaced
    # Whitespace inside math may have the preceding script's baseline. It is
    # spacing, never a mathematical operand or a boundary between exponents.
    chunks=[];index=0
    while index<len(units):
        u=units[index]
        if not u['math']:
            chunks.append(u['c']);index+=1;continue
        run=[u];index+=1
        while index<len(units):
            next_unit=units[index]
            if next_unit['math'] and next_unit['bbox'][0]-run[-1]['bbox'][2]<size*.9:
                run.append(next_unit);index+=1
            elif next_unit['c'].isspace() and index+1<len(units) and units[index+1]['math']:
                index+=1
            else:break
        tex='';base=None;script=None;script_text=''
        def flush():
            nonlocal tex,script,script_text
            if script:tex+=script+'{'+script_text+'}'
            script=None;script_text=''
        for token in run:
            side=None
            if base and token['size']<=base['size']*.85:
                delta=token['origin'][1]-base['origin'][1]
                side='^' if delta<-base['size']*.1 else '_' if delta>base['size']*.1 else None
            if side:
                if script!=side:flush();script=side
                script_text+=token['tex']
                if token['c']=='×' or token['tex'].startswith('\\frac'):complex_math=True
            else:
                flush();tex+=token['tex'];base=token
        flush()
        chunks.append(r'\('+tex.strip()+r'\)')
    return ''.join(chunks).strip(),complex_math


def structured_paragraphs(pdf,paragraphs,fresh,analyses):
    by_page=defaultdict(list);locations=defaultdict(list)
    for p in fresh:locations[(p['page'],p['text'])].append(p)
    for p in paragraphs:by_page[p['page']].append(p)
    replacements={};removed=set()
    for number,page in enumerate(pdf,1):
        own=by_page[number];owners=defaultdict(set)
        for p in own:
            found=locations.get((number,p['text']),[])
            if found:
                for line in found.pop(0).get('_lines',[]):owners[key(line)].add(p['id'])
        kinds=analyses[number-1][1]
        lines=[l for l in raw_lines(page) if kinds.get(key(l),'text') in ('text','page-marker') and owners[key(l)]]
        samples=[s['size'] for l in lines for s in l['spans'] if len(s['text'].strip())>25]
        if not samples:continue
        size=median(samples)
        gutter=infer_gutter([l['bbox'] for l in lines if len(plain(l))>40],page.cropbox.width,minimum=1)
        rows=visual_rows(lines,size,gutter)
        parent={p['id']:p['id'] for p in own}
        def root(pid):
            while parent[pid]!=pid:pid=parent[pid]
            return pid
        for row in rows:
            ids=set().union(*(owners[key(l)] for l in row['lines']))
            row['ids']=ids
            # Display equations and short math labels do not become prose.
            words=re.findall(r'[A-Za-z]{3,}',' '.join(plain(l) for l in row['lines']))
            if len(words)>=4 and not any(len(owners[key(l)])>1 for l in row['lines']):
                first=next(iter(ids))
                for pid in ids:parent[root(pid)]=root(first)
        groups=defaultdict(list)
        for p in own:groups[root(p['id'])].append(p)
        bars=[fitz.Rect(d['rect']) for d in visible_drawings(page)
              if d['type']=='s' and d['rect'].height<.5 and 2<d['rect'].width<size*4]
        for members in groups.values():
            ids={p['id'] for p in members}
            if not all(p.get('translatable',True) for p in members):continue
            own_rows=[r for r in rows if r['ids']<=ids and r['ids']]
            if not own_rows:continue
            own_rows.sort(key=lambda r:r['baseline'])
            entries=[];has_complex=False
            for row in own_rows:
                text,complex_math=row_text(row,bars,size);has_complex|=complex_math
                spans=[s for l in row['lines'] for s in l['spans'] if s['text'].strip()]
                bold=bool(spans and all(s.get('flags',0)&16 for s in spans) and min(s['size'] for s in spans)>size*1.03)
                numbered=bool(re.match(r'^\d+(?:\.\d+)*\s+\S',text))
                continuation=bool(bold and not numbered and entries and entries[-1]['heading'])
                heading=bold and (numbered or continuation)
                entries.append({'text':text,'row':row,'heading':heading,'continuation':continuation})
            has_heading=any(e['heading'] for e in entries) and (any(not e['heading'] for e in entries) or sum(e['heading'] and not e['continuation'] for e in entries)>1)
            prose=' '.join(p['translationSource'] for p in members)
            if not (has_heading or len(re.findall(r'[A-Za-z]{3,}',prose))>=4 and (len(members)>1 or has_complex)):continue
            if any(re.search(r'[\x00-\x08\x0b\x0c\x0e-\x1f]',e['text']) for e in entries):continue
            # Each old line must be accounted for, except lines already excluded
            # by the formula/figure/header policy. Never silently drop prose.
            expected={key(l) for l in lines if owners[key(l)]&ids}
            actual={key(l) for e in entries for l in e['row']['lines']}
            if expected!=actual:continue
            chunks=[]
            for entry in entries:
                if not entry['continuation'] and (entry['heading'] or not chunks or chunks[-1][0]['heading']):chunks.append([])
                chunks[-1].append(entry)
            output=[]
            for chunk in chunks:
                source=normalize('\n'.join(e['text'] for e in chunk))
                identity='|'.join(sorted(ids))+'|'+source
                bbox=list(rect([l for e in chunk for l in e['row']['lines']]))
                level=min(4,source.split()[0].count('.')+2) if chunk[0]['heading'] else 0
                logical_lines=[{'bbox':list(rect(e['row']['lines'])),'spans':[{'text':e['text'],'font':'Structured','size':size}]} for e in chunk]
                output.append({'id':f's{number}-'+sha256(identity.encode()).hexdigest()[:20], 'page':number,'text':source,
                               'bbox':bbox,'translatable':True,'translationKind':'text','translationSource':source,
                               'translationSourceHash':sha256(source.encode()).hexdigest(),'inlineMath':[],
                               'structured':True,'sourceParagraphIds':sorted(ids),'headingLevel':level,'_lines':logical_lines})
            replacements[members[0]['id']]=output;removed|=ids-{members[0]['id']}
    return [q for p in paragraphs if p['id'] not in removed for q in replacements.get(p['id'],[p])]


def protect_formulas(source):
    """Let the model translate prose while math remains byte-for-byte intact."""
    formulas={};nonce=secrets.token_hex(6)
    def replace(match):
        token=f'AI4PDF_MATH_{nonce}_{len(formulas)}'
        formulas[token]=match[0]
        return token
    return re.sub(r'\\\([\s\S]*?\\\)',replace,source),formulas


def restore_formulas(text,formulas):
    if not formulas:return text
    # These markers are a protocol, not words. Adjacent formulas (and formulas
    # touching prose) need no word boundary. Read the full numeric ID greedily
    # so marker 1 cannot accidentally match marker 10.
    marker=r'AI4PDF_MATH_[a-f0-9]{12}_[0-9]+(?![0-9_]|\\_)'
    escaped=r'AI4PDF(?:\\)?_MATH(?:\\)?_[a-f0-9]{12}(?:\\)?_[0-9]+(?![0-9_]|\\_)'
    text=re.sub(escaped,lambda match:match[0].replace(r'\_','_'),text)
    if Counter(re.findall(marker,text))!=Counter({token:1 for token in formulas}):
        raise ValueError('翻译未完整保留公式，请重新翻译此段或更换模型。')
    # Strip formatting only when its entire content is one or more validated
    # markers. Leave surrounding prose, code and unrelated math untouched.
    content=r'\s*(?:(?:'+marker+r')\s*)+'
    for left,right in ((r'\(',r'\)'),(r'\[',r'\]'),('$$','$$'),('$','$'),('`','`')):
        text=re.sub(re.escape(left)+'('+content+')'+re.escape(right),lambda match:match[1],text)
    return re.sub(marker,lambda match:formulas[match[0]],text)
