"""The frontier map: evidence rules, generated pages and their links, and the unlisted pilot."""
import copy
import json
import posixpath
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import build as frontiers  # noqa: E402


class FrontierMapTest(unittest.TestCase):
    def setUp(self):
        self.data = frontiers.load()

    def rejected(self, change):
        data = copy.deepcopy(self.data)
        change({n['id']: n for n in data['nodes']}, data)
        with self.assertRaises(AssertionError):
            frontiers.validate(data)

    def test_map_is_valid(self):
        frontiers.validate(self.data)

    def test_status_needs_a_source(self):
        self.rejected(lambda nodes, _: nodes['npt-bound'].update(sources=[]))

    def test_source_must_exist(self):
        self.rejected(lambda nodes, _: nodes['npt-bound'].update(sources=['0000.00000']))

    def test_link_must_resolve(self):
        self.rejected(lambda nodes, _: nodes['npt-bound'].update(links=[{'to': 'missing', 'rel': 'related'}]))

    def test_claim_must_say_what_is_unknown(self):
        self.rejected(lambda nodes, _: nodes['two-copy-werner'].pop('unknown'))

    def test_every_local_link_resolves(self):
        pages = frontiers.render(self.data)
        for page, html in pages.items():
            for ref in re.findall(r'(?:href|src)="([^"#?]+)', html):
                if re.match(r'[a-z]+:', ref):
                    continue
                target = posixpath.normpath(posixpath.join(posixpath.dirname(page), ref))
                if not target.startswith('../'):  # the site's own files are the site's to check
                    self.assertTrue(target in pages or (ROOT / target).is_file(), f'{page} -> {ref}')

    def test_pages_wear_the_site_bar(self):
        for page, html in frontiers.render(self.data).items():
            self.assertNotIn('{root}', html)
            self.assertIn('data-section="research" aria-current="location"', html, page)
            self.assertIn(f'href="{"../" * (page.count("/") + 1)}map/index.html"', html, page)

    def test_pilot_is_unlisted(self):
        for html in frontiers.render(self.data).values():
            self.assertIn('<meta name="robots" content="noindex">', html)

    def test_project_file_describes_the_project(self):
        project = json.loads((ROOT / 'project.json').read_text())
        self.assertLessEqual(set(project), {'title', 'objective', 'description', 'question', 'status', 'places'})
        self.assertTrue(project['title'] and project['objective'])

    def test_every_node_links_to_its_page(self):
        html = frontiers.render(self.data)['index.html']
        for node in self.data['nodes']:
            self.assertIn(f'href="{node["id"]}/index.html"', html)


class DeepMapTest(unittest.TestCase):
    def setUp(self):
        self.parent = frontiers.load()
        self.deep = frontiers.load_deep_maps(self.parent)[0]

    def rejected(self, change):
        deep = copy.deepcopy(self.deep)
        change({n['id']: n for n in deep['nodes']})
        with self.assertRaises(AssertionError):
            frontiers.resolve_deep_map(self.parent, deep)

    def test_map_is_valid(self):
        frontiers.resolve_deep_map(self.parent, self.deep)

    def test_every_node_reaches_the_root(self):
        self.rejected(lambda nodes: nodes['cut'].update(parent='cut-tps'))

    def test_frontier_links_must_resolve(self):
        self.rejected(lambda nodes: nodes['cut'].update(map=['missing']))

    def test_page_is_unlisted_and_linked_from_the_frontier_map(self):
        pages = frontiers.render(self.parent)
        self.assertIn('<meta name="robots" content="noindex">', pages['bipartite/index.html'])
        self.assertIn('href="bipartite/index.html"', pages['index.html'])

    def test_outline_holds_every_idea_without_javascript(self):
        html = frontiers.render(self.parent)['bipartite/index.html']
        for node in self.deep['nodes'][1:]:
            self.assertIn(f'id="outline-{node["id"]}"', html)


if __name__ == '__main__':
    unittest.main()
