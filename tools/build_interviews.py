"""Publish creator interviews as static, individually addressable catalogue pages."""
from datetime import date
from math import ceil
from html import escape
from pathlib import Path
from urllib.parse import urlsplit
import json
import re


FIVE_WS = ('who', 'what', 'why', 'where', 'when')
SHORT_LABELS = {key: key.capitalize() for key in (*FIVE_WS, 'how')}
SHORT_LABELS['future-vision'] = 'Future vision'
EDITORIAL_IDS = ('who', 'why', 'what', 'when', 'challenge', 'where', 'future-vision', 'final-question')
EDITORIAL_FUNCTIONS = ('THE ORIGIN', 'THE FUNDAMENTAL QUESTION', 'THE ARCHITECTURE', 'THE EVIDENCE', 'THE CHALLENGE', 'THE APPLICATION', 'THE ULTIMATE OBJECTIVE', 'THE FINAL QUESTION')
LONG_FORM_IDS = ('who', 'why', 'what', 'prediction', 'challenge', 'where', 'independence', 'when', 'ownership', 'future-vision')
LONG_FORM_FUNCTIONS = ('THE ORIGIN', 'THE FUNDAMENTAL QUESTION', 'THE ARCHITECTURE', 'THE PREDICTION', 'THE CHALLENGE', 'THE APPLICATION', 'VALIDATION BEYOND AI', 'THE EVIDENCE', 'SCIENTIFIC INDEPENDENCE & INTELLECTUAL PROPERTY', 'THE ULTIMATE OBJECTIVE')


def editorial_structure(story):
    if story.get('editorial', {}).get('layout') == 'scientific-long-form':
        return LONG_FORM_IDS, LONG_FORM_FUNCTIONS
    return EDITORIAL_IDS, EDITORIAL_FUNCTIONS


def chapter_label(section):
    if 'editorialFunction' in section:
        number = section['chapterNumber'] if 'chapterNumber' in section else EDITORIAL_IDS.index(section['id']) + 1
        return f"{number:02d} / {section['editorialFunction']}"
    return SHORT_LABELS.get(section['id'], section['heading'])


def date_text(value):
    value = date.fromisoformat(value)
    return f"{value.day} {value.strftime('%B %Y')}"


def reading_minutes(story):
    words = ' '.join(text for section in story['sections'] for qa in section['questions'] for text in [qa['question'], *qa['answer']]).split()
    return max(1, ceil(len(words) / 220))


def story_meta(story):
    info = story.get('editorial')
    if not info:
        return ''
    stamp = 'Published' if info.get('firstPublication') else 'Revised'
    label = f"{info['edition']} edition · {reading_minutes(story)} min read · {stamp} {date_text(info['revised'])}"
    return f'<p class="story-meta">{escape(label)}</p>'


def editorial_only_projects(root):
    """Editorial publications are not registered acquisition assets."""
    register = json.loads((root / 'assets/interview-editorial-register.json').read_text(encoding='utf-8'))
    entries = register.get('editorialOnly', [])
    refs = [p['ref'] for p in entries]
    slugs = [p['slug'] for p in entries]
    titles = [p['interviewTitle'] for p in entries]
    if (len(set(refs)) != len(refs) or len(set(slugs)) != len(slugs)
            or len(set(titles)) != len(titles)
            or set(refs) & set(register['titles'])
            or set(titles) & set(register['titles'].values())):
        raise ValueError('Editorial-only identity or title collision')
    for p in entries:
        if (p.get('editorialOnly') is not True or p['ref'].startswith('TA-IP-')
                or not re.fullmatch(r'[a-z][a-z0-9-]*', p['slug'])
                or not re.fullmatch(r'[a-z][a-z0-9-]*', p['discipline'])
                or not p['title'].strip() or not p['interviewTitle'].strip()
                or 'displayUrl' in p or 'profileUrl' in p):
            raise ValueError('Invalid editorial-only record')
    return entries


def story_path(slug):
    return f'interviews/{slug}/'


def display_with_interview(markup, url):
    """Keep one direct link next to the asset dossier, also for templated displays."""
    markup = re.sub(r'<a\b[^>]* data-creator-interview\b[^>]*>.*?</a>', '', markup)
    if not url:
        return markup
    link = f'<a class="button secondary" data-creator-interview href="{escape(url)}">Read the interview</a>'
    anchor = r'(<section class="product-hero">.*?<div class="hero-actions">.*?)</div>'
    markup, count = re.subn(anchor, lambda match: match[1] + link + '</div>', markup, flags=re.S)
    if count != 1:
        raise ValueError(f'Expected one set of project actions for {url}, found {count}')
    return markup


def page(title, summary, route, base, content, article=False):
    prefix = urlsplit(base).path
    current = '' if article else ' aria-current="page"'
    journal_nav = '' if article else f'\n        <a href="{prefix}journal/">Journal</a>'
    return f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <meta name="color-scheme" content="dark">
  <title>{escape(title)} — THEARCHITECT_MAX</title>
  <meta name="description" content="{escape(summary)}">
  <meta property="og:type" content="{'article' if article else 'website'}">
  <meta property="og:title" content="{escape(title)}">
  <meta property="og:description" content="{escape(summary)}">
  <link rel="canonical" href="{base}{route}">
  <link rel="stylesheet" href="{prefix}assets/im4.css?v=im36">
  <link rel="stylesheet" href="{prefix}assets/interviews.css?v=3">
</head>
<body class="journal">
  <a class="skip" href="#main">Skip to content</a>
  <header class="journal-header">
    <div class="journal-shell journal-bar">
      <a class="brand" href="{prefix}" aria-label="THEARCHITECT_MAX portfolio">
        <span class="monogram" aria-hidden="true">TA</span>
        <span class="brand-copy"><strong>THEARCHITECT_MAX</strong><span>Private Technology · Public Catalogue</span></span>
      </a>
      <nav class="journal-links" aria-label="Portfolio navigation">
        <a href="{prefix}">Overview</a>
        <a href="{prefix}displays/">Project displays</a>
        <a href="{prefix}interviews/"{current}>Interviews</a>{journal_nav}
      </nav>
    </div>
  </header>
  <main id="main" tabindex="-1" class="journal-shell">
{content}
  </main>
  <footer class="journal-footer"><div class="journal-shell journal-bar">
    <span>© 2026 THEARCHITECT_MAX</span>
    <nav class="journal-links" aria-label="Footer"><a href="{prefix}interviews/">All interviews</a><a href="{prefix}">Portfolio overview</a></nav>
  </div></footer>
  <script src="{prefix}assets/audio-player.js?v=music4" defer></script>
</body>
</html>
'''


def render_index(stories, base):
    prefix = urlsplit(base).path
    summary = 'Published creator interviews explain the origins, intended audience and future vision of selected projects.'
    feature = ''
    rows = []
    for project, story in stories:
        url = prefix + story_path(project['slug'])
        if 'excerpt' in story and not feature:
            excerpt = story['excerpt']
            section = next(s for s in story['sections'] if s['id'] == excerpt['section'])
            if not any(excerpt['text'] in qa['answer'] for qa in section['questions']):
                raise ValueError(f"Excerpt does not match an answer in {story['ref']}")
            feature = f'''<figure class="journal-excerpt">
          <blockquote>“{escape(excerpt['text'])}”</blockquote>
          <figcaption>From the written interview with THE ARCHITECT on <a href="{url}#{section['id']}">{escape(project['title'])}</a></figcaption>
        </figure>'''
        identity = project['ref'] + (' · Editorial only' if project.get('editorialOnly') else '')
        rows.append((project['title'], project['slug'], f'''      <li class="story-row">
        <div class="story-identity"><span class="journal-label">{escape(identity)}</span><p>{escape(project['title'])}</p></div>
        <div class="story-description"><h3><a data-interview-project href="{url}">{escape(story['title'])}</a></h3>{story_meta(story)}<p>{escape(story['summary'])}</p></div>
        <div class="story-actions"><a class="journal-button" href="{url}" aria-label="Read the interview about {escape(project['title'])}">Read interview</a>
          <a class="text-link" href="{url}#future-vision" aria-label="Future vision for {escape(project['title'])}">Future vision</a></div>
      </li>'''))
    groups = {}
    for name, slug, row in sorted(rows, key=lambda item: (item[0].casefold(), item[1])):
        initial = name.strip()[:1].upper()
        letter = initial if 'A' <= initial <= 'Z' else 'Other'
        groups.setdefault(letter, []).append(row)
    letters = sorted(groups, key=lambda letter: (letter == 'Other', letter))
    navigation = ''.join(f'<a href="#interviews-{letter.lower()}" data-interview-letter-link="{letter}">{letter}</a>' for letter in letters)
    grouped_sections = []
    for letter in letters:
        group_id = 'interviews-' + letter.lower()
        label = 'Projects beginning with ' + letter if letter != 'Other' else 'Other projects'
        group_rows = '\n'.join(groups[letter])
        grouped_sections.append(f'''    <section class="interview-letter-group" id="{group_id}" data-interview-letter="{letter}" aria-labelledby="{group_id}-heading">
      <h2 class="interview-letter-heading" id="{group_id}-heading">{letter}</h2>
      <ul class="story-list" aria-label="{label}">
{group_rows}
      </ul>
    </section>''')
    listing = '\n'.join(grouped_sections)
    editorial_count = sum(bool(p.get('editorialOnly')) for p, _ in stories)
    editorial_notice = (
        ' The collection includes one editorial-only publication outside the registered portfolio.'
        if editorial_count == 1 else
        f' The collection includes {editorial_count} editorial-only publications outside the registered portfolio.'
        if editorial_count else ' The remaining projects have public product dossiers.'
    )
    content = f'''    <header class="journal-masthead">
      <div><p class="journal-label">Conversations with the creator</p><h1>Interviews</h1><p class="journal-deck">{summary}</p><p class="article-disclosure">Written, AI-assisted creator interviews based on project documentation, not transcripts of independently conducted conversations.</p><p>{len(stories)} published interviews.{editorial_notice} Additional interviews are not yet published.</p><p><a class="journal-button" href="{prefix}project-disciplines.html">Browse all interview titles by discipline</a></p></div>
      {feature}
    </header>
    <nav class="interview-alphabet" aria-label="Jump to project initial"><span>Browse A–Z</span>{navigation}</nav>
{listing}'''
    return page('Interviews with THE ARCHITECT', summary, 'interviews/', base, content)


def paragraphs(lines):
    return '\n'.join(f'            <p>{escape(line)}</p>' for line in lines)


def render_answer(qa):
    table = qa.get('table')
    if not table:
        return paragraphs(qa['answer'])
    if (set(table) != {'after', 'headers', 'rows'} or not isinstance(table['after'], int)
            or not 1 <= table['after'] <= len(qa['answer']) or len(table['headers']) != 2
            or not table['rows'] or any(len(row) != 2 for row in table['rows'])):
        raise ValueError('Invalid interview comparison table')
    head = ''.join(f'<th scope="col">{escape(h)}</th>' for h in table['headers'])
    body = ''.join(f'<tr><th scope="row">{escape(row[0])}</th><td>{escape(row[1])}</td></tr>' for row in table['rows'])
    markup = f'            <div class="interview-table-wrap"><table class="interview-table"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'
    lines = []
    for i, line in enumerate(qa['answer'], 1):
        lines.append(paragraphs([line]))
        if i == table['after']:
            lines.append(markup)
    return '\n'.join(lines)


def render_section(section):
    key = section['id']
    heading = escape(section['heading'])
    label = f'<p class="journal-label">{escape(chapter_label(section))}</p>' if key in SHORT_LABELS or 'editorialFunction' in section else ''
    anchors = ''.join(f'<span id="{escape(alias)}" class="chapter-anchor" aria-hidden="true"></span>' for alias in section.get('aliases', []))
    questions = []
    for qa in section['questions']:
        questions.append(f'''        <div class="exchange">
          <h3>{escape(qa['question'])}</h3>
          <div class="answer">
{render_answer(qa)}
          </div>
        </div>''')
    return f'''      <section class="interview-chapter" id="{key}" aria-labelledby="{key}-heading">
        {anchors}{label}<h2 id="{key}-heading">{heading}</h2>
{chr(10).join(questions)}
      </section>'''


def render_takeaways(story):
    items = story.get('executiveTakeaways')
    if items is None:
        return ''
    expected = 5 if story.get('editorial', {}).get('layout') == 'scientific-long-form' else 3
    heading = 'Executive Takeaways' if expected == 5 else 'Executive Takeaway'
    if (not isinstance(items, list) or len(items) != expected
            or any(not isinstance(item, dict) or set(item) != {'title', 'text'}
                   or any(not isinstance(value, str) or not value.strip() for value in item.values())
                   for item in items)):
        raise ValueError(f'Executive Takeaway requires exactly {expected} titled points')
    rows = '\n'.join(f'              <li><p><strong>{escape(item["title"])}</strong> {escape(item["text"])}</p></li>' for item in items)
    return f'''          <aside class="interview-takeaways" aria-label="{heading}">
            <h2 class="journal-label">{heading}</h2>
            <ol>
{rows}
            </ol>
          </aside>
'''


def render_article(project, story, base):
    prefix = urlsplit(base).path
    sections = story['sections']
    section_ids = [s['id'] for s in sections]
    if (len(set(section_ids)) != len(sections) or not set((*FIVE_WS, 'future-vision')) <= set(section_ids)
            or not all(re.fullmatch(r'[a-z][a-z0-9-]*', key) for key in section_ids)):
        raise ValueError(f"Invalid interview chapters for {project['ref']}")
    editorial = story.get('editorial')
    aliases = [alias for section in sections for alias in section.get('aliases', [])]
    if len(set(section_ids + aliases)) != len(section_ids + aliases) or not all(re.fullmatch(r'[a-z][a-z0-9-]*', key) for key in aliases):
        raise ValueError(f'Invalid legacy anchors for {project["ref"]}')
    expected_ids, expected_functions = editorial_structure(story)
    if editorial and (tuple(section_ids) != expected_ids or tuple(s.get('editorialFunction') for s in sections) != expected_functions):
        raise ValueError(f'Invalid editorial structure for {project["ref"]}')
    long_form = editorial and editorial.get('layout') == 'scientific-long-form'
    if long_form:
        sections = [dict(s, chapterNumber=i) for i, s in enumerate(sections, 1)]
    topics = '\n'.join(f'<li><a href="#{s["id"]}">{escape(chapter_label(s))}</a></li>' for s in sections)
    published = date.fromisoformat(story['published'])
    title = escape(story['title'])
    standalone = project.get('editorialOnly', False)
    display_url = prefix + 'project-disciplines.html#' + project['discipline'] if standalone else urlsplit(project['displayUrl']).path
    project_name = escape(project['title'])
    return_label = 'Explore related research' if standalone else 'View project display'
    dossier_link = '' if standalone else f'<a class="text-link" href="{urlsplit(project["profileUrl"]).path}">Asset dossier</a>'
    metadata = ''
    if editorial:
        revision = date.fromisoformat(editorial['revised'])
        stamp = 'Published' if editorial.get('firstPublication') else 'Revised'
        metadata = f'''\n        <p class="article-editorial-meta">{escape(editorial['type'])} · {escape(editorial['edition'])} edition · {reading_minutes(story)} min read (estimated at 220 words/minute) · {stamp} <time datetime="{revision.isoformat()}">{date_text(editorial['revised'])}</time></p>\n        <p class="article-disclosure">{escape(editorial['disclosure'])}</p>'''
    details = '\n'.join(f'<div><dt>{escape(k)}</dt><dd>{escape(v)}</dd></div>' for k, v in story['details'].items())
    credits = '<br>'.join(escape(line) for line in story['credit'])
    chapters = '\n'.join(render_section(s) for s in sections)
    takeaways = render_takeaways(story)
    subtitle = f'\n        <p class="journal-deck">{escape(story["subtitle"])}</p>' if story.get('subtitle') else ''
    closing = ''
    if story.get('closingPerspective'):
        closing = '          <section class="interview-intro" aria-labelledby="closing-perspective-heading"><h2 id="closing-perspective-heading">Closing Perspective</h2>\n' + paragraphs(story['closingPerspective']) + '\n          </section>\n'
    body = (chapters + '\n' + takeaways + closing.rstrip('\n')) if long_form else takeaways + chapters
    content = f'''    <article>
      <header class="article-masthead">
        <nav class="journal-breadcrumb" aria-label="Breadcrumb"><a href="{prefix}interviews/">Interviews</a><span aria-hidden="true">/</span><a href="{display_url}">{project_name}</a></nav>
        <h1>{title}</h1>{subtitle}
        <p class="article-byline">An interview with <strong>THE ARCHITECT</strong> <span aria-hidden="true">·</span> <time datetime="{published.isoformat()}">{published.day} {published.strftime('%B %Y')}</time></p>{metadata}
        <div class="article-start"><a class="journal-button" href="#{sections[0]['id']}">Start the interview</a><a class="text-link" href="#future-vision">Jump to the future vision</a></div>
      </header>
      <div class="interview-layout">
        <aside class="interview-side"><nav aria-label="Interview chapters">
          <details class="chapter-menu" open><summary>In this interview</summary><ul>{topics}</ul></details>
          <a class="project-return" href="{display_url}">{return_label}</a>
        </nav></aside>
        <div class="interview-copy">
          <div class="interview-intro">{paragraphs(story['introduction'])}</div>
{body}
          <footer class="interview-end">
            <p class="journal-label">About this interview</p>
            <p class="credit">{credits}</p>
            <dl class="interview-facts">{details}</dl>
            <p class="editorial-note">{escape(story['editorialNote'])}</p>
            <div class="article-start"><a class="journal-button" href="{display_url}">{return_label}</a>{dossier_link}<a class="text-link" href="{prefix}project-disciplines.html">Project disciplines</a><a class="text-link" href="{prefix}interviews/">All interviews</a></div>
          </footer>
        </div>
      </div>
    </article>'''
    result = page(story['title'] + ' · ' + project['title'], story['summary'],
                story_path(project['slug']), base, content, article=True)
    return result.replace('interviews.css?v=3', 'interviews.css?v=4').replace('audio-player.js?v=music4', 'audio-player.js?v=table1') if long_form else result


def build_interviews(root: Path, projects, base):
    folder = root / 'interviews'
    sources = {p.parent.name: p for p in folder.glob('*/transcript.json')}
    stories = []
    for project in projects:
        slug = project['slug']
        source = sources.pop(slug, None)
        url = urlsplit(base).path + story_path(slug) if source else ''
        display = root / 'displays/products' / slug / 'index.html'
        old = display.read_text(encoding='utf-8')
        new = display_with_interview(old, url)
        if new != old:
            display.write_text(new, encoding='utf-8')
        if source:
            story = json.loads(source.read_text(encoding='utf-8'))
            if story['ref'] != project['ref'] or story['details']['Project'] != project['title']:
                raise ValueError(f'Interview and catalogue identity mismatch for {slug}')
            source.with_name('index.html').write_text(render_article(project, story, base), encoding='utf-8')
            stories.append((project, story))
    for project in editorial_only_projects(root):
        slug = project['slug']
        if slug in {p['slug'] for p in projects}:
            raise ValueError(f'Editorial-only project collides with catalogue: {slug}')
        source = sources.pop(slug, None)
        if source is None:
            raise ValueError(f'Missing editorial-only transcript: {slug}')
        story = json.loads(source.read_text(encoding='utf-8'))
        if (story['ref'] != project['ref'] or story['details']['Project'] != project['title']
                or story['title'] != project['interviewTitle']):
            raise ValueError(f'Editorial-only identity mismatch: {slug}')
        source.with_name('index.html').write_text(render_article(project, story, base), encoding='utf-8')
        stories.append((project, story))
    if sources:
        raise ValueError(f'Interviews without matching catalogue or editorial-only projects: {sorted(sources)}')
    (folder / 'index.html').write_text(render_index(stories, base), encoding='utf-8')
    return {project['slug']: story_path(project['slug']) for project, _ in stories}
