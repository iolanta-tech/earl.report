# Install the version of Lean that the package in this folder names, build the given targets, and show the version.
install_packages() {
    version=$(sed -n 's/^leanprover\/lean4:v\([0-9][0-9A-Za-z.-]*\)$/\1/p' lean-toolchain)
    if test -z "$version"; then
        echo "The file lean-toolchain does not name a release of Lean." >&2
        exit 2
    fi
    case "$(uname -m)" in
        x86_64) platform=linux ;;
        aarch64) platform=linux_aarch64 ;;
        *) echo "Lean has no release for this processor." >&2; exit 2 ;;
    esac
    curl --silent --show-error --fail --location --retry 3 --output /tmp/lean.tar.zst \
        "https://github.com/leanprover/lean4/releases/download/v$version/lean-$version-$platform.tar.zst"
    python3 /tmp/capture/unpack_lean.py /tmp/lean.tar.zst /tmp/lean
    rm /tmp/lean.tar.zst
    export PATH="/tmp/lean/lean-$version-$platform/bin:$PATH"
    lake build "$@" >&2
    lean --version | sed -E 's/^Lean \(version ([^,]+),.*/Lean \1/'
}
