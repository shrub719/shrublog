import sys, markdown, random
from pathlib import Path

INDEX_TEMPLATE_PATH = Path("./build/index_template.html")
ERR_TEMPLATE_PATH = Path("./build/404_template.html")   # note: doesn't work on neocities
# i should make a notfound page for .github.io
# remember to copy it to 404.html AND not_found.html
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


def generate_post(file, posts_dir, post_template, head, footer, private=False, hidden=False):
    lines = file.read_text(encoding="utf-8").splitlines(keepends=True)
    
    id = file.stem
    if private or hidden: id = id + ".wip"
        
    title = lines[0].rstrip("\n").lstrip("#").strip()
    pre = "[private] " if private else "[hidden] " if hidden else ""
    title = pre + title

    subtitle = lines[1].rstrip("\n")
    date = lines[2].rstrip("\n")

    body_md = ("".join(lines[3:])
        .replace("\\", "&#92;")
        .replace("&#92;*", "\\*")
        .replace("&#92;<", "&lt;")
    )
    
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


def id_colour(id):
    rgb = [60, 179, 113]
    rng = 50

    random.seed(id)
    for i in range(0, 3):
        rgb[i] = rgb[i] + random.randint(0, 2*rng) - rng

    h = "#" + hex(1 << 24 | rgb[0] << 16 | rgb[1] << 8 | rgb[2])[3:]

    return f""" style="color: {h}\""""


def generate_404(posts_dir, head, footer):
    err = ERR_TEMPLATE_PATH.read_text(encoding="utf-8")
    html = err.format(
        head=head,
        footer=footer
    )

    (posts_dir / "404.html").write_text(html, encoding="utf-8")

    print("generated 404")


def generate_index(posts, posts_dir, head, footer):
    index = INDEX_TEMPLATE_PATH.read_text(encoding="utf-8")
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

    html = index.format(
        posts=post_list,
        head=head,
        footer=footer
    )

    (posts_dir / "index.html").write_text(html, encoding="utf-8")

    print("generated index")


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
    print("generating posts:")

    for file in source_posts.iterdir():
        if file.suffix != ".md" or not file.is_file():
            continue

        posts.append(generate_post(file, posts_dir, post_template, head, footer))

    for file in source_hidden.iterdir():
        if file.suffix != ".md" or not file.is_file():
            continue

        post = generate_post(file, posts_dir, post_template, head, footer, hidden=True)
        if is_dev: posts.append(post)

    if is_dev:
        for file in source_private.iterdir():
            if file.suffix != ".md" or not file.is_file():
                continue

            posts.append(generate_post(file, posts_dir, post_template, head, footer, private=True))

    generate_index(posts, posts_dir, head, footer)
    generate_404(posts_dir, head, footer)


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2], sys.argv[-1]=="--dev")

