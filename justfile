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

build-release: setup
    python3 ./build/build.py

[default]
build-dev: setup
    python3 ./build/build.py --dev

build: get-posts build-release

publish:
    gh workflow run Publish

serve:
    python3 -m http.server

oneshot path:
    python3 ./build/build.py --oneshot {{path}}

reset-assets:
    cd assets && git stash

alias upd := get-posts
alias dev := build-dev
alias front := build-release
alias reset := reset-assets

