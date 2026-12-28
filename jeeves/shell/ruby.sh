# Without a lock file, select the packages that existed at the time of the tested commit. Show the version of Ruby.
# A Gemfile can name branches of other repositories: each of them gets its last commit before that time.
install_packages() {
    export GEM_HOME=/tmp/bundle BUNDLE_APP_CONFIG=/tmp/bundle BUNDLE_PATH=/tmp/bundle BUNDLE_COOLDOWN=1
    pin_gemfile
    ruby /tmp/pin.rb >&2
    bundle install --quiet --jobs=4 --retry=3 >&2
    if test "$(grep --count '^GIT$' Gemfile.lock)" -ne "$(grep --count '^  ref: ' Gemfile.lock)"; then
        echo "The Gemfile names a repository in a form that this command cannot fix to a commit." >&2
        exit 2
    fi
    ruby -e 'puts "Ruby #{RUBY_VERSION}"'
}

pin_gemfile() {
cat > /tmp/pin.rb <<'PIN'
date = ENV.fetch("COMMIT_DATE")
gemfile = File.read("Gemfile").gsub(/git:\s*["']([^"']+)["'],\s*branch:\s*["']([^"']+)["']/) do
  address, branch = $1, $2
  folder = "/tmp/history/#{address.gsub(/\W/, "-")}"
  system("git", "clone", "--quiet", "--bare", "--filter=tree:0", "--single-branch", "--branch", branch, address, folder, exception: true)
  commit = IO.popen(["git", "-C", folder, "rev-list", "-1", "--first-parent", "--before=#{date}", branch], &:read).strip
  abort "#{address} has no commit before #{date}." if commit.empty?
  "git: #{address.dump}, ref: #{commit.dump}"
end
# With a cooldown of one day, Bundler leaves out the gems of the last day before `cooldown_now`.
File.write("Gemfile", <<~DATE + gemfile)
  require "time"
  Bundler::Resolver.instance_method(:cooldown_now) # Stop if a newer Bundler has no such method.
  Bundler::Resolver.prepend(Module.new { def cooldown_now = Time.iso8601(#{date.dump}) + 86_400 })
DATE
PIN
}
