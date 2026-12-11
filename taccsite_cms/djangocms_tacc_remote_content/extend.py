from urllib.parse import urlsplit

from django.apps import apps


def extendRemoteContentPlugin():
    if not apps.is_installed('djangocms_tacc_remote_content'):
        return

    from bs4 import BeautifulSoup
    from cms.plugin_pool import plugin_pool
    from djangocms_tacc_remote_content.cms_plugins import RemoteContentPlugin as OriginalRemoteContentPlugin

    class RemoteContentPlugin(OriginalRemoteContentPlugin):
        def render(self, context, instance, placeholder):
            context = super().render(context, instance, placeholder)
            request = context.get('request')
            markup = context.get('markup')
            if request is None or not markup or 'blog-list' not in markup:
                return context

            page = urlsplit(request.build_absolute_uri('/'))
            default_port = 443 if page.scheme == 'https' else 80
            page_port = page.port if page.port is not None else default_port
            soup = BeautifulSoup(markup, 'html.parser')
            changed = False

            # The plugin adds target and crossorigin when it expands a relative href.
            for link in soup.select(
                '.blog-list :is(.post-item > header > h3, .post-item > footer.read-more)'
                ' > a[href][target="_blank"][crossorigin="anonymous"]'
            ):
                destination = urlsplit(link['href'])
                if (
                    destination.scheme == page.scheme
                    and destination.hostname == page.hostname
                    and (destination.port if destination.port is not None else default_port) == page_port
                ):
                    del link['target']
                    changed = True

            if changed:
                context['markup'] = str(soup)
            return context

    plugin_pool.unregister_plugin(OriginalRemoteContentPlugin)
    plugin_pool.register_plugin(RemoteContentPlugin)
