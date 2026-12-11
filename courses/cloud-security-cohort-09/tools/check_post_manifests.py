#!/usr/bin/env python3
"""Fail if a lab manifest drifted from the YAML fence it was copied from in a week's post.md.

Run from the repository root:  python3 courses/cloud-security-cohort-09/tools/check_post_manifests.py
Each entry: (post, yaml fence index in that post, manifest path). Exit 1 on any mismatch.
"""
import pathlib
import re
import sys

C = pathlib.Path("courses/cloud-security-cohort-09")
LAB6 = pathlib.Path("EKS/k8s/container-security-lab/manifests")
MAP = [
    (C / "week-06/post.md", 0, LAB6 / "hello-pod.yaml"),
    (C / "week-06/post.md", 1, LAB6 / "hello-deploy.yaml"),
    (C / "week-06/post.md", 3, LAB6 / "settlement-namespace.yaml"),
    (C / "week-06/post.md", 4, LAB6 / "quarantine-deny-all.yaml"),
]
FENCE = re.compile(r"^```yaml\n(.*?)^```$", re.S | re.M)

bad = 0
for post, idx, manifest in MAP:
    fences = FENCE.findall(post.read_text(encoding="utf-8"))
    if idx >= len(fences):
        print(f"FAIL {post}: yaml fence #{idx} missing (for {manifest})")
        bad += 1
    elif manifest.read_text(encoding="utf-8") != fences[idx]:
        print(f"FAIL {manifest} differs from {post} yaml fence #{idx}")
        bad += 1
    else:
        print(f"ok   {manifest} == {post} #{idx}")
sys.exit(1 if bad else 0)
