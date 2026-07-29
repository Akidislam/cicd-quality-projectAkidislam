package docker.tag

# Policy: Disallow the "latest" Docker image tag (and untagged images).
#
# Rationale: "latest" is a moving target - the same tag can point to a
# different image tomorrow, which breaks reproducible builds and makes
# rollbacks unreliable. Every image reference must be pinned to an explicit
# version tag (or a digest).
#
# Input shape expected (see .github/workflows/ci.yml "policy-check" job):
# {
#   "image": "python:3.12.3-slim"
# }

import rego.v1

deny contains msg if {
    endswith(input.image, ":latest")
    msg := sprintf("Image '%s' uses the ':latest' tag, which is not allowed. Pin to a specific version.", [input.image])
}

deny contains msg if {
    not contains(input.image, ":")
    msg := sprintf("Image '%s' has no tag specified, which implicitly resolves to ':latest'. Pin to a specific version.", [input.image])
}
