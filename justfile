src := "https://github.com/shrub719/sb-src"

clean:
    -rm -r shrublog

get-posts:
    if [ ! -d "src" ]; then \
      git clone {{src}} src; \
    fi
    cd src && git pull

setup: clean
    mkdir -p shrublog/assets
    cp -r build/site/** shrublog/
    cp -r src/assets/** shrublog/assets/

front: setup
    python3 ./build/build.py

build: get-posts front

publish:
    gh workflow run Publish

serve:
    python3 -m http.server

[default]
dev: setup
    python3 ./build/build.py --dev

oneshot path:
    python3 ./build/build.py --oneshot {{path}}

alias upd := get-posts

