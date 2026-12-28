# The first steps in each container. The file of the language and the commands of the implementation follow.
set -eu
tar --extract --no-same-owner --directory=/tmp
mkdir /tmp/capture
printf "%s" "$CAPTURE" > "/tmp/capture/$CAPTURE_NAME"
export RESULTS=/tmp/results.json
cd /tmp/implementation

# Some test programs find a suite by the name of its folder, and do not start without all of their suites.
# Put the tested suite in place, and empty manifests for the others:
# link_suite FOLDER "SUITE …" "MANIFEST …"
link_suite() {
    case " $2 " in
        *" $SPECIFICATION "*) ;;
        *) echo "The folder of the specification must have one of these names: $2" >&2; exit 2 ;;
    esac
    for suite in $2; do
        mkdir -p "$1/$suite/tests"
        for manifest in $3; do
            echo '{"@type": "mf:Manifest", "name": "Not in this run", "sequence": []}' > "$1/$suite/tests/$manifest"
        done
    done
    rm -r "${1:?}/$SPECIFICATION"
    ln -s /tmp/specification "$1/$SPECIFICATION"
}
