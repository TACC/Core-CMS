'''
A `settings_custom.py` file can override default values in `settings.py`.

The file is loaded after default settings but before settings assignment is complete, so we can override settings in:
- _either_ `settings_custom.py` (usually set in custom sites)
- _or_ in `settings_local.py` (usually used in a local dev environment)

To override a setting:
1. Copy/Paste the default settings.
2. Set the new/custom values.

If a setting override is for a custom CMS Project, the change is made in the `settings_custom.py` file of that project's directory and (if not a secret) can be committed.

Unless modifying default behavior for the CMS Core (and thus all custom Projects) (which probably means that setting should be in the `settings.py` file), the `settings_custom.py` file that should be modified is the one in the appropriate CMS Project directory.
'''

########################
# WALKTHROUGH
########################

AUTH_LDAP_SERVER_URI = "ldap://cluster.ldap.tacc.utexas.edu"

########################
# DJANGO_CMS
########################

CMS_TEMPLATES = (
    ('standard.html', 'Standard'),
    ('fullwidth.html', 'Full Width'),
    ('content.html', 'Content Only'),

    # WARNING: Only enable as needed
    # ('plain.html', 'Plain'),          # TACC/Core-CMS#868
)

########################
# CUSTOM PORTAL BRANDING
########################

from taccsite_cms._settings.branding import *

# Edit this config as needed for the project branding used in the navigation bar header.
CUSTOM_BRANDING = [
    "portal",
    "taccsite_custom/static/img/other-funder-logo.svg",
    "branding-logo--short",
    "https://cep.tacc.utexas.edu",
    "_blank",
    "Portal Logo",
    "anonymous",
    "True",
]

# Generic TACC Portals.
PORTAL_BRANDING = [ PORTAL_BRANDING_TACC, PORTAL_BRANDING_UTEXAS ]

# Custom-Branded Portals (Non-NSF).
# PORTAL_BRANDING = [ PORTAL_BRANDING_TACC, PORTAL_BRANDING_UTEXAS, CUSTOM_BRANDING ]

# NSF-Funded Generic TACC Portals.
# PORTAL_BRANDING = [ PORTAL_BRANDING_NSF, PORTAL_BRANDING_TACC, PORTAL_BRANDING_UTEXAS ]

# NSF-Funded & Custom-Branded Portals.
# PORTAL_BRANDING = [ PORTAL_BRANDING_NSF, PORTAL_BRANDING_TACC, PORTAL_BRANDING_UTEXAS, CUSTOM_BRANDING ]

########################
# TACC: LOGO & FAVICON
########################

# Edit this config as needed for the project logo used in the navigation bar.
# To hide logo, set `TACC_LOGO = False`.
PORTAL_LOGO = {
    "is_remote": True,
    "img_file_src": "https://cdn.jsdelivr.net/gh/TACC/Core-CMS-Custom@main/core-portal/img/logo.svg",
    "img_class": "", # additional class names
    "link_href": "/",
    "link_target": "_self",
    "link_name": "Custom CMS Homepage",
    "img_alt_text": "Custom CMS Logo", # E.g. PT DataX, Frontera
    "img_crossorigin": "anonymous",
}

# Edit this config as needed for the project favicon used in the browser navbar.
# If `INCLUDES_CORE_PORTAL = True` and you set `PORTAL_FAVICON`, then:
# https://github.com/TACC/Core-CMS-Custom/blob/d4c93af/docs/port-project.md#has-a-core-portal
PORTAL_FAVICON = {
    "is_remote": True,
    "img_file_src": "https://cdn.jsdelivr.net/gh/TACC/Core-CMS@v4.33.0/taccsite_cms/static/site_cms/img/favicons/favicon.ico",
}
# The PORTAL_FAVICON_HTML takes precedence over PORTAL_FAVICON,
# This HTML is like output from https://realfavicongenerator.net/ circa 2025-09
# favicon_path = "https://cdn.jsdelivr.net/gh/TACC/Core-CMS-Custom@________/________/favicon/"
# PORTAL_FAVICON_HTML = f'''
#     <link rel="icon" type="image/png" href="{favicon_path}favicon-96x96.png" sizes="96x96" />
#     <link rel="icon" type="image/svg+xml" href="{favicon_path}favicon.svg" />
#     <link rel="shortcut icon" href="{favicon_path}favicon.ico" />
#     <link rel="apple-touch-icon" sizes="180x180" href="{favicon_path}apple-touch-icon.png" />
#     <meta name="apple-mobile-web-app-title" content="________" />
#     <link rel="manifest" href="{favicon_path}site.webmanifest" />
# '''

########################
# TACC: SOCIAL MEDIA
########################

# To disable "share this:" links (e.g. on News)
# PORTAL_SOCIAL_SHARE_PLATFORMS = []

# To disable social media profile links (e.g. in Footer)
# PORTAL_SOCIAL_MEDIA_PLATFORMS = []

########################
# SEARCH
########################

# To support Google search
PORTAL_SEARCH_PATH = '/search/'
PORTAL_SEARCH_QUERY_PARAM_NAME = 'q'
PORTAL_SEARCH_INDEX_IS_AUTOMATIC = False
SEARCH_PAGE_AUTO_SETUP = True
GOOGLE_SEARCH_ENGINE_ID = ''

########################
# DJANGOCMS_BLOG
########################

EXTRA_INSTALLED_APPS = [
    # DJANGOCMS_BLOG
    'parler',
    'taggit',
    'taggit_autosuggest',
    'sortedm2m',
    'djangocms_blog',
    # WARNING: Only enable as needed
    # TACC: REMOTE_CONTENT
    # 'djangocms_tacc_remote_content',  # TACC/Core-CMS#868
]

BLOG_AUTO_SETUP = True # Set to False after setup (minimize overhead)
BLOG_AUTO_HOME_TITLE ='Home'
BLOG_AUTO_BLOG_TITLE = 'News'
BLOG_AUTO_APP_TITLE = 'News'
BLOG_AUTO_NAMESPACE = 'News'
BLOG_ENABLE_COMMENTS = False

########################
# DJANGOCMS_BLOG: TACC
########################

PORTAL_BLOG_SHOW_CATEGORIES = False
PORTAL_BLOG_SHOW_TAGS = False
PORTAL_BLOG_SHOW_AUTO_MAIN_IMAGE = False
PORTAL_BLOG_SHOW_BACK_LINK = False
# PORTAL_BLOG_LIST_LAYOUT = 'grid'
# PORTAL_BLOG_LIST_LAYOUT = {
#     'News': 'list',
#     'Project Highlights': 'grid',
#     'default': 'list',
# }
