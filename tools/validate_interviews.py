"""Verify the published transcripts, chapter destinations and per-project cross-links."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree
from build_interviews import editorial_structure, reading_minutes, editorial_only_projects
import json

ROOT = Path(__file__).resolve().parents[1]
SITE = 'https://thearchitect-max.github.io/MyProjects/'


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.anchors = []
        self.ids = []
        self.text = []
        self.canonical = None
        self.profile_interview = None
        self.interview_groups = []
        self.interview_group = None
        self.interview_order = []
        self.alphabet_links = []
        self.interview_titles = {}
        self.current_interview_title = None
        self.headings = []
        self.in_h1 = False
        self.in_body = False
        self.feed(path.read_text(encoding='utf-8'))

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'body':
            self.in_body = True
        if tag == 'h1':
            self.in_h1 = True
        if 'id' in attrs:
            self.ids.append(attrs['id'])
        if tag == 'section' and 'data-interview-letter' in attrs:
            self.interview_group = attrs['data-interview-letter']
            self.interview_groups.append((self.interview_group, attrs.get('id')))
        if tag == 'a':
            self.anchors.append(attrs)
            if 'data-interview-project' in attrs:
                self.interview_order.append((self.interview_group, attrs.get('href')))
                self.current_interview_title = attrs['href']
                self.interview_titles[self.current_interview_title] = ''
            if 'data-interview-letter-link' in attrs:
                self.alphabet_links.append((attrs['data-interview-letter-link'], attrs.get('href')))
        if tag == 'link' and attrs.get('rel') == 'canonical':
            self.canonical = attrs['href']
        if attrs.get('id') == 'app':
            self.profile_interview = attrs.get('data-project-interview')

    def handle_endtag(self, tag):
        if tag == 'section':
            self.interview_group = None
        if tag == 'a':
            self.current_interview_title = None
        if tag == 'h1':
            self.in_h1 = False
        if tag == 'body':
            self.in_body = False

    def handle_data(self, data):
        if self.current_interview_title is not None:
            self.interview_titles[self.current_interview_title] += data
        if self.in_h1 and data.strip():
            self.headings.append(data.strip())
        if self.in_body and data.strip():
            self.text.append(data.strip())


def validate():
    sources = {p.parent.name: p for p in (ROOT / 'interviews').glob('*/transcript.json')}
    assert sources and set(sources) == {p.parent.name for p in (ROOT / 'interviews').glob('*/index.html')}
    projects = json.loads((ROOT / 'assets/buyer-catalogue.json').read_text())['projects']
    standalone_projects = editorial_only_projects(ROOT)
    assert not {p['slug'] for p in standalone_projects} & {p['slug'] for p in projects}
    all_projects = projects + standalone_projects
    assert set(sources) <= {p['slug'] for p in all_projects}
    assert {p['slug'] for p in standalone_projects} <= set(sources)
    editorial = json.loads((ROOT / 'assets/interview-editorial-register.json').read_text())
    assert not {p['ref'] for p in projects if p['slug'] in sources} & set(editorial['withdrawnRefs'])
    sitemap = [loc.text for loc in ElementTree.parse(ROOT / 'sitemap.xml').iterfind('.//{*}loc')]
    index = Page(ROOT / 'interviews/index.html')
    assert index.canonical == SITE + 'interviews/' and sitemap.count(index.canonical) == 1
    # The catalogue title, not the article title or publication date, controls A–Z order.
    expected_groups = {}
    for project in sorted((p for p in all_projects if p['slug'] in sources),
                          key=lambda p: (p['title'].casefold(), p['slug'])):
        initial = project['title'].strip()[:1].upper()
        letter = initial if 'A' <= initial <= 'Z' else 'Other'
        expected_groups.setdefault(letter, []).append('/MyProjects/interviews/' + project['slug'] + '/')
    letters = sorted(expected_groups, key=lambda letter: (letter == 'Other', letter))
    assert index.interview_groups == [(letter, 'interviews-' + letter.lower()) for letter in letters]
    assert index.alphabet_links == [(letter, '#interviews-' + letter.lower()) for letter in letters]
    assert index.interview_order == [(letter, url) for letter in letters for url in expected_groups[letter]]
    assert len(index.ids) == len(set(index.ids))
    assert all(href[1:] in index.ids for _, href in index.alphabet_links)
    total_questions = 0
    total_chapters = 0
    for project in all_projects:
        slug = project['slug']
        standalone = project.get('editorialOnly', False)
        if not standalone:
            display = Page(ROOT / 'displays/products' / slug / 'index.html')
            dossier = Page(ROOT / 'projects' / slug / 'index.html')
            marked = [a['href'] for a in display.anchors if 'data-creator-interview' in a]
            if slug not in sources:
                assert not marked and dossier.profile_interview is None, slug
                continue
        story = json.loads(sources[slug].read_text())
        path = '/MyProjects/interviews/' + slug + '/'
        assert story['ref'] == project['ref'] and story['details']['Project'] == project['title'], slug
        expected_title = project['interviewTitle'] if standalone else editorial['titles'][project['ref']]
        assert story['title'] == expected_title, slug
        assert index.interview_titles.get(path) == story['title'], slug
        if not standalone:
            assert marked == [path] and dossier.profile_interview == path, slug
        assert path in [a['href'] for a in index.anchors] and path + '#future-vision' in [a['href'] for a in index.anchors], slug
        article = Page(sources[slug].with_name('index.html'))
        info = story.get('editorial')
        assert info and info['standard'] == '1.0', slug
        expected_ids, expected_functions = editorial_structure(story)
        long_form = info.get('layout') == 'scientific-long-form'
        assert tuple(s['id'] for s in story['sections']) == expected_ids, slug
        assert tuple(s['editorialFunction'] for s in story['sections']) == expected_functions, slug
        assert len(story['sections'][4]['questions']) >= 3, slug
        assert info['disclosure'] in article.text, slug
        assert 'not a transcript of an independently conducted interview' in info['disclosure'], slug
        assert info['type'] and info['edition'] in ('Standard', 'Compact', 'Extended'), slug
        assert info['revised'] >= story['published'], slug
        assert any(f'{reading_minutes(story)} min read' in t for t in article.text), slug
        assert all(alias in article.ids for s in story['sections'] for alias in s.get('aliases', [])), slug
        article_links = {a['href'] for a in article.anchors}
        assert '/MyProjects/project-disciplines.html' in article_links, slug
        if standalone:
            assert '/MyProjects/project-disciplines.html#' + project['discipline'] in article_links, slug
            assert not any(h.startswith(('/MyProjects/displays/products/' + slug, '/MyProjects/projects/' + slug)) for h in article_links), slug
        else:
            assert urlsplit(project['profileUrl']).path in article_links, slug
        assert article.headings == [story['title']], slug
        assert article.canonical == SITE + 'interviews/' + slug + '/' and sitemap.count(article.canonical) == 1, slug
        assert len(article.ids) == len(set(article.ids)), slug
        links = {a['href'] for a in article.anchors}
        assert '/MyProjects/interviews/' in links, slug
        if not standalone:
            assert urlsplit(project['displayUrl']).path in links, slug
        assert all(href[1:] in article.ids for href in links if href.startswith('#')), slug
        assert {'who','what','when','where','why','future-vision'} <= set(article.ids), slug
        assert not any('#' in t or '*' in t for t in index.text + article.text), slug
        cursor = 0
        for line in story['introduction']:
            cursor = article.text.index(line, cursor) + 1
        def check_takeaways(cursor):
            if 'executiveTakeaways' in story:
                points = story['executiveTakeaways']
                assert len(points) == (5 if long_form else 3), slug
                cursor = article.text.index('Executive Takeaways' if long_form else 'Executive Takeaway', cursor) + 1
                for point in points:
                    cursor = article.text.index(point['title'], cursor) + 1
                    cursor = article.text.index(point['text'], cursor) + 1
            return cursor
        if not long_form:
            cursor = check_takeaways(cursor)
        for section in story['sections']:
            assert '#' + section['id'] in links, (slug, section['id'])
            assert section['questions'], slug
            total_chapters += 1
            for qa in section['questions']:
                cursor = article.text.index(qa['question'], cursor) + 1
                assert qa['answer'], (slug, qa['question'])
                for i, paragraph in enumerate(qa['answer'], 1):
                    cursor = article.text.index(paragraph, cursor) + 1
                    if qa.get('table', {}).get('after') == i:
                        table = qa['table']
                        for cell in [*table['headers'], *(cell for row in table['rows'] for cell in row)]:
                            cursor = article.text.index(cell, cursor) + 1
                total_questions += 1
        if long_form:
            cursor = check_takeaways(cursor)
            if story.get('closingPerspective'):
                cursor = article.text.index('Closing Perspective', cursor) + 1
                for line in story['closingPerspective']:
                    cursor = article.text.index(line, cursor) + 1
        assert story['editorialNote'] in article.text[cursor:], slug
    return dict(interviews=len(sources), questions=total_questions, chapters=total_chapters, projectPairsChecked=len(projects), editorialOnlyInterviews=len(standalone_projects))


if __name__ == '__main__':
    print(json.dumps(validate()))
