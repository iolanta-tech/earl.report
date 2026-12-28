# Build the package in this folder, with the given options of Cargo, and show the version of Rust. The packages that it
# needs are the ones that existed at the time of the tested commit.
install_packages() {
    export CARGO_HOME=/tmp/cargo CARGO_PROFILE_DEV_DEBUG=0 CARGO_INCREMENTAL=0
    # `--publish-time` is not stable yet: https://github.com/rust-lang/cargo/issues/16271
    RUSTC_BOOTSTRAP=1 cargo generate-lockfile --quiet -Z unstable-options \
        --publish-time "$(date --utc --date="$COMMIT_DATE" +%Y-%m-%dT%H:%M:%SZ)" "$@" >&2
    cargo build --quiet --locked "$@" >&2
    rustc --version | sed -E 's/^rustc ([^ ]+).*/Rust \1/'
}
