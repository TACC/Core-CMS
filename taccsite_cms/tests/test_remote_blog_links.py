from unittest import skipUnless
from unittest.mock import patch

from django.apps import apps
from django.test import RequestFactory, SimpleTestCase, override_settings


@skipUnless(apps.is_installed('djangocms_tacc_remote_content'), 'Remote Content is disabled')
class RemoteBlogLinksTests(SimpleTestCase):
    @override_settings(
        ALLOWED_HOSTS=['news.example'],
        PORTAL_PLUGIN_CONTENT_USE_RELATIVE_PATHS=['.pagination a'],
    )
    def test_article_links_open_in_a_new_tab_only_for_a_different_origin(self):
        from bs4 import BeautifulSoup
        from cms.plugin_pool import plugin_pool
        from djangocms_tacc_remote_content.models import RemoteContent

        plugin = plugin_pool.get_plugin('RemoteContentPlugin')()
        instance = RemoteContent(remote_path='/generated/news/?template=plain.html')
        request = RequestFactory().get('/news/latest-news/', secure=True, headers={'host': 'news.example'})
        source = """
            <section class="blog-list">
                <article class="post-item">
                    <header><h3><a href="/reports/meeting/?view=full#summary">Meeting report</a></h3></header>
                    <footer class="read-more"><a href="../reports/meeting/">Read more</a></footer>
                </article>
                <nav class="pagination"><a href="?page=2">Next</a></nav>
            </section>
            <a href="/contact/">Contact</a>
        """

        for source_root, target in (
            ('https://news.example', None),
            ('https://news.example:443', None),
            ('https://source.example', '_blank'),
            ('https://news.example:8443', '_blank'),
        ):
            with self.subTest(source_root=source_root):
                with override_settings(PORTAL_PLUGIN_CONTENT_NETLOC=source_root):
                    with patch.object(plugin, 'get_source_markup', return_value=source):
                        context = plugin.render({'request': request}, instance, None)

                markup = BeautifulSoup(context['markup'], 'html.parser')
                title = markup.select_one('h3 a')
                footer = markup.select_one('.read-more a')
                self.assertEqual(title['href'], f'{source_root}/reports/meeting/?view=full#summary')
                self.assertEqual(footer['href'], f'{source_root}/generated/reports/meeting/')
                self.assertEqual(title.get('target'), target)
                self.assertEqual(footer.get('target'), target)
                self.assertEqual(markup.select_one('.pagination a')['href'], '?page=2')
                self.assertEqual(markup.find('a', href=f'{source_root}/contact/')['target'], '_blank')
