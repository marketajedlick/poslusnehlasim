from svejk.build.css_min import minify_css


def test_strips_comments_and_whitespace():
    css = "/* hlava */\n.a , .b {\n  color: red ;\n  margin: 0 auto;\n}\n"
    assert minify_css(css) == ".a,.b{color:red;margin:0 auto}"


def test_keeps_strings_calc_and_combinators():
    css = '.x :hover > .y { content: "a , b /* c */ ;}"; width: calc(100% - 2rem); }'
    assert minify_css(css) == '.x :hover > .y{content:"a , b /* c */ ;}";width:calc(100% - 2rem)}'


def test_keeps_media_and():
    css = "@media (min-width: 600px) and (max-width: 900px) { .x { top: 0; } }"
    assert minify_css(css) == "@media (min-width:600px) and (max-width:900px){.x{top:0}}"


def test_sync_static_assets_minifies(tmp_path):
    from svejk.build.export_pages import sync_static_assets

    sync_static_assets(tmp_path)
    out = (tmp_path / "static" / "noviny-dlouhe.css").read_text(encoding="utf-8")
    assert "/*" not in out and "\n" not in out
