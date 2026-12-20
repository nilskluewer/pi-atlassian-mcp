"""Read the public filtered catalog, not detail pages or the featured carousel."""
from html.parser import HTMLParser
from urllib.parse import unquote
from urllib.request import urlopen

URL = 'https://pi.dev/packages?name=nilskluewer'
EXPECTED = {'@nilskluewer/pi-' + suffix for suffix in (
    'atlassian-mcp', 'auto-permission-gate', 'cache-guard', 'copy-to-clipboard',
    'cost-transparency-statusline', 'gcp-agent-platform', 'subagent',
)} | {'pi-web-search-research-llm-gcp'}


class Results(HTMLParser):
    def __init__(self):
        super().__init__()
        self.filtered = False
        self.names = set()

    def handle_starttag(self, tag, attrs):
        fields = dict(attrs)
        if tag == 'input' and fields.get('name') == 'name':
            self.filtered = fields.get('value') == 'nilskluewer'
        if self.filtered and tag == 'a' and fields.get('data-package-link') == 'true':
            path = unquote(fields.get('href', ''))
            if path.startswith('/packages/'):
                self.names.add(path[len('/packages/'):])


if __name__ == '__main__':
    try:
        with urlopen(URL, timeout=30) as response:
            html = response.read().decode('utf-8')
        parser = Results()
        parser.feed(html)
        if not parser.filtered or not parser.names:
            print('Unknown: no recognizable filtered result cards; check in a browser.')
        elif EXPECTED <= parser.names:
            print('Confirmed: all eight packages appear in the filtered catalog.')
        else:
            print('Not seen on the filtered results page: ' + ', '.join(sorted(EXPECTED - parser.names)))
    except (OSError, UnicodeError) as error:
        print(f'Unknown: catalog request failed ({error}).')
