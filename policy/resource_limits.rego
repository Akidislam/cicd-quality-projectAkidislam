package kubernetes.resources

# Bonus policy: Require CPU/memory resource limits on every container in a
# Kubernetes Deployment. Missing limits lets a single misbehaving pod starve
# an entire node of resources.
#
# Test with:
#   opa eval --input policy/k8s-deployment-example.yaml --data policy/resource_limits.rego \
#     "data.kubernetes.resources.deny" --format pretty

import rego.v1

deny contains msg if {
    container := input.spec.template.spec.containers[_]
    not container.resources.limits.cpu
    msg := sprintf("Container '%s' is missing a CPU resource limit.", [container.name])
}

deny contains msg if {
    container := input.spec.template.spec.containers[_]
    not container.resources.limits.memory
    msg := sprintf("Container '%s' is missing a memory resource limit.", [container.name])
}
