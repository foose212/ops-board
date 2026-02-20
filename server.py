#!/usr/bin/env python3
"""Kanban board server — serves static files + handles note saves."""
import json, os, sys
from http.server import HTTPServer, SimpleHTTPRequestHandler
from datetime import datetime, timezone

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'board-data.json')

class Handler(SimpleHTTPRequestHandler):
    def do_POST(self):
        if self.path == '/api/note':
            length = int(self.headers.get('Content-Length', 0))
            body = json.loads(self.rfile.read(length))
            card_id = body.get('cardId')
            note_text = body.get('text', '').strip()
            author = body.get('author', 'David')

            if not card_id:
                self.send_error(400, 'Missing cardId')
                return

            with open(DATA_FILE, 'r') as f:
                data = json.load(f)

            # Find the card and add/update notes
            found = False
            for col in data['columns']:
                for card in col['cards']:
                    if card['id'] == card_id:
                        if 'notes' not in card:
                            card['notes'] = []
                        if note_text:
                            card['notes'].append({
                                'author': author,
                                'text': note_text,
                                'timestamp': datetime.now(timezone.utc).isoformat()
                            })
                        data['lastUpdated'] = datetime.now(timezone.utc).isoformat()
                        found = True
                        break
                if found:
                    break

            if not found:
                self.send_error(404, 'Card not found')
                return

            with open(DATA_FILE, 'w') as f:
                json.dump(data, f, indent=2)

            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({'ok': True}).encode())
        elif self.path == '/api/reassign':
            length = int(self.headers.get('Content-Length', 0))
            body = json.loads(self.rfile.read(length))
            card_id = body.get('cardId')
            new_agent = body.get('agent')

            if not card_id or not new_agent:
                self.send_error(400, 'Missing cardId or agent')
                return

            with open(DATA_FILE, 'r') as f:
                data = json.load(f)

            found = False
            for col in data['columns']:
                for card in col['cards']:
                    if card['id'] == card_id:
                        old_agent = card.get('agent', '?')
                        card['agent'] = new_agent
                        # Log the reassignment as a chat message
                        if 'notes' not in card:
                            card['notes'] = []
                        old_name = data.get('agents', {}).get(old_agent, {}).get('name', old_agent)
                        new_name = data.get('agents', {}).get(new_agent, {}).get('name', new_agent)
                        card['notes'].append({
                            'author': 'System',
                            'text': f'Reassigned from {old_name} to {new_name}',
                            'timestamp': datetime.now(timezone.utc).isoformat()
                        })
                        data['lastUpdated'] = datetime.now(timezone.utc).isoformat()
                        found = True
                        break
                if found:
                    break

            if not found:
                self.send_error(404, 'Card not found')
                return

            with open(DATA_FILE, 'w') as f:
                json.dump(data, f, indent=2)

            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({'ok': True}).encode())
        else:
            self.send_error(404)

    def log_message(self, format, *args):
        pass  # Silence logs

if __name__ == '__main__':
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8420
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    httpd = HTTPServer(('127.0.0.1', port), Handler)
    print(f'Kanban server on http://localhost:{port}')
    httpd.serve_forever()
