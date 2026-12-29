#!/bin/zsh
# Makes a release of what is on `main` at GitHub.
#   tools/release.sh              looks whether main is ready, asks, and pushes the tag of its version
#   tools/release.sh --rehearse   GitHub tests and packs main, and publishes nothing
# The tag starts .github/workflows/release.yml, which does the rest.
cd "${0:A:h}/.."
stop() { print -u2 "release: $1"; exit 1 }

if [[ $1 == --rehearse ]]; then
    gh workflow run release.yml --ref main || stop "GitHub did not start the rehearsal"
    print "The rehearsal has started. See it with: gh run list --workflow release.yml"
    exit 0
fi
[[ $# == 0 ]] || stop "it takes no words but --rehearse"

git fetch --quiet --tags origin main || stop "GitHub did not answer"
commit=$(git rev-parse origin/main)
at_main() { git show origin/main:$1 }
version=$(at_main package.blood | sed -n 's/.*version: "\(.*\)".*/\1/p' | head -1)
[[ $version =~ '^[0-9]+\.[0-9]+\.[0-9]+$' ]] || stop "package.blood on main names no version"
at_main window/package.blood | grep -qF "version: \"$version\"" || stop "window/package.blood on main is not $version"
at_main shell/main.blood | grep -qF "edit $version" || stop "edit --version on main does not say $version"
[[ -z $(git ls-remote --tags origin refs/tags/v$version) ]] || stop "v$version exists already. Set a new version first"

state=$(gh run list --workflow ci.yml --branch main --commit $commit --limit 1 --json conclusion --jq '.[0].conclusion')
[[ $state == success ]] || stop "the checks of main have not passed: ${state:-no result}"

print "Version $version, commit ${commit[1,7]}: $(git log -1 --format=%s $commit)"
print "This publishes it for everyone. Type $version to go on:"
read -r typed
[[ $typed == $version ]] || stop "nothing was published"
git tag -a v$version -m "edit $version" $commit && git push --quiet origin refs/tags/v$version || stop "the tag did not reach GitHub"
print "v$version is on GitHub. See the release with: gh run list --workflow release.yml"
