import unittest
from scripts.update_recent import END, START, render, update


def repo(name, date, **kwargs):
    return {"name": name, "pushed_at": date, **kwargs}


class RecentRepositoriesTest(unittest.TestCase):
    def test_filters_sorts_limits_and_escapes(self):
        repos = [repo('old', '2025-01-01T00:00:00Z'),
                 repo('new', '2026-01-01T00:00:00Z', language='<script> & text'),
                 repo('sarch-codelab', '2027-01-01T00:00:00Z'),
                 repo('fork', '2027-01-01T00:00:00Z', fork=True),
                 repo('archived', '2027-01-01T00:00:00Z', archived=True)]
        output = render(repos)
        self.assertLess(output.index('new'), output.index('old'))
        self.assertNotIn('<script>', output)
        self.assertIn('&lt;script&gt; &amp; text', output)
        self.assertNotIn('archived', output)
        self.assertNotIn('fork', output)
        self.assertNotIn('sarch-codelab</strong>', output)
        self.assertEqual(render([repo(str(i), f'2026-01-0{i}T00:00:00Z') for i in range(1, 7)]).count('<li>'), 4)

    def test_update_is_idempotent_and_validates_markers(self):
        original = f'before\n{START}\nold\n{END}\nafter'
        result = update(original, [])
        self.assertEqual(update(result, []), result)
        self.assertTrue(result.endswith('\nafter'))
        for invalid in ('missing', f'{END}\n{START}', original + START):
            with self.assertRaises(ValueError):
                update(invalid, [])


if __name__ == '__main__':
    unittest.main()
