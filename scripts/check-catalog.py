"""Read the public filtered catalog, not detail pages or the featured carousel."""
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit
from urllib.request import urlopen

AUTHOR = 'nilskluewer'
URL = f'https://pi.dev/packages?q={AUTHOR}'
# pi-gemini-search is deprecated on npm and replaced by pi-web-search-research-llm-gcp.
EXPECTED = {f'@{AUTHOR}/pi-' + suffix for suffix in (
    'atlassian-mcp', 'auto-permission-gate', 'cache-guard', 'copy-to-clipboard',
    'cost-transparency-statusline', 'gcp-agent-platform', 'read-aloud', 'subagent',
)} | {'pi-web-search-research-llm-gcp'}


class Results(HTMLParser):
    def __init__(self):
        super().__init__()
        self.filtered = False
        self.names = set()

    def handle_starttag(self, tag, attrs):
        fields = dict(attrs)
        if tag == 'input' and fields.get('type') == 'search' and fields.get('name') == 'q':
            self.filtered = fields.get('value') == AUTHOR
        if tag == 'a' and 'package_rows_name' in (fields.get('class') or '').split():
            href = urlsplit(fields.get('href') or '')
            path = unquote(href.path)
            if not (href.scheme or href.netloc) and path.startswith('/packages/'):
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
            print(f'Confirmed: all {len(EXPECTED)} packages appear in the filtered catalog.')
        else:
            print('Not seen on the filtered results page: ' + ', '.join(sorted(EXPECTED - parser.names)))
    except (OSError, UnicodeError) as error:
        print(f'Unknown: catalog request failed ({error}).')
