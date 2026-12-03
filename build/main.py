import sys, markdown, random
from pathlib import Path

POST_TEMPLATE_PATH  = Path("./build/post_template.html")
HEAD_PATH = Path("./build/head.html")
FOOTER_PATH = Path("./build/footer.html")

MD_EXT = [
    "extra"
]
MD_CONFIG = {
    "extra": {
        "footnotes": {
            "BACKLINK_TEXT": "<"
        }
    }
}


def convert_post(file, posts_dir, post_template, head, footer, private=False, hidden=False):
    lines = file.read_text(encoding="utf-8").splitlines(keepends=True)
    
    id = file.stem
    if private or hidden: id = id + ".wip"
        
    title = lines[0].rstrip("\n").lstrip("#").strip()
    pre = "[private] " if private else "[hidden] " if hidden else ""
    title = pre + title

    subtitle = lines[1].rstrip("\n")
    date = lines[2].rstrip("\n")

    body_md = "".join(lines[3:]).replace("\\", "&#92;")
    
    body_html = markdown.markdown(
        body_md,
        extensions=MD_EXT,
        extension_configs=MD_CONFIG
    )

    html = post_template.format(
        head=head,
        title=title, 
        subtitle=subtitle, 
        date=date,
        body=body_html,
        footer=footer
    )

    post_dir = posts_dir / id
    post_dir.mkdir(parents=True, exist_ok=True)

    (post_dir / "index.html").write_text(html, encoding="utf-8")
    
    print("    " + pre + id)

    return id, title, subtitle, date, private, hidden


def clean_string(s):
    return s.replace("\"", "&quot;").replace("\\", "&#92;")


def patch_script(manifest, posts_dir):
    script_path = (posts_dir / "script.js")
    script = script_path.read_text(encoding="utf-8")

    patched_script = script.replace("INSERT_MANIFEST_HERE", manifest)
    script_path.write_text(patched_script, encoding="utf-8")


def id_colour(id):
    rgb = [60, 179, 113]
    rng = 50

    random.seed(id)
    for i in range(0, 3):
        rgb[i] = rgb[i] + random.randint(0, 2*rng) - rng

    h = "#" + hex(1 << 24 | rgb[0] << 16 | rgb[1] << 8 | rgb[2])[3:]

    return f""" style="color: {h}\""""


def generate_index(posts, posts_dir, head, footer):
    index_path = (posts_dir / "index.html")
    index = index_path.read_text(encoding="utf-8")
    post_item = """            <div class="post-item{private}{hidden}">
                <h2><a href="./{id}"{style}>{title}</a></h2>
                <p>{subtitle}</p>
                <p class="date">{date}</p>
            </div>

"""
    
    posts.sort(reverse=True, key=lambda x: x[3])    # TODO?

    post_list = ""

    for post in posts:
        post_list = post_list + post_item.format(
            id = post[0],
            title = post[1],
            subtitle = post[2],
            date = post[3],
            private = " private-post" if post[4] else "",
            hidden = " hidden-post" if post[5] else "",
            style = id_colour(post[0]) if not (post[4] or post[5]) else ""
        )

    post_list = post_list[:-2]

    patched_index = index.format(
        posts=post_list,
        head=head,
        footer=footer
    )

    index_path.write_text(patched_index, encoding="utf-8")

    print("generated index")


def generate_manifest(posts, output_dir, posts_dir):
    manifest_item = """  {{
    "id": "{id}",
    "title": "{title}",
    "subtitle": "{subtitle}",
    "date": "{date}",
    "private": {private},
    "hidden": {hidden}
  }},\n"""

    manifest = "[\n"

    for post in posts:
        manifest = manifest + manifest_item.format(
            id = post[0],
            title=clean_string(post[1]),
            subtitle=clean_string(post[2]),
            date=post[3],
            private="true" if post[4] else "false",
            hidden="true" if post[5] else "false"
        )

    manifest = manifest[:-2] + "\n]"

    (output_dir / "manifest.json").write_text(manifest, encoding="utf-8")

    print("generated manifest")

    patch_script(manifest, posts_dir)
    
    print("patched script")


def build(source_dir, output_dir, is_dev):
    source_dir = Path(source_dir)
    output_dir = Path(output_dir)
    posts_dir = output_dir

    # complete/published posts
    source_posts = source_dir / "posts"

    # almost complete posts, sent out for testing
    source_hidden = source_dir / "hidden"

    # incomplete posts, only viewable locally
    source_private = source_dir / "private"

    post_template = POST_TEMPLATE_PATH.read_text(encoding="utf-8")
    head = HEAD_PATH.read_text(encoding="utf-8")
    footer = FOOTER_PATH.read_text(encoding="utf-8")
    
    posts = []
    print("converting posts:")

    for file in source_posts.iterdir():
        if file.suffix != ".md" or not file.is_file():
            continue

        posts.append(convert_post(file, posts_dir, post_template, head, footer))

    for file in source_hidden.iterdir():
        if file.suffix != ".md" or not file.is_file():
            continue

        post = convert_post(file, posts_dir, post_template, head, footer, hidden=True)
        if is_dev: posts.append(post)

    if is_dev:
        for file in source_private.iterdir():
            if file.suffix != ".md" or not file.is_file():
                continue

            posts.append(convert_post(file, posts_dir, post_template, head, footer, private=True))

    # generate_manifest(posts, output_dir, posts_dir)
    generate_index(posts, posts_dir, head, footer)


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2], sys.argv[-1]=="dev")

