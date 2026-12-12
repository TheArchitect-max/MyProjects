#!/usr/bin/env python3
"""Build/check the thematic directory from registered public project records."""
import argparse
import json
from html import escape
from pathlib import Path
from urllib.parse import urlsplit
from build_interviews import editorial_only_projects

ROOT = Path(__file__).resolve().parents[1]
PREFIX = '/MyProjects/'
SITE = 'https://thearchitect-max.github.io/MyProjects/'
TEMPLATE = "<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width,initial-scale=1\"><meta name=\"color-scheme\" content=\"dark\"><title>Project disciplines — THEARCHITECT_MAX</title><meta name=\"description\" content=\"Browse all registered projects by scientific, engineering and commercial discipline.\"><link rel=\"canonical\" href=\"https://thearchitect-max.github.io/MyProjects/project-disciplines.html\"><link rel=\"stylesheet\" href=\"/MyProjects/assets/im4.css?v=im36\"><link rel=\"stylesheet\" href=\"/MyProjects/assets/project-disciplines.css?v=2\"></head>\n<body class=\"discipline-page\"><a class=\"skip\" href=\"#main\">Skip to content</a><header class=\"discipline-header\"><div class=\"discipline-shell\"><a class=\"discipline-brand\" href=\"/MyProjects/\">THEARCHITECT_MAX</a><nav aria-label=\"Primary navigation\"><a href=\"/MyProjects/\">Overview</a><a href=\"/MyProjects/displays/\">Project displays</a><a href=\"/MyProjects/portfolio-register.html\">Asset register</a><a href=\"/MyProjects/interviews/\">Interviews</a></nav></div></header>\n<main id=\"main\" class=\"discipline-shell\"><header class=\"discipline-intro\"><p class=\"eyebrow\">INDEPENDENT RESEARCH &amp; ENGINEERING PORTFOLIO</p><h1>Project disciplines.</h1><p>Explore {{TOTAL}} registered projects across {{GROUPS}} thematic disciplines. Each project has one primary classification, and entries are alphabetical within each discipline.</p><div class=\"discipline-stats\"><div><strong>{{TOTAL}}</strong><span>Registered projects</span></div><div><strong>{{GROUPS}}</strong><span>Disciplines</span></div><div><strong>{{MAIN}}</strong><span>Existing acquisition dossiers</span></div><div><strong>{{EXTRA}}</strong><span>Additional registered assets</span></div></div><p class=\"discipline-boundary\">This is an editorial classification, not a scientific qualification or valuation. The existing {{MAIN}}-asset acquisition offer and buyer categories remain unchanged; the {{EXTRA}} additional assets remain separately registered. Research hypotheses and future objectives are not demonstrated results.</p><p class=\"discipline-editorial-summary\">Registered-project interview title register: <strong>{{PUBLISHED}} published</strong> · {{PROPOSED}} proposed, not published · {{WITHDRAWN}} withdrawn, not published. Only published interviews have reading links.</p>{{EDITORIAL_ONLY_SUMMARY}}</header>\n<nav class=\"discipline-nav\" aria-label=\"Jump to discipline\">{{NAV}}</nav>\n{{SECTIONS}}\n</main><footer class=\"discipline-header\"><div class=\"discipline-shell\"><p>© 2026 THEARCHITECT_MAX · First-party rights reserved.</p><a href=\"/MyProjects/portfolio-register.html\">Review the complete asset register</a></div></footer></body></html>\n"

def build_project_disciplines(root=ROOT, check=False):
    def read(path):
        return json.loads((root / path).read_text(encoding='utf-8'))
    main = read('assets/buyer-catalogue.json')['projects']
    extra = read('displays/additional-assets-20261210.json')['projects']
    groups = read('assets/project-disciplines.json')['groups']
    editorial = read('assets/interview-editorial-register.json')
    titles = editorial['titles']
    withdrawn = set(editorial['withdrawnRefs'])
    projects = main + extra
    by_ref = {p['ref']: p for p in projects}
    extra_refs = {p['ref'] for p in extra}
    assigned = [ref for group in groups for ref in group['refs']]
    if len(by_ref) != len(projects) or len(assigned) != len(set(assigned)) or set(assigned) != set(by_ref):
        raise ValueError('Every registered asset requires exactly one explicit thematic assignment')
    if len({g['id'] for g in groups}) != len(groups) or len({g['roman'] for g in groups}) != len(groups) or any(not g['refs'] for g in groups):
        raise ValueError('Duplicate or empty discipline')
    if set(titles) != set(by_ref) or any(not isinstance(title, str) or not title.strip() for title in titles.values()) or len(set(titles.values())) != len(titles):
        raise ValueError('Every registered project requires a distinct editorial interview title')
    if not withdrawn <= set(by_ref) or len(withdrawn) != len(editorial['withdrawnRefs']):
        raise ValueError('Invalid withdrawn editorial references')
    interviews = {p.parent.name for p in (root / 'interviews').glob('*/transcript.json')}
    standalone = editorial_only_projects(root)
    registered_slugs = {p['slug'] for p in projects}
    standalone_slugs = {p['slug'] for p in standalone}
    if (registered_slugs & standalone_slugs or not standalone_slugs <= interviews
            or not interviews <= registered_slugs | standalone_slugs
            or any(p['discipline'] not in {g['id'] for g in groups} for p in standalone)):
        raise ValueError('Invalid registered or editorial-only interview assignment')
    for p in standalone:
        transcript = read('interviews/' + p['slug'] + '/transcript.json')
        if (transcript['ref'] != p['ref'] or transcript['title'] != p['interviewTitle']
                or transcript['details']['Project'] != p['title']
                or not (root / 'interviews' / p['slug'] / 'index.html').is_file()):
            raise ValueError('Invalid editorial-only publication: ' + p['ref'])
    published_refs = {p['ref'] for p in projects if p['slug'] in interviews}
    if published_refs & withdrawn:
        raise ValueError('Withdrawn interview must be explicitly reinstated before publication')
    labels = {'published': 'Published interview', 'proposed': 'Proposed interview title — not published', 'withdrawn': 'Withdrawn interview — not published'}
    def status(ref):
        return 'published' if ref in published_refs else 'withdrawn' if ref in withdrawn else 'proposed'
    for p in projects:
        if p['slug'] in interviews:
            transcript = read('interviews/' + p['slug'] + '/transcript.json')
            title = transcript['title']
            if title != titles[p['ref']]:
                raise ValueError('Published title does not match editorial register: ' + p['ref'])
        for key in ('displayUrl', 'profileUrl'):
            path = urlsplit(p[key]).path
            if not p[key].startswith(SITE) or not path.startswith(PREFIX) or not (root / path[len(PREFIX):] / 'index.html').is_file():
                raise ValueError('Missing project destination: ' + p['ref'])
        if p['slug'] in interviews and not (root / 'interviews' / p['slug'] / 'index.html').is_file():
            raise ValueError('Missing interview destination: ' + p['ref'])
    def members(group):
        return sorted((by_ref[ref] for ref in group['refs']), key=lambda p: (p['title'].casefold(), p['ref']))
    def card(p):
        marker = ' · Additional registered asset' if p['ref'] in extra_refs else ''
        interview = f' · <a href="{PREFIX}interviews/{escape(p["slug"])}/">Interview</a>' if p['slug'] in interviews else ''
        state = status(p['ref'])
        editorial_line = f'<p class="discipline-interview" data-interview-status="{state}"><span>{escape(labels[state])}</span><strong>{escape(titles[p["ref"]])}</strong></p>'
        return f'<li data-project-ref="{escape(p["ref"])}"><p class="discipline-id">{escape(p["ref"])} · {escape(p["referenceName"])}{marker}</p><h3><a href="{escape(p["displayUrl"])}">{escape(p["title"])}</a></h3><p class="discipline-stage">{escape(p.get("maturity", p.get("stage", "")))}</p>{editorial_line}<p class="discipline-links"><a href="{escape(p["displayUrl"])}">Project display</a> · <a href="{escape(p["profileUrl"])}">Asset dossier</a>{interview}</p></li>'
    def related(g):
        return ''.join(f'<p class="discipline-editorial-summary">Additional editorial publication (outside the registered portfolio): <a href="{PREFIX}interviews/{escape(p["slug"])}/">{escape(p["interviewTitle"])}</a> — {escape(p["ref"])}.</p>' for p in standalone if p['discipline'] == g['id'])
    def section(g):
        rows = '\n'.join(card(p) for p in members(g))
        return f'<section class="discipline-section" id="{g["id"]}" aria-labelledby="{g["id"]}-heading"><div class="discipline-heading"><div><p class="eyebrow">DISCIPLINE {g["roman"]}</p><h2 id="{g["id"]}-heading">{escape(g["title"])}</h2><p>{escape(g["description"])}</p></div><strong>{len(g["refs"])} projects</strong></div><ul class="discipline-projects">{rows}</ul>{related(g)}</section>'
    navigation = '\n'.join(f'<a href="#{g["id"]}"><span>{g["roman"]}.</span> {escape(g["title"])} <small>{len(g["refs"])}</small></a>' for g in groups)
    count = len(standalone)
    extra_summary = (
        '<p class="discipline-editorial-summary">1 additional editorial interview is listed separately; it is not included in the registered project count.</p>'
        if count == 1 else
        f'<p class="discipline-editorial-summary">{count} additional editorial interviews are listed separately; they are not included in the registered project count.</p>'
        if count else ''
    )
    page = TEMPLATE
    for key, value in {'TOTAL': len(projects), 'GROUPS': len(groups), 'MAIN': len(main), 'EXTRA': len(extra), 'PUBLISHED': len(published_refs), 'PROPOSED': len(projects) - len(published_refs) - len(withdrawn), 'WITHDRAWN': len(withdrawn), 'EDITORIAL_ONLY_SUMMARY': extra_summary, 'NAV': navigation, 'SECTIONS': '\n'.join(section(g) for g in groups)}.items():
        page = page.replace('{{' + key + '}}', str(value))
    doc = f'# Project disciplines\n\n{len(projects)} registered projects in {len(groups)} primary disciplines; {len(main)} existing acquisition dossiers and {len(extra)} additional registered assets. This is an editorial classification, not a change to pricing, scientific qualification, buyer categories, rights or acquisition scope. Each project is listed once, alphabetically within its primary discipline. The additional assets remain outside the existing acquisition offer.\n\nInterview titles are editorial metadata. Only published interviews have reading links; proposed and withdrawn titles are not published interviews.\n\n'
    blocks = []
    for g in groups:
        rows = []
        for p in members(g):
            marker = ' — additional registered asset' if p['ref'] in extra_refs else ''
            interview = f' · [Interview]({SITE}interviews/{p["slug"]}/)' if p['slug'] in interviews else ''
            rows.append(f'- **{p["ref"]} — {p["title"]}** ({p["referenceName"]}){marker} · [Project display]({p["displayUrl"]}) · [Asset dossier]({p["profileUrl"]}){interview} · **{labels[status(p["ref"])]}:** {titles[p["ref"]]}')
        related_md = ''.join(f'\n\nAdditional editorial publication (outside the registered portfolio): [{p["interviewTitle"]}]({SITE}interviews/{p["slug"]}/) — {p["ref"]}.' for p in standalone if p['discipline'] == g['id'])
        blocks.append(f'## {g["roman"]}. {g["title"]} ({len(g["refs"])})\n\n{g["description"]}\n\n' + '\n'.join(rows) + related_md)
    doc += '\n\n'.join(blocks) + '\n'
    for path, content in [('project-disciplines.html', page), ('PROJECT_DISCIPLINES.md', doc)]:
        target = root / path
        if check:
            if not target.is_file() or target.read_text(encoding='utf-8') != content:
                raise ValueError('Stale thematic publication: ' + path)
        else:
            target.write_text(content, encoding='utf-8')
    return {'projects': len(projects), 'disciplines': len(groups), 'existing': len(main), 'additional': len(extra), 'interviews': len(interviews), 'editorial_only_interviews': len(standalone), 'editorial_titles': len(titles), 'proposed': len(projects) - len(published_refs) - len(withdrawn), 'withdrawn': len(withdrawn)}

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    print(json.dumps(build_project_disciplines(check=parser.parse_args().check)))
