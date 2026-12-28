"""Keep a table and its caption together without changing paragraph identities."""
import re

import pymupdf as fitz
from pdf_geometry import infer_gutter, table_options, ruled_panel, visible_drawings
from figure_regions import CAPTION

TABLE_CAPTION = re.compile(r'^\s*(?:(?:table|tab\.)\s+(?:\d+[A-Za-z]?|[IVXLCDM]+)\b|[表표]\s*\d+)', re.I)


def text(line):
    return ''.join(span['text'] for span in line['spans']).strip()


def overlap(a, b):
    return max(0, min(a.x1,b.x1)-max(a.x0,b.x0)) / max(1,min(a.width,b.width))


def local_limits(lines, caption, width):
    """Follow the text wrapping a narrow table, even on a single-column page."""
    left, right = 0, width
    if caption.width > width*.5:
        return left, right
    neighbors = [fitz.Rect(line['bbox']) for line in lines
                 if caption.y0-10 <= line['bbox'][1] <= caption.y1+150
                 and len(text(line)) >= 30 and abs(line.get('dir',(1,0))[0]) > .95]
    for side in ('left','right'):
        peers = [r for r in neighbors if r.width >= width*.2 and
                 (r.x1 < caption.x0-3 if side == 'left' else r.x0 > caption.x1+3)]
        if len(peers)<2 or max(r.y0 for r in peers)-min(r.y0 for r in peers)<6:
            continue
        if side == 'left':
            left = max(r.x1 for r in peers)+1
        else:
            right = min(r.x0 for r in peers)-1
    return left, right


def ruled_table(rules, lines, caption, above):
    match = ruled_panel(rules, lines, caption, above=above)
    if not match:
        return None
    box, inside = match
    rows = []
    for line, value in inside:
        if TABLE_CAPTION.match(value) or CAPTION.match(value):
            return None
        r = fitz.Rect(line['bbox'])
        y = (r.y0+r.y1)/2
        row = next((cells for center,cells in rows if abs(y-center)<3), None)
        if row is None:
            row = []
            rows.append((y,row))
        row.append(r)
    # Require multiple rows of separated cells, not an equation between lines.
    grid = [cells for _,cells in rows if len(cells)>=2 and
            max(r.x0 for r in cells)-min(r.x0 for r in cells)>box.width*.18]
    if len(grid)<2:
        return None
    return box


def borderless_tables(lines, caption, height, width):
    """Conservative fallback: several aligned rows with numeric result cells."""
    c=fitz.Rect(caption['bbox'])
    gutter=infer_gutter([line['bbox'] for line in lines if len(text(line))>=45],width,minimum=3)
    left=gutter if gutter and c.x0>=gutter else 0
    right=gutter if gutter and c.x1<=gutter else width
    local_left, local_right = local_limits(lines,c,width)
    left, right = max(left,local_left), min(right,local_right)
    rows=[]
    for line in sorted(lines,key=lambda l:(l['bbox'][1],l['bbox'][0])):
        r=fitz.Rect(line['bbox'])
        if not c.y1 < r.y0 < min(height,c.y1+320) or r.x0<left or r.x1>right:
            continue
        # PDF producers sometimes put all cells on one line: split wide span gaps.
        cells=[]
        for span in line['spans']:
            s=fitz.Rect(span['bbox']);value=span['text'].strip()
            if not value:continue
            if cells and s.x0-cells[-1][0].x1 < span['size']*1.5:
                cells[-1]=(cells[-1][0]|s,cells[-1][1]+' '+value)
            else:cells.append((s,value))
        cy=(r.y0+r.y1)/2
        row=next((row for row in rows if abs(row['cy']-cy)<max(2,r.height*.35)),None)
        if row is None:
            row={'cy':cy,'rect':r,'cells':[]};rows.append(row)
        row['cells'].extend(cells);row['rect']|=r
    groups=[];current=[]
    for row in rows:
        cells=sorted(row['cells'],key=lambda item:item[0].x0)
        row['cells']=cells
        eligible=len(cells)>=2 and all(len(value)<90 for _,value in cells)
        if current and (not eligible or row['rect'].y0-current[-1]['rect'].y1>24):
            groups.append(current);current=[]
        if eligible:current.append(row)
    if current:groups.append(current)
    found=[]
    for group in groups:
        numeric=[row for row in group if sum(bool(re.search(r'\d',value)) for _,value in row['cells'][1:])>=1]
        if len(group)<3 or len(numeric)<2 or group[0]['rect'].y0-c.y1>85:
            continue
        anchors=[r.x0 for r,_ in numeric[0]['cells']]
        aligned=sum(sum(any(abs(r.x0-x)<=12 for x in anchors) for r,_ in row['cells'])>=2 for row in numeric)
        if aligned<2:continue
        box=fitz.Rect(group[0]['rect'])
        for row in group[1:]:box|=row['rect']
        found.append(box)
    return found


def captioned_tables(page,lines):
    captions=[line for line in lines if TABLE_CAPTION.match(text(line))]
    if not captions:return [],[],set()
    bodies=[]
    rotation=page.rotation
    try:
        # Table detection uses the displayed orientation; prose extraction uses
        # unrotated coordinates. Normalize only this in-memory page operation.
        page.set_rotation(0)
        for table in page.find_tables(**table_options(page)).tables:
            if table.col_count<2 or table.row_count<2:continue
            body=fitz.Rect(table.bbox)
            header=fitz.Rect(table.header.bbox)
            if not any(header.intersects(fitz.Rect(c['bbox'])) for c in captions):body|=header
            bodies.append(body)
    except (ValueError,RuntimeError):
        pass  # A malformed drawing must not prevent the page from being read.
    finally:
        page.set_rotation(rotation)
    rules=[d['rect'] for d in visible_drawings(page) if d['rect'].height<=1.6 and d['rect'].width>=30]
    groups={}
    for caption in captions:
        c=fitz.Rect(caption['bbox']);box=fitz.Rect(c);group=[caption]
        # Measure the whole caption before testing its distance to the table.
        # Long captions otherwise make a directly adjacent table appear distant.
        for line in sorted(lines,key=lambda l:l['bbox'][1]):
            r=fitz.Rect(line['bbox']);value=text(line)
            if line is caption or r.y0<=c.y0+.5:continue
            if r.y0-box.y1>max(5,c.height*.6):break
            if overlap(c,r)<.65:continue
            # A false cross-column grid can start at the top of a neighboring
            # table and overlap the last lines of this caption.
            if any(r.intersects(body) and body.width <= 1.45*c.width for body in bodies):break
            if TABLE_CAPTION.match(value) or len(re.findall(r'[A-Za-z]{3,}|[\u3400-\u9fff]',value))<4:break
            if abs(r.x0-c.x0)>c.height or len(group)>=14 or r.y1-c.y0>160:break
            group.append(line);box|=r
        groups[id(caption)]=(group,box)
        for body in borderless_tables(lines,caption|{'bbox':list(box)},page.cropbox.height,page.cropbox.width):
            # A borderless grid detected from page-wide text alignments can
            # include the prose beside it. Prefer the local grid only if it
            # spans the same rows and the paragraph really crosses the grid.
            left,right=local_limits(lines,box,page.cropbox.width)
            for i,other in enumerate(bodies):
                if ((other.x0<left or other.x1>right) and overlap(body,other)>.9
                        and abs(other.y0-body.y0)<8 and abs(other.y1-body.y1)<8):
                    bodies[i]=body
            if not any((body&other).get_area()>=body.get_area()*.7 for other in bodies):bodies.append(body)
    regions=[];caption_lines=set();matched=[];claimed=set()
    for caption in captions:
        c=fitz.Rect(caption['bbox'])
        group,caption_box=groups[id(caption)]
        candidates=[]
        for body in bodies:
            if id(body) in claimed or body in matched:continue
            gap=body.y0-caption_box.y1 if body.y0>=caption_box.y1 else c.y0-body.y1
            if 0<=gap<=85 and overlap(c,body)>=.4:
                # Measure eligibility from the complete caption, but keep the
                # caption's first line as the association anchor. Otherwise a
                # below-table caption may be stolen by the next table above it.
                distance=body.y0-c.y1 if body.y0>=caption_box.y1 else gap
                candidates.append((distance,body))
        body=min(candidates,key=lambda item:item[0])[1] if candidates else None
        detected=body
        # A detected grid may include a neighboring chart or miss a floating
        # header. Use the enclosing rules only with matching cell evidence.
        above = body is not None and body.y1 <= c.y0
        bounded = ruled_table(rules,lines,caption_box,above)
        if body is None and bounded is None:
            bounded=ruled_table(rules,lines,caption_box,True)
        if bounded is not None and not any((bounded&used).get_area()>=.8*bounded.get_area() for used in matched):
            # One caption can cover several side-by-side subtables. A pair
            # of rules around just one of them must not clip its neighbors.
            shared = body is not None and any(
                abs(r.y0-bounded.y0)<3 and (r.x1<bounded.x0 or r.x0>bounded.x1)
                and overlap(r,caption_box)>.7 and overlap(r,body)>.7
                for r in rules)
            if body is None or (not shared and bounded.intersects(body) and (
                    body.x0<bounded.x0-4 or body.x1>bounded.x1+4 or
                    bounded.y0<body.y0-8 or bounded.y1>body.y1+8)):
                body=bounded
        if body is None:continue
        region=body|caption_box
        if region.get_area()>page.cropbox.get_area()*.8:continue
        if detected is not None:
            claimed.add(id(detected))
        regions.append({'kind':'table','bbox':list(region),'bodyBbox':list(body)})
        matched.append(body)
        caption_lines.update((tuple(round(v,2) for v in line['bbox']),text(line)) for line in group)
    return matched,regions,caption_lines
