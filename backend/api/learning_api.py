"""Installs a per-session form-edit recorder in the controlled application browser."""
import asyncio
from contextlib import asynccontextmanager
from pathlib import Path

from database.connection_database import now_text
from ingestion.page_fields_ingest import SCAN_SCRIPT, form_frames, NOT_A_FORM
from matching.learning_rules import remember_field
from models.field_models import PageField

CAPTURE_SCRIPT = (Path(__file__).parents[1] / 'ingestion/page_capture.js').read_text().replace('__SCAN__', SCAN_SCRIPT)


class AnswerLearning:
    def __init__(self, application_id):
        self.application_id = application_id
        self.enabled = True
        self.saved = 0
        self.last = None
        self.error = ''
        self.pages = set()
        self.pending = {}
        self.timer = None
        self.muted = 0
        self.installing = set()

    async def watch(self, page):
        if page in self.pages:
            return
        self.pages.add(page)
        try:
            await page.expose_binding('__gajRemember', self.receive)
            await page.add_init_script(script=CAPTURE_SCRIPT)
            for frame in form_frames(page):
                await self.install(frame)
            page.on('framenavigated', lambda frame: self.schedule_install(frame))
        except Exception:
            self.error = 'Automatic saving could not start in this tab. Reopen the application to retry.'

    def schedule_install(self, frame):
        task = asyncio.create_task(self.install(frame))
        self.installing.add(task)
        task.add_done_callback(self.installing.discard)

    async def install(self, frame):
        try:
            if frame.parent_frame and NOT_A_FORM.search(frame.url or ''):
                return
            await frame.evaluate(CAPTURE_SCRIPT)
            await frame.evaluate('(muted) => { if (window.__gajLearning) window.__gajLearning.muted = muted; }',
                                 not self.enabled or bool(self.muted))
        except Exception:
            pass  # detached/captcha frames have no answers to learn

    def receive(self, source, row):
        if not self.enabled or self.muted or source['page'] not in self.pages:
            return
        frame = source['frame']
        if frame.parent_frame and NOT_A_FORM.search(frame.url or ''):
            return
        try:
            field = PageField(**row)
            if len(field.current_value) > 20000 or len(field.label) > 2000:
                return
        except Exception:
            return
        # Keep the value here immediately: navigation cannot destroy a pending edit.
        self.pending[(frame, field.field_id)] = (field, frame.url)
        if self.timer:
            self.timer.cancel()
        self.timer = asyncio.get_running_loop().call_later(0.6, self.persist)

    def persist(self):
        if self.timer:
            self.timer.cancel()
            self.timer = None
        pending, self.pending = self.pending, {}
        self.error = ''
        for key, (field, url) in pending.items():
            try:
                result = remember_field(field, self.application_id, url)
                if result and result['changed']:
                    self.saved += 1
                    self.last = {**result, 'saved_at': now_text()}
            except Exception:
                self.pending[key] = (field, url)
                self.error = 'An answer could not be saved. Keep this application open and try Save answers now.'

    async def flush(self):
        for page in list(self.pages):
            if page.is_closed():
                continue
            for frame in form_frames(page):
                try:
                    await frame.evaluate('() => window.__gajLearning?.flush()')
                except Exception:
                    pass
        self.persist()

    async def set_enabled(self, enabled):
        if not enabled:
            await self.flush()
        self.enabled = enabled
        await self._mute_frames(not enabled or bool(self.muted))
        return self.status()

    async def _mute_frames(self, muted):
        for page in list(self.pages):
            if page.is_closed():
                continue
            for frame in form_frames(page):
                try:
                    await frame.evaluate('(value) => { if (window.__gajLearning) { window.__gajLearning.muted = value; if (value) window.__gajLearning.reset(); } }', muted)
                except Exception:
                    pass

    @asynccontextmanager
    async def filling(self):
        await self.flush()
        self.muted += 1
        await self._mute_frames(True)
        try:
            yield
        finally:
            self.muted -= 1
            await self._mute_frames(not self.enabled or bool(self.muted))

    def status(self):
        return {'enabled': self.enabled, 'saved': self.saved, 'last': self.last,
                'pending': bool(self.pending), 'error': self.error}
