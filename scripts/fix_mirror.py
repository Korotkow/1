RE_CSS_URL = re.compile(
    r"url\(\s*[\"']?(https://ipkorotkov\.online/[^)\"]+)[\"']?\s*\)"
)
RE_WP_GENERATOR = re.compile(
    r"<meta name=['\"]generator['\"] content=['\"](?:WordPress|Site Kit by Google)[^'\"]*['\"]\s*/?>\s*",
    re.I,
)
