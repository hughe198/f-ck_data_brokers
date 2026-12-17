import base64
import email
from unittest import mock

from fuck_data_brokers import storage, tracker, web
from tests.support import FdbCase


class WebSendingRecoveryTests(FdbCase):
    def test_a_gmail_acceptance_before_a_failed_save_is_reconciled_without_resending(self):
        self.person()
        request = tracker.prepare(self.state, 1)[0]
        storage.save(self.state)
        ref = request['ref']
        sent_message = {}
        send_calls = []

        def gmail(path, method='GET', payload=None):
            if path == 'profile':
                return {'emailAddress': 'avery@example.com'}
            if path == 'messages/send':
                send_calls.append(payload)
                state = storage.load()
                self.assertIn('pending_send', state['requests'][ref])
                parsed = email.message_from_bytes(base64.urlsafe_b64decode(payload['raw'] + '==='))
                sent_message.update({
                    'id': 'gmail-message-id',
                    'threadId': 'gmail-thread-id',
                    'payload': {'headers': [{'name': key, 'value': parsed[key]}
                                            for key in ('To', 'Subject', 'Message-ID', 'X-FDB-Reference')]},
                })
                return {'id': sent_message['id'], 'threadId': sent_message['threadId']}
            if path.startswith('messages?'):
                return {'messages': [{'id': sent_message['id'], 'threadId': sent_message['threadId']}]} if sent_message else {}
            if path.startswith('messages/gmail-message-id?'):
                return sent_message
            raise AssertionError('Unexpected Gmail request: ' + path)

        save = storage.save
        save_calls = []

        def fail_after_gmail_acceptance(state):
            save_calls.append(state)
            if len(save_calls) == 2:
                raise OSError('simulated interruption after Gmail accepted the message')
            return save(state)

        with mock.patch.object(web, '_gmail', side_effect=gmail), \
                mock.patch.object(web, '_ensure_label', return_value='label-id'), \
                mock.patch.object(web, '_label_threads'), \
                mock.patch.object(storage, 'save', side_effect=fail_after_gmail_acceptance):
            with self.assertRaisesRegex(OSError, 'simulated interruption'):
                web._send_request(ref)

        self.assertEqual(len(send_calls), 1)
        interrupted = storage.load()['requests'][ref]
        self.assertEqual(interrupted['state'], 'draft')
        self.assertIn('pending_send', interrupted)

        with mock.patch.object(web, '_gmail', side_effect=gmail):
            self.assertEqual(web._reconcile_sent_drafts(), 1)

        recovered = storage.load()['requests'][ref]
        self.assertEqual(recovered['state'], 'sent')
        self.assertEqual(recovered['gmail_message_id'], 'gmail-message-id')
        self.assertEqual(recovered['gmail_thread_id'], 'gmail-thread-id')
        self.assertNotIn('pending_send', recovered)
        self.assertEqual(len(send_calls), 1)
