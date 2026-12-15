"""The SPDX License List."""

import json, re, subprocess
from html import escape
from .common import Page, clone, read, retry

DOCSET = 'SPDX_Licenses'
REPOSITORY = 'https://github.com/spdx/license-list-data.git'
SITE = 'https://spdx.org/licenses/'


def latest_version():
    command = ['git', 'ls-remote', '--tags', '--refs', REPOSITORY]
    output = retry(REPOSITORY, lambda: subprocess.run(command, check=True, timeout=60, capture_output=True, text=True).stdout)
    # "v3.29.0", older versions are "v3.9"
    versions = re.findall(r'refs/tags/(v\d+(?:\.\d+)+)$', output, re.M)
    if not versions:
        raise SystemExit('no version found')
    return max(versions, key=lambda version: [int(part) for part in version[1:].split('.')])


def download():
    # the repository is very big, so only download the needed files of the latest version
    target = clone(REPOSITORY, 'spdx', options=['--filter=blob:none', '--sparse', '--branch', latest_version()])
    subprocess.run(['git', '-C', target, 'sparse-checkout', 'set', 'json/details', 'json/exceptions'], check=True, timeout=300)


def load_page(id, data, exception):
    rows = [('Full name', escape(data['name'])), ('Short identifier', '<code>%s</code>' % escape(id))]
    if not exception:
        rows.append(('OSI approved', 'Yes' if data['isOsiApproved'] else 'No'))
        if 'isFsfLibre' in data:
            rows.append(('FSF free/libre', 'Yes' if data['isFsfLibre'] else 'No'))
    if data['isDeprecatedLicenseId']:
        rows.append(('Deprecated', 'since version ' + escape(data['deprecatedVersion']) if 'deprecatedVersion' in data else 'Yes'))
    html = '<h1>%s</h1><table>%s</table>' % (escape(data['name']), ''.join('<tr><th>%s</th><td>%s</td></tr>' % row for row in rows))
    if data['seeAlso']:
        html += '<h2>Other web pages for this %s</h2><ul>%s</ul>' % ('exception' if exception else 'license', ''.join(
            '<li><a href="%s">%s</a></li>' % (escape(url), escape(url)) for url in data['seeAlso']))
    if data.get('licenseComments'):
        html += '<h2>Notes</h2><p>%s</p>' % escape(data['licenseComments'])
    html += '<h2>Text</h2><div class="license">%s</div>' % data['exceptionTextHtml' if exception else 'licenseTextHtml']
    if data.get('standardLicenseHeaderHtml'):
        html += '<h2>Standard License Header</h2><div class="license">%s</div>' % data['standardLicenseHeaderHtml']
    path = 'licenses/%s.html' % id
    name = '%s - %s' % (id, data['name'])
    return Page(path, name, SITE + id + '.html', html, [(name, 'Guide', path)])


def load():
    groups = {'Licenses': [], 'Exceptions': [], 'Deprecated identifiers': []}
    for kind, key, folder in (('licenses', 'licenseId', 'details'), ('exceptions', 'licenseExceptionId', 'exceptions')):
        data = json.loads(read('spdx', 'json', kind + '.json'))
        for item in sorted(data[kind], key=lambda item: item[key].lower()):
            id = item[key]
            page = load_page(id, json.loads(read('spdx', 'json', folder, id + '.json')), kind == 'exceptions')
            groups['Deprecated identifiers' if item['isDeprecatedLicenseId'] else kind.capitalize()].append((id, item['name'], page))
    version = data['licenseListVersion']
    print('SPDX License List', version)

    html = '<h1>SPDX License List %s</h1>' % escape(version)
    for title, items in groups.items():
        html += '<h2>%s</h2><table><tr><th>Full name</th><th>Identifier</th></tr>%s</table>' % (title, ''.join(
            '<tr><td><a href="%s">%s</a></td><td><code>%s</code></td></tr>' % (page.path, escape(name), escape(id)) for id, name, page in items))
    return [page for items in groups.values() for _, _, page in items] + [Page('index.html', 'SPDX Licenses', None, html)]
