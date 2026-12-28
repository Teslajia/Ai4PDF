"""Shared geometric guards for PDF layout and translation classification."""
from contextlib import contextmanager
from contextvars import ContextVar
from statistics import median
import pymupdf as fitz


_cache = ContextVar('geometry', default=None)


@contextmanager
def geometry_cache(pdf):
    """Reuse only immutable analysis data for one open document, never across imports."""
    token = _cache.set((pdf, {}))
    try:
        yield
    finally:
        _cache.reset(token)


def _page_cache(page):
    active = _cache.get()
    if active and page.parent is active[0]:
        return active[1].setdefault(page.number, {})
    return {}


def page_text(page, mode, flags):
    # Each extractor gets fresh dictionaries. Keep the native TextPage (and its
    # owning Page) only for identical flags, without image buffers.
    cache = _page_cache(page)
    key = ('text', flags)
    if key not in cache:
        cache[key] = page, page.get_textpage(flags=flags)
    owner, text = cache[key]
    return owner.get_text(mode, textpage=text)


def _paths(page):
    """Collect bounds as paths arrive, without materializing millions of Points."""
    cache = _page_cache(page)
    if 'paths' in cache:
        return cache['paths']
    paths = []
    previous_fill = None

    def collect(path):
        nonlocal previous_fill
        items = path.get('items', [])
        kind = path['type']
        # The callback emits fill and stroke separately. Recreate MuPDF's
        # combined path so a filled shape cannot become a fraction rule.
        if (kind == 's' and previous_fill is not None and previous_fill == items
                and paths[-1]['level'] == path['level']):
            paths[-1].update(type='fs', color=path.get('color'),
                             stroke_opacity=path.get('stroke_opacity'))
            previous_fill = None
            return
        previous_fill = items if kind == 'f' else None
        summary = {key: value for key, value in path.items() if key not in ('items', 'dashes')}
        summary['rect_only'] = all(item[0] == 're' for item in items)
        summary['segments'] = len(items)
        paths.append(summary)

    try:
        page.get_cdrawings(extended=True, callback=collect)
    except TypeError as exc:
        if 'callback' not in str(exc):
            raise
        # Older PyMuPDF versions support compact paths without streaming.
        for path in page.get_cdrawings(extended=True):
            collect(path)
    cache['paths'] = paths
    return paths


def table_options(page):
    """Avoid a second, unbounded get_drawings() inside find_tables on dense pages."""
    if sum(p['segments'] for p in _paths(page)) < 50000:
        return {}
    paths = []
    previous_fill = None

    def collect(path):
        nonlocal previous_fill
        items = path['items']
        close = bool(path.get('closePath') and items and items[0][0] == items[-1][0] == 'l')
        if path['type'] == 's' and previous_fill is not None and previous_fill == items:
            paths[-1].update(type='fs', color=path.get('color'), width=path.get('width'),
                             closePath=close)
            previous_fill = None
            return
        previous_fill = items if path['type'] == 'f' else None
        # MuPDF uses the bounding box of every path, but only straight edges,
        # rectangles and quads contribute grid lines. A curve at either end
        # prevents an implicit closing edge between two internal lines.
        rules = []
        for item in items:
            if item[0] == 'l':
                rules.append(('l', fitz.Point(item[1]), fitz.Point(item[2])))
            elif item[0] == 're':
                rules.append(('re', fitz.Rect(item[1]).normalize(), *item[2:]))
            elif item[0] == 'qu':
                rules.append(('qu', fitz.Quad(item[1])))
        paths.append(dict(type=path['type'], rect=fitz.Rect(path['rect']), items=rules,
                          closePath=close, width=path.get('width'), color=path.get('color'),
                          fill=path.get('fill')))

    try:
        page.get_cdrawings(callback=collect)
    except TypeError as exc:
        if 'callback' not in str(exc):
            raise
        return {}
    return {'paths': paths}


def visible_images(page):
    cache = _page_cache(page)
    if 'images' not in cache:
        cache['images'] = list(_image_boxes(page))
    yield from cache['images']


def _image_boxes(page):
    """Use PDF clip scopes for image obstacles, in unrotated coordinates.

    Image metadata reports the complete bitmap even when a Form XObject crops
    it. Read the renderer's clip stack; keep original boxes on unsupported APIs
    or ambiguous matches. Pixels in the reader are never modified.
    """
    images=page.get_image_info()
    if not images:return
    clipped=[]
    try:
        if any(d['type']=='clip' for d in _paths(page)):
            m=fitz.mupdf
            class ImageDevice(m.FzDevice2):
                def __init__(self):
                    super().__init__();self.stack=[];self.boxes=[]
                    for name in ('clip_path','clip_stroke_path','clip_text','clip_stroke_text',
                                 'clip_image_mask','pop_clip','fill_image'):
                        getattr(self,'use_virtual_'+name)()
                def push(self,r):
                    box=fitz.Rect(r.x0,r.y0,r.x1,r.y1)
                    self.stack.append(box & self.stack[-1] if self.stack else box)
                def clip_path(self,ctx,path,eo,ctm,scissor):self.push(m.ll_fz_bound_path(path,None,ctm))
                def clip_stroke_path(self,ctx,path,stroke,ctm,scissor):self.push(m.ll_fz_bound_path(path,stroke,ctm))
                def clip_text(self,ctx,text,ctm,scissor):self.push(m.ll_fz_bound_text(text,None,ctm))
                def clip_stroke_text(self,ctx,text,stroke,ctm,scissor):self.push(m.ll_fz_bound_text(text,stroke,ctm))
                def clip_image_mask(self,ctx,image,ctm,scissor):self.push(m.ll_fz_transform_rect(m.fz_unit_rect,ctm))
                def pop_clip(self,ctx):
                    if self.stack:self.stack.pop()
                def fill_image(self,ctx,image,ctm,alpha,params):
                    r=m.ll_fz_transform_rect(m.fz_unit_rect,ctm);box=fitz.Rect(r.x0,r.y0,r.x1,r.y1)
                    self.boxes.append((box,box & self.stack[-1] if self.stack else box))
            device=ImageDevice()
            try:m.fz_run_page(page.this,device,m.FzMatrix(*page.derotation_matrix),m.FzCookie())
            finally:m.fz_close_device(device)
            clipped=device.boxes
    except (AttributeError,TypeError,ValueError,RuntimeError):
        pass
    for image in images:
        raw=fitz.Rect(image['bbox'])
        matches=[box for original,box in clipped if all(abs(a-b)<.02 for a,b in zip(original,raw))]
        box=matches[0] if len(matches)==1 else raw
        if not box.is_empty:yield box


def visible_drawings(page):
    """Bound vector paths by the active PDF clips, in unrotated coordinates.

    Embedded figures can retain off-canvas paths in their content streams.
    get_drawings() alone reports these even when the PDF clips them away.
    Extended paths expose the clip/group scope through their nesting levels.
    """
    bounds=fitz.Rect(0,0,page.cropbox.width,page.cropbox.height)
    scopes=[]
    for drawing in _paths(page):
        level=drawing['level']
        while scopes and scopes[-1][0]>=level:scopes.pop()
        clip,opacity=scopes[-1][1:] if scopes else (bounds,1)
        kind=drawing['type']
        if kind=='clip':
            scopes.append((level,clip&fitz.Rect(drawing['scissor']),opacity));continue
        if kind=='group':
            scopes.append((level,clip,opacity*drawing.get('opacity',1)));continue
        if opacity<=0 or clip.is_empty or not drawing_has_ink(drawing):continue
        raw=fitz.Rect(drawing['rect'])
        rect=fitz.Rect(max(raw.x0,clip.x0),max(raw.y0,clip.y0),min(raw.x1,clip.x1),min(raw.y1,clip.y1))
        # Zero-height/width strokes are real axes and rules; keep them.
        if rect.x1<rect.x0 or rect.y1<rect.y0:continue
        yield drawing|{'rect':rect}


def drawing_has_ink(drawing):
    stroke = drawing.get('color') is not None and (drawing.get('stroke_opacity') or 0) > 0
    fill = drawing.get('fill')
    filled = fill is not None and (drawing.get('fill_opacity') or 0) > 0
    # White backing rectangles often extend outside a figure's actual column.
    # They remain in the page image, but must not join unrelated content blocks.
    if filled and not stroke and all(c >= .995 for c in fill):
        return not drawing['rect_only']
    return stroke or filled


def is_vertical_margin_stamp(line, bounds):
    rect = fitz.Rect(line['bbox'])
    return (abs(line.get('dir',(1,0))[0]) < .1 and rect.height > bounds.height*.3
            and rect.width < rect.height*.15 and (rect.x1 < bounds.width*.1 or rect.x0 > bounds.width*.9))


def infer_gutter(rectangles, width, minimum=2):
    boxes = [fitz.Rect(r) for r in rectangles]
    left = [r for r in boxes if r.x1 <= width*.55 and (r.x0+r.x1)/2 < width*.44]
    right = [r for r in boxes if r.x0 >= width*.45 and (r.x0+r.x1)/2 > width*.56]
    if len(left) >= minimum and len(right) >= minimum:
        end,start = median(r.x1 for r in left),median(r.x0 for r in right)
        if start-end > 8:
            return (end+start)/2
    return None


def column_of(rect, gutter):
    if gutter is None:
        return 0
    if rect.x1 <= gutter:
        return 0
    if rect.x0 >= gutter:
        return 1
    return -1  # A genuinely spanning object.


def ruled_panel(rules, lines, caption, *, above):
    """Find a text panel directly against a caption in unrotated coordinates.

    A floating figure/table need not share the page gutter. Use matching rule
    endpoints to find its own column, and reject prose crossing those edges.
    Return the rows too, so callers can require evidence of a figure or grid.
    """
    scale = max(6, min(15, caption.height))
    edges = [r for r in rules if r.width >= 5*scale and r.height <= 1.6
             and min(caption.x1, r.x1)-max(caption.x0, r.x0) >= .7*min(caption.width, r.width)]
    def gap(r):
        return caption.y0-r.y1 if above else r.y0-caption.y1
    near = min((r for r in edges if -.5 <= gap(r) <= 2*scale), key=gap, default=None)
    if near is None:
        return None
    peers = [r for r in edges if abs(r.x0-near.x0) <= 2 and abs(r.x1-near.x1) <= 2
             and gap(r) >= gap(near)]
    if len(peers) < 2:
        return None
    # Consider every row in the lane, including intervening text and captions.
    # Stop at the first paragraph outside the grid, not a later matching rule.
    rows = []
    for line in lines:
        r = fitz.Rect(line['bbox'])
        if r.x0 >= near.x1-1 or r.x1 <= near.x0+1:
            continue
        distance = gap(r) + r.height/2
        if distance <= 0:
            continue
        value = ''.join(s['text'] for s in line['spans']).strip()
        if value:
            rows.append((distance, r, line, value))
    rows.sort(key=lambda item:item[0])
    content = []
    limit = gap(near)
    for distance, r, line, value in rows:
        if distance < gap(near) or r.x0 < near.x0-3 or r.x1 > near.x1+3:
            break
        if distance-limit > 3*scale or r.height > 2*scale:
            break
        content.append((distance, line, value))
        limit = distance+r.height/2
    bottom = max((r for r in peers if gap(r) <= limit+scale*1.6), key=gap)
    if gap(bottom)-gap(near) < 1.8*scale:
        return None
    inside = [(line,value) for distance,line,value in content if distance < gap(bottom)]
    if len(inside) < 2:
        return None
    panel = fitz.Rect(near.x0,min(near.y0,bottom.y0),near.x1,max(near.y1,bottom.y1))
    if any(not (panel+(-3,-2,3,2)).contains(fitz.Rect(line['bbox'])) for line,_ in inside):
        return None
    return panel, inside
