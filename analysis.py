"""Isolate expensive MuPDF work from the HTTP server and the library writer."""
import hashlib
import json
import logging
import multiprocessing as mp
import os
import threading
import uuid
from dataclasses import dataclass, field


def signature(paragraphs):
    pairs = [(p['id'], p['text']) for p in paragraphs]
    return hashlib.sha256(json.dumps(pairs, ensure_ascii=False).encode()).hexdigest()


def cached(path, version, paragraphs=None):
    try:
        value = json.loads(path.read_bytes())
    except (FileNotFoundError, ValueError):
        return None
    if not isinstance(value, dict) or value.get('version') != version:
        return None
    if paragraphs is not None and value.get('signature') != signature(paragraphs):
        return None
    return value


def prepare(path, document, extract_text, progress):
    import pymupdf as fitz
    import layout
    import references
    import translation_policy
    from pdf_geometry import geometry_cache
    from extraction import extract

    result = {}
    # Release the file handle up front so a cancelled job never pins the PDF.
    with fitz.open(stream=(path/'original.pdf').read_bytes(), filetype='pdf') as pdf, geometry_cache(pdf):
        paragraphs = document['paragraphs']
        policy = None if extract_text else cached(path/'translation-policy.json', translation_policy.VERSION, paragraphs)
        structured = policy.get('structuredParagraphs', paragraphs) if policy else None
        need_layout = not policy or not cached(path/'layout.json', layout.VERSION, structured)
        if need_layout:
            fresh, pages = extract(pdf, with_lines=True, progress=progress)
            if extract_text:
                paragraphs = [{k: v for k, v in p.items() if k != '_lines'} for p in fresh]
                result['document'] = dict(paragraphs=paragraphs, pages=pages, extractionVersion=2)
            if not policy:
                policy = translation_policy.build_policy(pdf, paragraphs, fresh, progress)
                policy['signature'] = signature(paragraphs)
                result['translation-policy'] = policy
                structured = policy.get('structuredParagraphs', paragraphs)
            result['layout'] = layout.build_layout(pdf, structured, fresh, policy['pages'], progress)
            result['layout']['signature'] = signature(structured)
        if not cached(path/'references.json', references.VERSION):
            result['references'] = references.build_references(pdf, progress)
    return result


def _worker(sender, path, extract_text):
    # Also exit if Task Manager kills the desktop parent mid-page. No library
    # writes occur in this process, even when it finishes normally.
    parent = mp.parent_process()
    def watch_parent():
        parent.join()
        os._exit(0)
    threading.Thread(target=watch_parent, daemon=True).start()
    try:
        document = json.loads((path/'document.json').read_bytes())
        products = prepare(path, document, extract_text, lambda phase, n: sender.send((phase, n)))
        sender.send(('complete', products))
    except Exception as error:
        sender.send(('failed', type(error).__name__))
    finally:
        sender.close()


@dataclass
class Job:
    total: int
    created: str
    token: str = field(default_factory=lambda: uuid.uuid4().hex)
    status: str = 'queued'
    phase: str = 'text'
    page: int = 0
    done: threading.Event = field(default_factory=threading.Event)

    def snapshot(self):
        return dict(id=self.token, status=self.status, phase=self.phase, page=self.page, total=self.total)


class Analysis:
    """One worker at a time. The server lock only protects status and commits."""
    def __init__(self, server):
        self.server = server
        self.jobs = {}
        self.slot = threading.Lock()
        self.stopping = False

    def start(self, path, document, extract_text, retry=False):
        job = self.jobs.get(path)
        if self.stopping:
            raise ValueError('程序正在退出，请稍后重新打开。')
        if job and job.created == document['created'] and job.status != 'ready':
            if not retry or job.status in ('queued', 'running'):
                return job.snapshot()
        job = self.jobs[path] = Job(document['pageCount'], document['created'])
        if document.get('analysisCancelled') and not retry:
            job.status = 'cancelled'
            job.done.set()
            return job.snapshot()
        if document.get('analysisCancelled'):
            current = json.loads((path/'document.json').read_bytes())
            current.pop('analysisCancelled', None)
            self.server.write_json(path/'document.json', current)
        threading.Thread(target=self._run, args=(path, job, extract_text), daemon=True).start()
        return job.snapshot()

    def cancel(self, path, token, *, remember=False):
        job = self.jobs.get(path)
        if job and job.token == token and job.status in ('running', 'queued'):
            job.status = 'cancelled'
            if remember:
                current = json.loads((path/'document.json').read_bytes())
                current['analysisCancelled'] = True
                self.server.write_json(path/'document.json', current)

    def shutdown(self):
        with self.server.LOCK:
            self.stopping = True
            jobs = list(self.jobs.items())
            for path, job in jobs:
                self.cancel(path, job.token)
        # Never wait for a slow page or hold the library lock during join.
        with self.slot:
            pass

    def _run(self, path, job, extract_text):
        try:
            with self.slot:
                with self.server.LOCK:
                    if job.status != 'queued':
                        return
                    job.status = 'running'
                self._supervise(path, job, extract_text)
        except Exception as error:
            with self.server.LOCK:
                if job.status != 'cancelled':
                    job.status = 'failed'
                    logging.error('PDF analysis failed at %s page %d (%s)', job.phase, job.page, type(error).__name__)
        finally:
            job.done.set()

    def _supervise(self, path, job, extract_text):
        ctx = mp.get_context('spawn')
        receiver, sender = ctx.Pipe(duplex=False)
        process = ctx.Process(target=_worker, args=(sender, path, extract_text), daemon=True)
        try:
            process.start()
            sender.close()
            while job.status == 'running':
                if not receiver.poll(.1):
                    if not process.is_alive() and not receiver.poll():
                        raise EOFError()
                    continue
                phase, value = receiver.recv()
                if phase == 'complete':
                    # Do not signal readiness while the child still owns the
                    # working directory or executable. Wait outside LOCK.
                    process.join(2)
                    if process.exitcode != 0:
                        raise RuntimeError('Worker did not exit cleanly')
                with self.server.LOCK:
                    if job.status != 'running' or self.jobs.get(path) is not job:
                        return
                    if phase == 'failed':
                        logging.error('PDF analysis worker stopped (%s)', value)
                        job.status = 'failed'
                        return
                    if phase == 'complete':
                        self._commit(path, job, value)
                        return
                    job.phase, job.page = phase, value
        finally:
            sender.close()
            receiver.close()
            if process.pid:
                if process.is_alive():
                    process.terminate()
                process.join(2)
                if process.is_alive():
                    process.kill()
                    process.join(1)
            process.close()

    def _commit(self, path, job, products):
        if path != self.server.folder(path.name):
            job.status = 'cancelled'
            return
        current = json.loads((path/'document.json').read_bytes())
        if current['created'] != job.created:
            job.status = 'cancelled'
            return
        # Metadata is the completion marker. A forced exit during this sequence
        # can be retried. Never replace state, annotations, or manual layouts.
        for key in ('translation-policy', 'layout', 'references'):
            if key in products:
                self.server.write_json(path/(key+'.json'), products[key])
        if 'document' in products:
            current.update(products['document'])
            current.pop('analysisPending', None)
            self.server.write_json(path/'document.json', current)
        job.status = 'ready'
