# Without a lock file, select the packages that existed at the time of the tested commit. Show the version of Node.js.
install_packages() {
    npm install --before="$COMMIT_DATE" --ignore-scripts --no-audit --no-fund --loglevel=error >&2
    # shellcheck disable=SC2016 # JavaScript replaces this expression.
    node --print '`Node.js ${process.versions.node}`'
}
