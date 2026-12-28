# The last step in each container: only complete results leave it.
if ! test -f "$RESULTS"; then
    echo "The test program wrote no results." >&2
    exit 2
fi
cat "$RESULTS"
