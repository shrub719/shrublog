import sys, markdown, random
from pathlib import Path

SRC_PATH = Path("./src")
OUTPUT_PATH = Path("./shrublog")

POST_TEMPLATE_PATH  = Path("./build/post_template.html")
ERR_TEMPLATE_PATH = Path("./build/404_template.html")   # note: doesn't work on neocities
# i should make a notfound page for .github.io
# remember to copy it to 404.html AND not_found.html
INDEX_TEMPLATE_PATH = Path("./build/index_template.html")
INDEX_ITEM_PATH = Path("./build/index_item.html")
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


def id_to_colour(id):
    rgb = [60, 179, 113]
    rng = 50

    random.seed(id)
    for i in range(0, 3):
        rgb[i] = rgb[i] + random.randint(0, 2*rng) - rng

    h = "#" + hex(1 << 24 | rgb[0] << 16 | rgb[1] << 8 | rgb[2])[3:]

    return f""" style="color: {h}\""""


def generate_post(file, private=False, hidden=False):
    head = HEAD_PATH.read_text(encoding="utf-8")
    footer = FOOTER_PATH.read_text(encoding="utf-8")
    post_template = POST_TEMPLATE_PATH.read_text(encoding="utf-8")

    lines = file.read_text(encoding="utf-8").splitlines(keepends=True)
    
    id = file.stem
    if private or hidden: id = id + ".wip"
        
    fav = False

    title = lines[0].rstrip("\n").lstrip("#").strip()
    if title[0] == "🌱":
        title = title[1:]
        fav = True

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
        title=title, 
        subtitle=subtitle, 
        date=date,
        body=body_html,
        head=head,
        footer=footer
    )

    post_dir = OUTPUT_PATH / id
    post_dir.mkdir(parents=True, exist_ok=True)

    (post_dir / "index.html").write_text(html, encoding="utf-8")
    
    print("    " + pre + id)

    return id, title, subtitle, date, private, hidden, fav


def generate_404():
    head = HEAD_PATH.read_text(encoding="utf-8")
    footer = FOOTER_PATH.read_text(encoding="utf-8")

    err = ERR_TEMPLATE_PATH.read_text(encoding="utf-8")
    html = err.format(
        head=head,
        footer=footer
    )

    (OUTPUT_PATH / "404.html").write_text(html, encoding="utf-8")

    print("generated 404")


def generate_index(posts):
    index = INDEX_TEMPLATE_PATH.read_text(encoding="utf-8")
    index_item = INDEX_ITEM_PATH.read_text(encoding="utf-8")
    head = HEAD_PATH.read_text(encoding="utf-8")
    footer = FOOTER_PATH.read_text(encoding="utf-8")
    
    posts.sort(reverse=True, key=lambda x: x[3])    # TODO?

    post_list = ""

    for post in posts:
        post_list = post_list + index_item.format(
            id = post[0],
            title = post[1],
            subtitle = post[2],
            date = post[3],
            private = " private-post" if post[4] else "",
            hidden = " hidden-post" if post[5] else "",
            fav = " fav-post" if post[6] else "",
            style = id_to_colour(post[0]) if not (post[4] or post[5]) else ""
        )

    post_list = post_list[:-2]

    html = index.format(
        posts=post_list,
        head=head,
        footer=footer
    )

    (OUTPUT_PATH / "index.html").write_text(html, encoding="utf-8")

    print("generated index")


def generate_posts(is_dev):
    # complete/published posts
    source_posts = SRC_PATH / "posts"
    # almost complete posts, sent out for testing
    source_hidden = SRC_PATH / "hidden"
    # incomplete posts, only viewable locally
    source_private = SRC_PATH / "private"

    posts = []
    print("generating posts:")

    for file in source_posts.iterdir():
        if file.suffix != ".md" or not file.is_file():
            continue

        posts.append(generate_post(file))

    for file in source_hidden.iterdir():
        if file.suffix != ".md" or not file.is_file():
            continue

        post = generate_post(file, hidden=True)
        if is_dev: posts.append(post)

    if is_dev:
        for file in source_private.iterdir():
            if file.suffix != ".md" or not file.is_file():
                continue

            posts.append(generate_post(file, private=True))

    return posts


def build(is_dev):
    head = HEAD_PATH.read_text(encoding="utf-8")
    footer = FOOTER_PATH.read_text(encoding="utf-8")

    posts = generate_posts(is_dev)
    generate_index(posts)
    generate_404()


def main():
    if "--oneshot" in sys.argv:
        if len(sys.argv) <= 2:
            print("error: missing file to oneshot")
            return

        path = sys.argv[2]
        file = Path(path)

        if not file.exists() or file.is_dir():
            print("error: file does not exist")
            return

        private = file.parent == SRC_PATH / "private"
        hidden = file.parent == SRC_PATH / "hidden"

        print("generating post:")
        generate_post(file, private=private, hidden=hidden)
    else:
        build("--dev" in sys.argv)


if __name__ == "__main__":
    main()

