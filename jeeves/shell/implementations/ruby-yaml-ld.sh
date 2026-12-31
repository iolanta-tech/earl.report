# The test harness finds the suite in this folder next to its own repository.
ln -s /tmp/specification /tmp/w3c-yaml-ld
export BUNDLE_WITHOUT=debug GEM_HOME=/tmp/bundle
# `install_packages` needs a newer Bundler than the one that comes with this Ruby.
gem install bundler --version 4.0.20 --no-document >&2
install_packages
run_harness
