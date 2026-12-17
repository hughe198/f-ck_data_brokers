"""Local browser dashboard for f*ck_data_brokers. Run with ``python -m fuck_data_brokers.web``."""

import base64
import email.message
import email.utils
import hashlib
import http.server
import json
import os
import secrets
import threading
import time
import urllib.parse
import urllib.request
import webbrowser
from pathlib import Path

from . import addresses, clock, formcheck, inbound, person, records, replies, storage, tracker

HOST, PORT = '127.0.0.1', 8765
SCOPES = 'https://www.googleapis.com/auth/gmail.send https://www.googleapis.com/auth/gmail.readonly https://www.googleapis.com/auth/gmail.modify'
CLIENT_ID = os.environ.get('FDB_GOOGLE_CLIENT_ID', '')
CLIENT_SECRET = os.environ.get('FDB_GOOGLE_CLIENT_SECRET', '')
CALLBACK = 'http://127.0.0.1:%d/oauth/callback' % PORT
WEB = Path(__file__).with_name('web')
SEND_BATCH_SIZE = 450
SEND_INTERVAL = 60
SEND_DAILY_CAP = 450
AUTO_REPLY_SYNC_INTERVAL = 5 * 60


def _json(url, data=None, headers=None):
    request = urllib.request.Request(url, data=data, headers=headers or {}, method='POST' if data is not None else 'GET')
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode('utf-8'))


def _token_file():
    return storage.home() / 'gmail-token.json'


def _token():
    path = _token_file()
    if not path.exists():
        return None
    token = json.loads(path.read_text(encoding='utf-8'))
    if token.get('expires_at', 0) < clock.now() + 60:
        result = _json('https://oauth2.googleapis.com/token', urllib.parse.urlencode({
            'client_id': CLIENT_ID, 'client_secret': CLIENT_SECRET, 'refresh_token': token['refresh_token'],
            'grant_type': 'refresh_token'}).encode(), {'Content-Type': 'application/x-www-form-urlencoded'})
        token.update(result, expires_at=clock.now() + int(result.get('expires_in', 3600)))
        path.write_text(json.dumps(token), encoding='utf-8')
        storage.only_you(path, 0o600)
    return token


def _gmail(path, method='GET', payload=None):
    token = _token()
    if not token:
        raise RuntimeError('Connect Gmail first.')
    data = json.dumps(payload).encode() if payload is not None else None
    return _json('https://gmail.googleapis.com/gmail/v1/users/me/' + path, data,
                 {'Authorization': 'Bearer ' + token['access_token'], 'Content-Type': 'application/json'})


def _ensure_label():
    labels = _gmail('labels').get('labels', [])
    existing = next((label for label in labels if label.get('name') == 'Data_brokers'), None)
    if existing:
        return existing['id']
    created = _gmail('labels', 'POST', {'name': 'Data_brokers', 'labelListVisibility': 'labelShow', 'messageListVisibility': 'show'})
    return created['id']


def _label_messages(ids, label_id, archive=True):
    for start in range(0, len(ids), 100):
        payload = {'ids': ids[start:start + 100], 'addLabelIds': [label_id]}
        if archive:
            payload['removeLabelIds'] = ['INBOX']
        _gmail('messages/batchModify', 'POST', payload)


def _label_threads(thread_ids, label_id, archive=True):
    """Apply labels to every message in each Gmail conversation."""
    for thread_id in dict.fromkeys(value for value in thread_ids if value):
        payload = {'addLabelIds': [label_id]}
        if archive:
            payload['removeLabelIds'] = ['INBOX']
        _gmail('threads/' + urllib.parse.quote(thread_id, safe='') + '/modify', 'POST', payload)


def _send_request(ref):
    with storage.one_at_a_time():
        state = storage.load(); req = state.get('requests', {}).get(ref)
        if not req or req.get('state') != 'draft' or req.get('via') == 'form':
            raise ValueError(ref + ' is no longer an email draft ready to send.')
        broker = state['brokers'][req['broker']]
        gmail_address = _gmail('profile').get('emailAddress', '').lower()
        configured_address = (state.get('profile') or {}).get('email', '').lower()
        if configured_address and gmail_address != configured_address:
            raise ValueError('Connected Gmail does not match the sender address in your profile.')
        already_sent = _find_sent_request(ref, broker['email'])
        if already_sent:
            _record_gmail_send(state, req, ref, already_sent, recovered=True)
            return
        pending = req.get('pending_send') or {}
        message_id = pending.get('message_id') or email.utils.make_msgid()
        msg = email.message.EmailMessage(); msg['To'] = broker['email']
        msg['Subject'] = req['subject']; msg['Message-ID'] = message_id; msg['X-FDB-Reference'] = ref; msg.set_content(req['body'])
        raw = base64.urlsafe_b64encode(msg.as_bytes()).decode().rstrip('=')
        digest = hashlib.sha256(raw.encode('ascii')).hexdigest()
        if pending and pending.get('raw_sha256') != digest:
            raise ValueError('This letter has a saved send attempt but its contents changed. Check Gmail Sent before clearing the pending send record.')
        if not pending:
            req['pending_send'] = {'message_id': message_id, 'raw_sha256': digest, 'started_at': clock.now()}
            storage.save(state)
        sent = _gmail('messages/send', 'POST', {'raw': raw})
        _record_gmail_send(state, req, ref, dict(sent, rfc822MessageId=message_id), recovered=False)
        try:
            label_id = _ensure_label()
            _label_threads([sent.get('threadId')], label_id, archive=False)
        except Exception as problem:
            req.setdefault('log', []).append('Gmail sent the letter, but its Data_brokers label could not be applied: ' + str(problem)[:160])
            storage.save(state)


def _gmail_headers(message):
    return {header.get('name', '').lower(): header.get('value', '')
            for header in message.get('payload', {}).get('headers', [])}


def _find_sent_request(ref, broker_email):
    """Find a dashboard letter Gmail accepted before the local state was saved."""
    query = urllib.parse.quote('in:sent "' + ref + '"', safe='')
    page = _gmail('messages?maxResults=10&q=' + query)
    for stub in page.get('messages', []):
        message = _gmail('messages/' + urllib.parse.quote(stub['id'], safe='') +
                         '?format=metadata&metadataHeaders=To&metadataHeaders=Subject&metadataHeaders=Message-ID&metadataHeaders=X-FDB-Reference')
        headers = _gmail_headers(message)
        recipients = {address.lower() for _, address in email.utils.getaddresses([headers.get('to', '')])}
        # Require our private reference header and intended destination; text matches alone can include replies.
        if headers.get('x-fdb-reference') == ref and broker_email.lower() in recipients:
            return dict(message, id=message.get('id', stub['id']), threadId=message.get('threadId', stub.get('threadId', '')),
                        rfc822MessageId=headers.get('message-id', ''))
    return None


def _record_gmail_send(state, req, ref, sent, recovered=False, save=True):
    message_id = sent.get('rfc822MessageId') or (req.get('pending_send') or {}).get('message_id')
    if message_id and message_id not in req.setdefault('sent_ids', []):
        req['sent_ids'].append(message_id)
    req['gmail_message_id'] = sent.get('id', '')
    req['gmail_thread_id'] = sent.get('threadId', '')
    req.pop('pending_send', None)
    tracker.mark_sent(state, [ref])
    if recovered:
        records.log(req, 'Found in Gmail Sent and recorded after the dashboard had stopped during sending.')
    if save:
        storage.save(state)


def _reconcile_sent_drafts():
    """Recover old send records in batches when the dashboard is opened."""
    with storage.one_at_a_time():
        state = storage.load()
        drafts = {ref: req for ref, req in state.get('requests', {}).items()
                  if req.get('state') == 'draft' and req.get('via') != 'form'
                  and state.get('brokers', {}).get(req.get('broker'), {}).get('email')}
        if not drafts:
            return 0
        refs = list(drafts)
        matches = {}
        for start in range(0, len(refs), 30):
            chunk = refs[start:start + 30]
            query = urllib.parse.quote('in:sent {' + ' '.join('"' + ref + '"' for ref in chunk) + '}', safe='')
            page_token = ''
            while True:
                result = _gmail('messages?maxResults=100&q=' + query +
                                ('&pageToken=' + urllib.parse.quote(page_token, safe='') if page_token else ''))
                for stub in result.get('messages', []):
                    message = _gmail('messages/' + urllib.parse.quote(stub['id'], safe='') +
                                     '?format=metadata&metadataHeaders=To&metadataHeaders=Subject&metadataHeaders=Message-ID&metadataHeaders=X-FDB-Reference')
                    headers = _gmail_headers(message)
                    ref = headers.get('x-fdb-reference', '')
                    request = drafts.get(ref)
                    recipients = {address.lower() for _, address in email.utils.getaddresses([headers.get('to', '')])}
                    broker_email = state['brokers'][request['broker']]['email'].lower() if request else ''
                    if request and broker_email in recipients:
                        matches[ref] = dict(message, id=message.get('id', stub['id']),
                                            threadId=message.get('threadId', stub.get('threadId', '')),
                                            rfc822MessageId=headers.get('message-id', ''))
                page_token = result.get('nextPageToken', '')
                if not page_token:
                    break
        for ref, sent in matches.items():
            _record_gmail_send(state, drafts[ref], ref, sent, recovered=True, save=False)
        if matches:
            storage.save(state)
        return len(matches)


def _job_snapshot(server):
    with server.send_job_lock:
        return {key: value for key, value in server.send_job.items() if key != 'stop'}


def _organize_snapshot(server):
    with server.organize_lock:
        return {key: value for key, value in server.organize_job.items() if key != 'stop'}


def _sent_in_last_day(state):
    tracked = sum(1 for r in state.get('requests', {}).values() if r.get('sent_at', 0) > clock.now() - 24 * 60 * 60)
    recent = _gmail('messages?maxResults=500&q=' + urllib.parse.quote('in:sent newer_than:1d'))
    return max(tracked, len(recent.get('messages', [])))


def _run_organize_job(server, sent_requests, own_addresses):
    job = server.organize_job
    labeled, seen_messages, seen_threads, failures, pending = 0, set(), set(), 0, []
    try:
        label_id = _ensure_label()
    except Exception as problem:
        job['message'] = 'Could not create/find the Data_brokers label: ' + str(problem)[:200]
        job['running'] = False
        return
    for index, item in enumerate(sent_requests, 1):
        if job['stop'].is_set():
            break
        ref, sent_at, broker_email = item
        try:
            query = urllib.parse.quote('"' + ref + '"', safe='')
            found, page_token = [], ''
            while True:
                page = _gmail('messages?maxResults=100&q=' + query + ('&pageToken=' + urllib.parse.quote(page_token, safe='') if page_token else ''))
                found.extend(page.get('messages', []))
                page_token = page.get('nextPageToken', '')
                if not page_token:
                    break
            for stub in found:
                if stub['id'] in seen_messages:
                    continue
                message = _gmail('messages/' + stub['id'] + '?format=metadata&metadataHeaders=From&metadataHeaders=To&metadataHeaders=Subject&metadataHeaders=References&metadataHeaders=In-Reply-To&metadataHeaders=Authentication-Results')
                time.sleep(0.3)
                headers_list = message.get('payload', {}).get('headers', [])
                headers = {h['name'].lower(): h['value'] for h in headers_list}
                sender = addresses.sender(headers.get('from', ''))
                broker_domain = addresses.email_domain(broker_email)
                sender_domain = addresses.plain_domain(sender)
                labels = set(message.get('labelIds', []))
                ref_in_headers = ref.lower() in ' '.join((headers.get('subject', ''), headers.get('references', ''), headers.get('in-reply-to', ''))).lower()
                to_addresses = {address.lower() for _, address in email.utils.getaddresses([headers.get('to', '')])}
                own_sent = 'SENT' in labels and sender in own_addresses and broker_email.lower() in to_addresses and ref.lower() in headers.get('subject', '').lower()
                auth = email.message.EmailMessage()
                for header in headers_list:
                    if header['name'].lower() == 'authentication-results':
                        auth['Authentication-Results'] = header['value']
                broker_reply = (ref_in_headers and int(message.get('internalDate', '0')) >= int(sent_at * 1000) and
                                (sender == broker_email.lower() or (broker_domain not in inbound.SHARED_MAIL and sender_domain == broker_domain)) and
                                not inbound.fails_sender_checks(auth))
                thread_id = message.get('threadId')
                if (own_sent or broker_reply) and thread_id and stub['id'] not in seen_messages:
                    seen_messages.add(stub['id'])
                    if thread_id not in seen_threads:
                        pending.append(thread_id)
                        seen_threads.add(thread_id)
                    if len(pending) >= 100:
                        _label_threads(pending, label_id, archive=True)
                        labeled += len(pending); pending = []
            job['processed'] = index
        except Exception:
            failures += 1
            job['processed'] = index
    if pending:
        try:
            _label_threads(pending, label_id, archive=True)
            labeled += len(pending)
        except Exception as problem:
            failures += 1
            job['message'] = 'Some messages could not be labelled: ' + str(problem)[:160]
    job['running'] = False
    if job['stop'].is_set():
        job['message'] = 'Stopped after checking ' + str(job['processed']) + ' of ' + str(job['total']) + ' requests; labelled ' + str(labeled) + ' conversations.'
    elif failures:
        job['message'] = 'Labelled ' + str(labeled) + ' conversations. ' + str(failures) + ' request searches could not be completed.'
    elif not job['message']:
        job['message'] = 'Done. Labelled ' + str(labeled) + ' conversations and archived them from Inbox.'


def _run_send_job(server, refs):
    job = server.send_job
    for ref in refs:
        if job['stop'].is_set():
            break
        try:
            with storage.one_at_a_time():
                state = storage.load()
            sent_last_day = _sent_in_last_day(state)
            if sent_last_day >= SEND_DAILY_CAP:
                job['message'] = 'Paused at the 450 messages per rolling 24-hour limit. Start another batch after the limit window.'
                break
            began = time.monotonic()
            _send_request(ref)
            job['sent'] += 1
            job['current'] = ref
            if job['sent'] < job['total'] and not job['stop'].wait(max(0, SEND_INTERVAL - (time.monotonic() - began))):
                continue
            if job['stop'].is_set():
                break
        except Exception as problem:
            job['message'] = 'Stopped after an error: ' + (str(problem) or type(problem).__name__)
            break
    job['running'] = False
    if job['stop'].is_set():
        job['message'] = 'Stopped. Sent ' + str(job['sent']) + ' of ' + str(job['total']) + ' in this batch.'
    elif not job['message']:
        job['message'] = 'Batch complete. Sent ' + str(job['sent']) + ' of ' + str(job['total']) + '.'


def _sync_gmail_replies():
    token = _token()
    has_modify = bool(token and 'https://www.googleapis.com/auth/gmail.modify' in token.get('scope', '').split())
    label_id = _ensure_label() if has_modify else ''
    result = _gmail('messages?maxResults=100&q=' + urllib.parse.quote('newer_than:180d'))
    ids = [m['id'] for m in result.get('messages', [])]
    page_token = ''
    while True:
        sent_page = _gmail('messages?maxResults=500&q=' + urllib.parse.quote('in:sent newer_than:1d subject:req-') +
                           ('&pageToken=' + urllib.parse.quote(page_token, safe='') if page_token else ''))
        ids.extend(m['id'] for m in sent_page.get('messages', []))
        page_token = sent_page.get('nextPageToken', '')
        if not page_token:
            break
    ids = list(dict.fromkeys(ids))
    changed, reply_thread_ids = [], []
    with storage.one_at_a_time():
        state = storage.load()
        already_seen_sent = {mid for request in state['requests'].values()
                             for mid in ([request.get('gmail_message_id', '')] + request.get('gmail_sent_message_ids', [])) if mid}
        ids = [mid for mid in ids if mid not in already_seen_sent]
        state_changed = False
        own_addresses = {address.lower() for address in person.own_emails(state.get('profile') or {})}
        gmail_address = _gmail('profile').get('emailAddress', '').lower()
        if gmail_address:
            own_addresses.add(gmail_address)
        for mid in ids:
            msg = _gmail('messages/' + mid + '?format=full')
            header_list = msg.get('payload', {}).get('headers', [])
            headers = {h['name'].lower(): h['value'] for h in header_list}
            full = ' '.join([headers.get('subject', ''), headers.get('to', ''), headers.get('from', ''), headers.get('message-id', ''), headers.get('references', '')])
            match = next((r for r in state['requests'].values() if r.get('sent_at') and (r['ref'].lower() in full.lower() or any(i.strip('<>') in full for i in r.get('sent_ids', [])))), None)
            broker = state['brokers'].get(match['broker'], {}) if match else {}
            sender = addresses.sender(headers.get('from', ''))
            sender_domain, broker_domain = addresses.plain_domain(sender), addresses.email_domain(broker.get('email'))
            recipients = {address.lower() for _, address in email.utils.getaddresses([headers.get('to', '')])}
            own_sent = bool(match and 'SENT' in msg.get('labelIds', []) and sender in own_addresses and
                            match['ref'].lower() in headers.get('subject', '').lower() and (broker.get('email') or '').lower() in recipients)
            if own_sent:
                if msg.get('threadId'):
                    reply_thread_ids.append(msg['threadId'])
                match.setdefault('gmail_sent_message_ids', []).append(mid)
                match['gmail_thread_id'] = msg.get('threadId', '')
                state_changed = True
                continue
            auth = email.message.EmailMessage()
            for h in header_list:
                if h['name'].lower() == 'authentication-results':
                    auth['Authentication-Results'] = h['value']
            trusted_sender = sender == (broker.get('email') or '').lower() or (broker_domain not in inbound.SHARED_MAIL and sender_domain == broker_domain)
            if match and trusted_sender and not inbound.fails_sender_checks(auth):
                if mid not in match.setdefault('gmail_message_ids', []):
                    body = _plain_body(msg.get('payload', {}))
                    if body:
                        replies.read_reply(state, match['ref'], body)
                        match['gmail_message_ids'].append(mid)
                        match['gmail_thread_id'] = msg.get('threadId', '')
                        changed.append(match['ref'])
                        if msg.get('threadId'):
                            reply_thread_ids.append(msg['threadId'])
        if changed or state_changed:
            storage.save(state)
    if reply_thread_ids and label_id:
        _label_threads(reply_thread_ids, label_id, archive=True)
    return {'ok': True, 'updated': len(set(changed)), 'labeled': len(set(reply_thread_ids)) if label_id else 0}


def _auto_reply_sync_loop(server):
    while not server.auto_reply_sync_stop.wait(AUTO_REPLY_SYNC_INTERVAL):
        if server.send_job.get('running') or server.organize_job.get('running'):
            continue
        if not server.reply_sync_lock.acquire(blocking=False):
            continue
        try:
            _sync_gmail_replies()
        except Exception as problem:
            print('Automatic Gmail reply check failed: ' + (str(problem) or type(problem).__name__)[:160])
        finally:
            server.reply_sync_lock.release()


class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def send_json(self, value, status=200):
        data = json.dumps(value).encode()
        self.send_response(status); self.send_header('Content-Type', 'application/json'); self.send_header('Content-Length', str(len(data)))
        self.send_header('Cache-Control', 'no-store'); self.end_headers(); self.wfile.write(data)

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == '/favicon.ico':
            data = (WEB / 'privacy-desk.ico').read_bytes(); self.send_response(200); self.send_header('Content-Type', 'image/x-icon'); self.send_header('Content-Length', str(len(data))); self.end_headers(); self.wfile.write(data); return
        if parsed.path == '/':
            data = (WEB / 'index.html').read_bytes(); self.send_response(200); self.send_header('Content-Type', 'text/html; charset=utf-8'); self.send_header('Content-Length', str(len(data))); self.end_headers(); self.wfile.write(data); return
        if parsed.path == '/help':
            data = (WEB / 'help.html').read_bytes(); self.send_response(200); self.send_header('Content-Type', 'text/html; charset=utf-8'); self.send_header('Content-Length', str(len(data))); self.end_headers(); self.wfile.write(data); return
        if parsed.path == '/oauth/callback':
            args = urllib.parse.parse_qs(parsed.query)
            if args.get('state', [''])[0] != getattr(self.server, 'oauth_state', None):
                self.send_error(400, 'OAuth state mismatch'); return
            result = _json('https://oauth2.googleapis.com/token', urllib.parse.urlencode({'code': args['code'][0], 'client_id': CLIENT_ID,
                'client_secret': CLIENT_SECRET, 'redirect_uri': CALLBACK, 'grant_type': 'authorization_code'}).encode(), {'Content-Type': 'application/x-www-form-urlencoded'})
            result['expires_at'] = clock.now() + int(result.get('expires_in', 3600)); _token_file().write_text(json.dumps(result), encoding='utf-8'); storage.only_you(_token_file(), 0o600)
            self.send_response(302); self.send_header('Location', '/?gmail=connected'); self.end_headers(); return
        if parsed.path == '/api/dashboard':
            if time.monotonic() - self.server.last_sent_reconcile >= 60:
                try:
                    if _token():
                        _reconcile_sent_drafts()
                        self.server.last_sent_reconcile = time.monotonic()
                except Exception as problem:
                    self.server.last_sent_reconcile = time.monotonic()
                    print('Gmail sent-message recovery failed: ' + (str(problem) or type(problem).__name__)[:160])
            with storage.one_at_a_time():
                state = storage.load(); summary = tracker.status(state)
                rows = tracker.listing(state, size=10000)['rows']
                by_ref = {r['ref']: r for r in state['requests'].values()}
                answer_waiting_refs = {item.get('ref') for item in state.get('mail', [])
                                       if str(item.get('label', '')).startswith('answer-')}
                requests = []
                for row in rows:
                    req = by_ref[row['ref']]
                    if req.get('state') == 'answered' and row['ref'] in answer_waiting_refs:
                        row = dict(row, state=tracker.STATE_WORDS['answer_waiting'])
                    broker = state['brokers'].get(req['broker'], {})
                    thread_id = req.get('gmail_thread_id', '')
                    gmail_url = ''
                    if req.get('sent_at'):
                        gmail_url = ('https://mail.google.com/mail/u/0/#all/' + urllib.parse.quote(thread_id, safe='') if thread_id else
                                     'https://mail.google.com/mail/u/0/#search/' + urllib.parse.quote('in:anywhere "' + row['ref'] + '"', safe=''))
                    needs_form = records.form_waiting(req) and bool(formcheck.request_form(state, req))
                    form_url = formcheck.request_form(state, req) if needs_form else ''
                    requests.append(dict(row, email=broker.get('email', ''), subject=req.get('subject', ''), due=req.get('due_at', 0),
                                         log=req.get('log', [])[-2:], gmail_url=gmail_url, form_url=form_url, needs_form=needs_form))
            token = _token()
            gmail_modify = bool(token and 'https://www.googleapis.com/auth/gmail.modify' in token.get('scope', '').split())
            self.send_json({'summary': summary, 'requests': requests, 'gmail': bool(token), 'gmail_modify': gmail_modify, 'configured': bool(CLIENT_ID and CLIENT_SECRET),
                            'send_job': _job_snapshot(self.server), 'organize_job': _organize_snapshot(self.server)})
            return
        if parsed.path == '/api/send-job':
            self.send_json(_job_snapshot(self.server)); return
        if parsed.path == '/api/organize-job':
            self.send_json(_organize_snapshot(self.server)); return
        self.send_error(404)

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == '/api/connect':
            if not CLIENT_ID or not CLIENT_SECRET: self.send_json({'error': 'Set FDB_GOOGLE_CLIENT_ID and FDB_GOOGLE_CLIENT_SECRET, then restart this local server.'}, 400); return
            self.server.oauth_state = secrets.token_urlsafe(24)
            url = 'https://accounts.google.com/o/oauth2/v2/auth?' + urllib.parse.urlencode({'client_id': CLIENT_ID, 'redirect_uri': CALLBACK, 'response_type': 'code', 'scope': SCOPES, 'access_type': 'offline', 'prompt': 'consent', 'state': self.server.oauth_state})
            self.send_json({'url': url}); return
        if parsed.path.startswith('/api/send/'):
            ref = urllib.parse.unquote(parsed.path[len('/api/send/'):])
            try:
                _send_request(ref)
                self.send_json({'ok': True})
            except Exception as err: self.send_json({'error': str(err)}, 400)
            return
        if parsed.path == '/api/send-batch':
            if not _token(): self.send_json({'error': 'Connect Gmail before starting a send batch.'}, 400); return
            with self.server.send_job_lock:
                job = self.server.send_job
                if job.get('running'):
                    self.send_json({'error': 'A paced send batch is already running.'}, 409); return
                try:
                    with storage.one_at_a_time():
                        state = storage.load()
                        refs = [row['ref'] for row in tracker.listing(state, size=10000)['rows']
                                if state['requests'][row['ref']].get('state') == 'draft' and state['requests'][row['ref']].get('via') != 'form']
                    sent_last_day = _sent_in_last_day(state)
                    capacity = max(0, SEND_DAILY_CAP - sent_last_day)
                    refs = refs[:min(SEND_BATCH_SIZE, capacity)]
                    if not refs:
                        self.send_json({'error': 'No ready email drafts, or the 450 messages per rolling 24-hour limit has been reached.'}, 400); return
                except Exception as err:
                    self.send_json({'error': str(err)}, 400); return
                job = {'running': True, 'sent': 0, 'total': len(refs), 'current': '', 'message': '', 'stop': threading.Event()}
                self.server.send_job = job
                threading.Thread(target=_run_send_job, args=(self.server, refs), daemon=True).start()
            self.send_json({'ok': True, 'total': len(refs), 'interval_seconds': SEND_INTERVAL, 'daily_cap': SEND_DAILY_CAP}); return
        if parsed.path == '/api/send-batch/stop':
            with self.server.send_job_lock:
                if self.server.send_job.get('running'): self.server.send_job['stop'].set()
            self.send_json({'ok': True}); return
        if parsed.path == '/api/organize':
            token = _token()
            if not token: self.send_json({'error': 'Connect Gmail before organizing messages.'}, 400); return
            if 'https://www.googleapis.com/auth/gmail.modify' not in token.get('scope', '').split():
                self.send_json({'error': 'Click Update Gmail access and approve the gmail.modify label permission first.'}, 403); return
            with self.server.organize_lock:
                if self.server.organize_job.get('running'):
                    self.send_json({'error': 'Mail organization is already running.'}, 409); return
                try:
                    with storage.one_at_a_time():
                        state = storage.load()
                        sent_requests = [(r['ref'], r.get('sent_at', 0), state['brokers'].get(r['broker'], {}).get('email', ''))
                                         for r in state.get('requests', {}).values()
                                         if r.get('sent_at') and r.get('via') != 'form' and state['brokers'].get(r['broker'], {}).get('email')]
                        own_addresses = set(address.lower() for address in person.own_emails(state.get('profile') or {}))
                    gmail_address = _gmail('profile').get('emailAddress', '').lower()
                    if gmail_address: own_addresses.add(gmail_address)
                except Exception as err:
                    self.send_json({'error': str(err)}, 400); return
                job = {'running': True, 'processed': 0, 'total': len(sent_requests), 'message': '', 'stop': threading.Event()}
                self.server.organize_job = job
                threading.Thread(target=_run_organize_job, args=(self.server, sent_requests, own_addresses), daemon=True).start()
            self.send_json({'ok': True, 'total': len(sent_requests)}); return
        if parsed.path == '/api/organize/stop':
            with self.server.organize_lock:
                if self.server.organize_job.get('running'): self.server.organize_job['stop'].set()
            self.send_json({'ok': True}); return
        if parsed.path.startswith('/api/form-submitted/'):
            ref = urllib.parse.unquote(parsed.path[len('/api/form-submitted/'):])
            try:
                with storage.one_at_a_time():
                    state = storage.load()
                    req = state.get('requests', {}).get(ref)
                    if not req or not records.form_waiting(req):
                        raise ValueError('This request is not waiting for a form submission.')
                    tracker.mark_sent(state, [ref])
                    storage.save(state)
                self.send_json({'ok': True, 'status': 'sent, waiting'})
            except Exception as err:
                self.send_json({'error': str(err)}, 400)
            return
        if parsed.path == '/api/sync':
            if not self.server.reply_sync_lock.acquire(blocking=False):
                self.send_json({'error': 'A reply check is already running. Try again shortly.'}, 409)
                return
            try:
                self.send_json(_sync_gmail_replies())
            except Exception as err: self.send_json({'error': str(err)}, 400)
            finally:
                self.server.reply_sync_lock.release()
            return
        self.send_error(404)


def _plain_body(payload):
    if payload.get('mimeType') == 'text/plain' and payload.get('body', {}).get('data'):
        return base64.urlsafe_b64decode(payload['body']['data'] + '===').decode('utf-8', 'replace')
    for part in payload.get('parts', []):
        found = _plain_body(part)
        if found: return found
    return ''


def main():
    server = http.server.ThreadingHTTPServer((HOST, PORT), Handler)
    server.send_job_lock = threading.Lock()
    server.send_job = {'running': False, 'sent': 0, 'total': 0, 'current': '', 'message': '', 'stop': threading.Event()}
    server.organize_lock = threading.Lock()
    server.organize_job = {'running': False, 'processed': 0, 'total': 0, 'message': '', 'stop': threading.Event()}
    server.last_sent_reconcile = 0
    server.reply_sync_lock = threading.Lock()
    server.auto_reply_sync_stop = threading.Event()
    threading.Thread(target=_auto_reply_sync_loop, args=(server,), daemon=True).start()
    print('Dashboard: http://%s:%d (local computer only)' % (HOST, PORT))
    threading.Timer(.6, lambda: webbrowser.open('http://%s:%d' % (HOST, PORT))).start()
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally:
        server.auto_reply_sync_stop.set()
        server.server_close()


if __name__ == '__main__': main()
