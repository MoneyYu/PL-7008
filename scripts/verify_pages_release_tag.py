#!/usr/bin/env python3
"""Fail-closed verification for GitHub Pages release tags."""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Callable


STRICT_SEMVER = re.compile(
    r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$"
)
FULL_SHA = re.compile(r"^[0-9a-f]{40}$")
SAFE_REMOTE_NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
SAFE_BRANCH_NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._/-]*$")


class VerificationError(ValueError):
    """A release ref failed a production publication gate."""


@dataclass(frozen=True)
class ReleaseSelection:
    tag_name: str
    require_trigger_sha_match: bool


@dataclass(frozen=True)
class VerifiedRelease:
    tag_name: str
    tag_commit: str
    tag_object: str
    main_tip: str


@dataclass(frozen=True)
class CommandResult:
    returncode: int
    stdout: str
    stderr: str


def require(condition: bool, message: str) -> None:
    if not condition:
        raise VerificationError(message)


def run_command(
    command: list[str],
    *,
    cwd: Path,
    check: bool = True,
) -> CommandResult:
    try:
        completed = subprocess.run(
            command,
            cwd=cwd,
            check=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    except OSError as error:
        raise VerificationError(f"cannot run {command[0]}: {error}") from error

    result = CommandResult(
        returncode=completed.returncode,
        stdout=completed.stdout,
        stderr=completed.stderr,
    )
    if check and result.returncode != 0:
        detail = result.stderr.strip() or result.stdout.strip() or "no diagnostic output"
        raise VerificationError(
            f"command failed ({command[0]} {' '.join(command[1:])}): {detail}"
        )
    return result


def git_result(repo_dir: Path, *args: str, check: bool = True) -> CommandResult:
    return run_command(["git", *args], cwd=repo_dir, check=check)


def git_output(repo_dir: Path, *args: str) -> str:
    return git_result(repo_dir, *args).stdout.strip()


def validate_remote_and_branch(remote: str, main_branch: str) -> None:
    require(
        SAFE_REMOTE_NAME.fullmatch(remote) is not None,
        f"invalid remote name: {remote!r}",
    )
    require(
        SAFE_BRANCH_NAME.fullmatch(main_branch) is not None
        and not main_branch.startswith("-")
        and "//" not in main_branch
        and ".." not in main_branch
        and not main_branch.endswith(".")
        and not main_branch.endswith("/"),
        f"invalid main branch name: {main_branch!r}",
    )


def validate_semver(tag_name: str) -> str:
    require(
        STRICT_SEMVER.fullmatch(tag_name) is not None,
        "release tag must use strict x.x.x numeric SemVer without leading zeros, "
        f"a v prefix, or a prerelease/build suffix: {tag_name!r}",
    )
    return tag_name


def classify_release(
    *,
    event_name: str,
    ref: str,
    ref_type: str,
    github_sha: str,
    input_tag: str,
    main_branch: str,
) -> ReleaseSelection:
    require(
        FULL_SHA.fullmatch(github_sha) is not None,
        f"GITHUB_SHA must be a lowercase 40-character commit/object SHA, got {github_sha!r}",
    )

    if event_name == "push":
        require(ref_type == "tag", "push release events must target a tag")
        prefix = "refs/tags/"
        require(ref.startswith(prefix), f"tag push ref must start with {prefix!r}")
        tag_name = ref[len(prefix) :]
        return ReleaseSelection(
            tag_name=validate_semver(tag_name),
            require_trigger_sha_match=True,
        )

    if event_name != "workflow_dispatch":
        raise VerificationError(
            f"unsupported release event {event_name!r}; expected push or workflow_dispatch"
        )

    if ref_type == "tag":
        prefix = "refs/tags/"
        require(ref.startswith(prefix), f"tag dispatch ref must start with {prefix!r}")
        ref_tag = ref[len(prefix) :]
        if input_tag:
            require(
                input_tag == ref_tag,
                f"workflow_dispatch tag input {input_tag!r} does not match selected ref tag "
                f"{ref_tag!r}",
            )
        return ReleaseSelection(
            tag_name=validate_semver(ref_tag),
            require_trigger_sha_match=True,
        )

    expected_main_ref = f"refs/heads/{main_branch}"
    require(ref_type == "branch", "workflow_dispatch must target a tag or branch")
    require(
        ref == expected_main_ref,
        f"workflow_dispatch from a branch must target {expected_main_ref!r}, got {ref!r}",
    )
    require(
        bool(input_tag),
        f"workflow_dispatch from {expected_main_ref} requires an existing x.x.x tag input",
    )
    return ReleaseSelection(
        tag_name=validate_semver(input_tag),
        require_trigger_sha_match=False,
    )


def fetch_release_refs(
    repo_dir: Path,
    *,
    remote: str,
    main_branch: str,
    tag_name: str,
) -> None:
    shallow = git_output(repo_dir, "rev-parse", "--is-shallow-repository")
    require(
        shallow == "false",
        "release verification requires a non-shallow repository; use checkout "
        "fetch-depth: 0",
    )
    git_result(
        repo_dir,
        "fetch",
        "--no-tags",
        "--force",
        remote,
        f"+refs/heads/{main_branch}:refs/remotes/{remote}/{main_branch}",
        f"+refs/tags/{tag_name}:refs/verify-tags/{tag_name}",
    )


def resolve_object(
    repo_dir: Path,
    object_expression: str,
    *,
    description: str,
) -> str:
    result = git_result(
        repo_dir,
        "rev-parse",
        "--verify",
        "--quiet",
        object_expression,
        check=False,
    )
    require(
        result.returncode == 0 and result.stdout.strip(),
        f"{description} does not resolve to a Git object: {object_expression}",
    )
    object_sha = result.stdout.strip()
    require(
        FULL_SHA.fullmatch(object_sha) is not None,
        f"{description} did not resolve to a 40-character SHA: {object_sha!r}",
    )
    return object_sha


def mainline_membership_diagnostic(
    repo_dir: Path,
    *,
    tag_commit: str,
    main_tip: str,
    main_branch: str,
    remote: str,
) -> str:
    ancestry = git_result(
        repo_dir,
        "merge-base",
        "--is-ancestor",
        tag_commit,
        main_tip,
        check=False,
    )
    require(
        ancestry.returncode in {0, 1},
        ancestry.stderr.strip() or "cannot determine tag ancestry",
    )
    if ancestry.returncode == 0:
        return (
            f"tag commit {tag_commit} is reachable from {remote}/{main_branch} but is "
            "not on its first-parent mainline"
        )
    return (
        f"tag commit {tag_commit} is not reachable from {remote}/{main_branch}"
    )


def verify_release(
    repo_dir: Path,
    *,
    event_name: str,
    ref: str,
    ref_type: str,
    github_sha: str,
    input_tag: str = "",
    remote: str = "origin",
    main_branch: str = "main",
    expected_commit: str = "",
    expected_tag_object: str = "",
    expected_main_tip: str = "",
    skip_fetch: bool = False,
) -> VerifiedRelease:
    validate_remote_and_branch(remote, main_branch)
    selection = classify_release(
        event_name=event_name,
        ref=ref,
        ref_type=ref_type,
        github_sha=github_sha,
        input_tag=input_tag,
        main_branch=main_branch,
    )
    expected_snapshot = (expected_commit, expected_tag_object, expected_main_tip)
    require(
        not any(expected_snapshot) or all(expected_snapshot),
        "expected_commit, expected_tag_object, and expected_main_tip must be provided "
        "together for deploy-time re-verification",
    )
    for expected_name, expected_value in (
        ("expected commit", expected_commit),
        ("expected tag object", expected_tag_object),
        ("expected main tip", expected_main_tip),
    ):
        if expected_value:
            require(
                FULL_SHA.fullmatch(expected_value) is not None,
                f"{expected_name} must be a lowercase 40-character SHA, got "
                f"{expected_value!r}",
            )

    if not skip_fetch:
        fetch_release_refs(
            repo_dir,
            remote=remote,
            main_branch=main_branch,
            tag_name=selection.tag_name,
        )

    if skip_fetch:
        tag_ref = f"refs/tags/{selection.tag_name}"
    else:
        tag_ref = f"refs/verify-tags/{selection.tag_name}"
    tag_object = resolve_object(
        repo_dir,
        tag_ref,
        description=f"release tag {selection.tag_name!r}",
    )
    tag_commit = resolve_object(
        repo_dir,
        f"{tag_ref}^{{commit}}",
        description=f"release tag {selection.tag_name!r} peeled to a commit",
    )
    require(
        git_output(repo_dir, "cat-file", "-t", tag_commit) == "commit",
        f"release tag {selection.tag_name!r} does not ultimately point to a commit",
    )

    if selection.require_trigger_sha_match:
        if github_sha == tag_commit:
            pass
        else:
            require(
                github_sha == tag_object,
                f"trigger SHA {github_sha} matches neither release tag object {tag_object} "
                f"nor commit {tag_commit}",
            )
            trigger_commit = resolve_object(
                repo_dir,
                f"{github_sha}^{{commit}}",
                description=f"trigger SHA {github_sha}",
            )
            require(
                trigger_commit == tag_commit,
                f"trigger tag object {github_sha} peels to {trigger_commit}, expected "
                f"{tag_commit}",
            )

    if expected_commit:
        require(
            tag_commit == expected_commit,
            f"release tag {selection.tag_name} moved between validation and deployment: "
            f"expected {expected_commit}, found {tag_commit}",
        )
        require(
            tag_object == expected_tag_object,
            f"release tag {selection.tag_name} object moved between validation and "
            f"deployment without changing its commit: expected {expected_tag_object}, "
            f"found {tag_object}",
        )

    main_ref = f"refs/remotes/{remote}/{main_branch}"
    main_tip = resolve_object(
        repo_dir,
        f"{main_ref}^{{commit}}",
        description=f"{remote}/{main_branch}",
    )
    first_parent_commits = set(
        git_output(repo_dir, "rev-list", "--first-parent", main_tip).splitlines()
    )
    if tag_commit not in first_parent_commits:
        raise VerificationError(
            mainline_membership_diagnostic(
                repo_dir,
                tag_commit=tag_commit,
                main_tip=main_tip,
                main_branch=main_branch,
                remote=remote,
            )
        )
    if expected_main_tip:
        require(
            expected_main_tip in first_parent_commits,
            f"main first-parent history no longer contains the validated {remote}/"
            f"{main_branch} tip {expected_main_tip}; refusing deployment after a "
            "branch rewrite",
        )

    return VerifiedRelease(
        tag_name=selection.tag_name,
        tag_commit=tag_commit,
        tag_object=tag_object,
        main_tip=main_tip,
    )


def write_github_outputs(path: Path, release: VerifiedRelease) -> None:
    with path.open("a", encoding="utf-8", newline="\n") as output:
        output.write(f"tag_name={release.tag_name}\n")
        output.write(f"tag_commit={release.tag_commit}\n")
        output.write(f"tag_object={release.tag_object}\n")
        output.write(f"main_tip={release.main_tip}\n")


def git_fixture(repo_dir: Path, *args: str) -> str:
    return git_output(repo_dir, *args)


def write_commit(repo_dir: Path, filename: str, content: str, message: str) -> str:
    target = repo_dir / filename
    target.write_text(content, encoding="utf-8")
    git_fixture(repo_dir, "add", filename)
    git_fixture(repo_dir, "commit", "-m", message)
    return git_fixture(repo_dir, "rev-parse", "HEAD")


def initialize_source_repository(root: Path) -> tuple[Path, dict[str, str]]:
    origin = root / "origin.git"
    source = root / "source"
    git_fixture(root, "init", "--bare", "--initial-branch=main", str(origin))
    git_fixture(root, "init", "--initial-branch=main", str(source))
    for key, value in (
        ("user.name", "PL-7008 Release Verifier Tests"),
        ("user.email", "release-verifier@example.invalid"),
        ("commit.gpgsign", "false"),
        ("tag.gpgsign", "false"),
        ("merge.gpgsign", "false"),
    ):
        git_fixture(source, "config", key, value)
    git_fixture(source, "remote", "add", "origin", str(origin))

    first_main_commit = write_commit(source, "history.txt", "first\n", "Add first")
    git_fixture(source, "tag", "1.0.0", first_main_commit)
    git_fixture(source, "tag", "5.0.0", first_main_commit)
    git_fixture(source, "push", "-u", "origin", "main")
    git_fixture(source, "push", "origin", "refs/tags/1.0.0", "refs/tags/5.0.0")

    second_main_commit = write_commit(source, "history.txt", "first\nsecond\n", "Add second")
    git_fixture(source, "tag", "-a", "1.1.0", "-m", "Release 1.1.0", second_main_commit)
    git_fixture(source, "push", "origin", "main", "refs/tags/1.1.0")

    git_fixture(source, "switch", "-c", "side")
    side_commit = write_commit(source, "side.txt", "side\n", "Add side work")
    git_fixture(source, "tag", "2.0.0", side_commit)
    git_fixture(source, "push", "origin", "refs/tags/2.0.0")
    git_fixture(source, "switch", "main")
    git_fixture(source, "merge", "--no-ff", "-m", "Merge side", "side")
    main_tip = git_fixture(source, "rev-parse", "HEAD")
    git_fixture(source, "push", "origin", "main")

    git_fixture(source, "switch", "-c", "unmerged")
    unmerged_commit = write_commit(source, "unmerged.txt", "unmerged\n", "Add unmerged")
    git_fixture(source, "tag", "3.0.0", unmerged_commit)
    git_fixture(source, "push", "origin", "refs/tags/3.0.0")
    git_fixture(source, "switch", "main")

    tree_object = git_fixture(source, "rev-parse", "HEAD^{tree}")
    git_fixture(source, "tag", "4.0.0", tree_object)
    git_fixture(source, "push", "origin", "refs/tags/4.0.0")

    annotated_tag_object = git_fixture(source, "rev-parse", "refs/tags/1.1.0")
    return origin, {
        "first_main_commit": first_main_commit,
        "second_main_commit": second_main_commit,
        "side_commit": side_commit,
        "unmerged_commit": unmerged_commit,
        "main_tip": main_tip,
        "annotated_tag_object": annotated_tag_object,
        "tree_object": tree_object,
    }


def expect_failure(label: str, action: Callable[[], object]) -> None:
    try:
        action()
    except VerificationError:
        return
    raise VerificationError(f"{label}: expected verification failure, but it passed")


def self_test() -> None:
    for valid in ("0.0.0", "0.0.1", "1.0.0", "2.10.3", "100.200.300"):
        require(validate_semver(valid) == valid, f"valid SemVer rejected: {valid!r}")
    for invalid in (
        "",
        "v1.0.0",
        "1.0",
        "1.2.3.4",
        "01.0.0",
        "1.00.0",
        "1.0.01",
        "1.0.0-rc.1",
        "1.0.0+1",
        " 1.0.0",
        "../1.0.0",
        "refs/tags/1.0.0",
    ):
        expect_failure(f"invalid SemVer {invalid!r}", lambda value=invalid: validate_semver(value))

    base_sha = "a" * 40
    classify_args = {
        "github_sha": base_sha,
        "main_branch": "main",
        "input_tag": "",
    }
    require(
        classify_release(
            event_name="push",
            ref="refs/tags/1.2.3",
            ref_type="tag",
            **classify_args,
        )
        == ReleaseSelection(tag_name="1.2.3", require_trigger_sha_match=True),
        "push tag classification changed",
    )
    expect_failure(
        "push branch",
        lambda: classify_release(
            event_name="push",
            ref="refs/heads/main",
            ref_type="branch",
            **classify_args,
        ),
    )
    expect_failure(
        "pull request event",
        lambda: classify_release(
            event_name="pull_request",
            ref="refs/pull/1/merge",
            ref_type="branch",
            **classify_args,
        ),
    )
    require(
        classify_release(
            event_name="workflow_dispatch",
            ref="refs/tags/1.2.3",
            ref_type="tag",
            **classify_args,
        ).require_trigger_sha_match,
        "tag-ref workflow_dispatch must require trigger SHA matching",
    )
    require(
        classify_release(
            event_name="workflow_dispatch",
            ref="refs/tags/1.2.3",
            ref_type="tag",
            **(classify_args | {"input_tag": "1.2.3"}),
        ).tag_name
        == "1.2.3",
        "matching tag-ref workflow_dispatch input was rejected",
    )
    expect_failure(
        "mismatching tag-ref workflow_dispatch input",
        lambda: classify_release(
            event_name="workflow_dispatch",
            ref="refs/tags/1.2.3",
            ref_type="tag",
            **(classify_args | {"input_tag": "1.2.4"}),
        ),
    )
    require(
        classify_release(
            event_name="workflow_dispatch",
            ref="refs/heads/main",
            ref_type="branch",
            **(classify_args | {"input_tag": "1.2.3"}),
        )
        == ReleaseSelection(tag_name="1.2.3", require_trigger_sha_match=False),
        "main branch workflow_dispatch classification changed",
    )
    expect_failure(
        "main workflow_dispatch missing tag input",
        lambda: classify_release(
            event_name="workflow_dispatch",
            ref="refs/heads/main",
            ref_type="branch",
            **classify_args,
        ),
    )
    expect_failure(
        "feature branch workflow_dispatch",
        lambda: classify_release(
            event_name="workflow_dispatch",
            ref="refs/heads/feature",
            ref_type="branch",
            **(classify_args | {"input_tag": "1.2.3"}),
        ),
    )

    with tempfile.TemporaryDirectory(prefix="pl7008-release-tag-") as temporary:
        root = Path(temporary)
        origin, fixture = initialize_source_repository(root)
        runner = root / "runner"
        git_fixture(root, "clone", str(origin), str(runner))

        common = {
            "repo_dir": runner,
            "remote": "origin",
            "main_branch": "main",
        }
        verified_old_main = verify_release(
            event_name="push",
            ref="refs/tags/1.0.0",
            ref_type="tag",
            github_sha=fixture["first_main_commit"],
            **common,
        )
        require(
            verified_old_main
            == VerifiedRelease(
                "1.0.0",
                fixture["first_main_commit"],
                fixture["first_main_commit"],
                fixture["main_tip"],
            ),
            "lightweight first-parent tag did not resolve to its commit",
        )

        verified_annotated_commit_sha = verify_release(
            event_name="push",
            ref="refs/tags/1.1.0",
            ref_type="tag",
            github_sha=fixture["second_main_commit"],
            **common,
        )
        verified_annotated_object_sha = verify_release(
            event_name="workflow_dispatch",
            ref="refs/tags/1.1.0",
            ref_type="tag",
            github_sha=fixture["annotated_tag_object"],
            **common,
        )
        require(
            verified_annotated_commit_sha.tag_commit
            == verified_annotated_object_sha.tag_commit
            == fixture["second_main_commit"],
            "annotated tag did not peel consistently to its commit",
        )

        verified_manual = verify_release(
            event_name="workflow_dispatch",
            ref="refs/heads/main",
            ref_type="branch",
            github_sha=fixture["main_tip"],
            input_tag="1.0.0",
            **common,
        )
        require(
            verified_manual == verified_old_main,
            "manual main-branch redeploy did not select the requested tag",
        )

        expect_failure(
            "side-branch commit merged as second parent",
            lambda: verify_release(
                event_name="push",
                ref="refs/tags/2.0.0",
                ref_type="tag",
                github_sha=fixture["side_commit"],
                **common,
            ),
        )
        expect_failure(
            "unmerged branch tag",
            lambda: verify_release(
                event_name="push",
                ref="refs/tags/3.0.0",
                ref_type="tag",
                github_sha=fixture["unmerged_commit"],
                **common,
            ),
        )
        expect_failure(
            "tag pointing to tree",
            lambda: verify_release(
                event_name="push",
                ref="refs/tags/4.0.0",
                ref_type="tag",
                github_sha=fixture["tree_object"],
                **common,
            ),
        )
        expect_failure(
            "trigger SHA mismatch",
            lambda: verify_release(
                event_name="push",
                ref="refs/tags/1.0.0",
                ref_type="tag",
                github_sha="0" * 40,
                **common,
            ),
        )

        git_fixture(runner, "tag", "6.0.0", fixture["first_main_commit"])
        expect_failure(
            "locally present but remotely missing tag",
            lambda: verify_release(
                event_name="push",
                ref="refs/tags/6.0.0",
                ref_type="tag",
                github_sha=fixture["first_main_commit"],
                **common,
            ),
        )

        source = root / "source"
        git_fixture(source, "tag", "--force", "5.0.0", fixture["second_main_commit"])
        git_fixture(
            source,
            "push",
            "--force",
            "origin",
            "refs/tags/5.0.0",
        )
        expect_failure(
            "tag moved after validation",
            lambda: verify_release(
                event_name="workflow_dispatch",
                ref="refs/heads/main",
                ref_type="branch",
                github_sha=fixture["main_tip"],
                input_tag="5.0.0",
                expected_commit=fixture["first_main_commit"],
                expected_tag_object=fixture["first_main_commit"],
                expected_main_tip=fixture["main_tip"],
                **common,
            ),
        )
        initial_snapshot = verify_release(
            event_name="workflow_dispatch",
            ref="refs/heads/main",
            ref_type="branch",
            github_sha=fixture["main_tip"],
            input_tag="1.0.0",
            **common,
        )
        expect_failure(
            "partial deploy snapshot",
            lambda: verify_release(
                event_name="workflow_dispatch",
                ref="refs/heads/main",
                ref_type="branch",
                github_sha=fixture["main_tip"],
                input_tag="1.0.0",
                expected_commit=initial_snapshot.tag_commit,
                **common,
            ),
        )
        advanced_main_tip = write_commit(
            source,
            "history.txt",
            "first\nsecond\nadvanced\n",
            "Advance main normally",
        )
        git_fixture(source, "push", "origin", "main")
        verified_after_advance = verify_release(
            event_name="workflow_dispatch",
            ref="refs/heads/main",
            ref_type="branch",
            github_sha=advanced_main_tip,
            input_tag="1.0.0",
            expected_commit=initial_snapshot.tag_commit,
            expected_tag_object=initial_snapshot.tag_object,
            expected_main_tip=initial_snapshot.main_tip,
            **common,
        )
        require(
            verified_after_advance.main_tip == advanced_main_tip,
            "normal main advance did not preserve the validated first-parent snapshot",
        )
        git_fixture(source, "switch", "-c", "replacement-main", fixture["first_main_commit"])
        replacement_main_tip = write_commit(
            source,
            "replacement.txt",
            "replacement\n",
            "Replace main history",
        )
        git_fixture(
            source,
            "push",
            "--force",
            "origin",
            "refs/heads/replacement-main:refs/heads/main",
        )
        expect_failure(
            "main rewrite retaining release commit",
            lambda: verify_release(
                event_name="workflow_dispatch",
                ref="refs/heads/main",
                ref_type="branch",
                github_sha=replacement_main_tip,
                input_tag="1.0.0",
                expected_commit=verified_after_advance.tag_commit,
                expected_tag_object=verified_after_advance.tag_object,
                expected_main_tip=verified_after_advance.main_tip,
                **common,
            ),
        )
        git_fixture(
            source,
            "tag",
            "--force",
            "-a",
            "1.0.0",
            "-m",
            "Recreate 1.0.0 annotation",
            fixture["first_main_commit"],
        )
        git_fixture(
            source,
            "push",
            "--force",
            "origin",
            "refs/tags/1.0.0",
        )
        expect_failure(
            "tag object changed without changing commit",
            lambda: verify_release(
                event_name="workflow_dispatch",
                ref="refs/heads/main",
                ref_type="branch",
                github_sha=replacement_main_tip,
                input_tag="1.0.0",
                expected_commit=initial_snapshot.tag_commit,
                expected_tag_object=initial_snapshot.tag_object,
                expected_main_tip=replacement_main_tip,
                **common,
            ),
        )

        output_file = root / "github-output.txt"
        write_github_outputs(output_file, verified_old_main)
        require(
            output_file.read_text(encoding="utf-8")
            == (
                "tag_name=1.0.0\n"
                f"tag_commit={fixture['first_main_commit']}\n"
                f"tag_object={fixture['first_main_commit']}\n"
                f"main_tip={fixture['main_tip']}\n"
            ),
            "GitHub output keys changed",
        )

        shallow = root / "shallow"
        git_fixture(
            root,
            "clone",
            "--depth",
            "1",
            "--no-single-branch",
            origin.as_uri(),
            str(shallow),
        )
        expect_failure(
            "shallow repository",
            lambda: verify_release(
                repo_dir=shallow,
                event_name="push",
                ref="refs/tags/1.0.0",
                ref_type="tag",
                github_sha=fixture["first_main_commit"],
                remote="origin",
                main_branch="main",
            ),
        )

    print("PASS: release tag verifier self-tests")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-dir", type=Path, default=Path("."))
    parser.add_argument("--remote", default="origin")
    parser.add_argument("--main-branch", default="main")
    parser.add_argument("--event-name", default="")
    parser.add_argument("--ref", default="")
    parser.add_argument("--ref-type", default="")
    parser.add_argument("--github-sha", default="")
    parser.add_argument("--input-tag", default="")
    parser.add_argument("--expected-commit", default="")
    parser.add_argument("--expected-tag-object", default="")
    parser.add_argument("--expected-main-tip", default="")
    parser.add_argument("--skip-fetch", action="store_true")
    parser.add_argument("--github-output", type=Path)
    parser.add_argument("--self-test", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        if args.self_test:
            self_test()
            return 0

        verified = verify_release(
            args.repo_dir,
            event_name=args.event_name,
            ref=args.ref,
            ref_type=args.ref_type,
            github_sha=args.github_sha,
            input_tag=args.input_tag,
            remote=args.remote,
            main_branch=args.main_branch,
            expected_commit=args.expected_commit,
            expected_tag_object=args.expected_tag_object,
            expected_main_tip=args.expected_main_tip,
            skip_fetch=args.skip_fetch,
        )
        if args.github_output is not None:
            write_github_outputs(args.github_output, verified)
        print(
            f"PASS: verified release tag {verified.tag_name} -> "
            f"{verified.tag_commit} on {args.remote}/{args.main_branch} first-parent history",
            flush=True,
        )
        return 0
    except (OSError, UnicodeError, VerificationError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
