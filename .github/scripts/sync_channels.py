#!/usr/bin/env python3
"""校验两条发布渠道，并为每次 Pages 部署准备完整站点。"""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory


# 仅启用已经上传并按 SHA-256 核对过的稳定版镜像。
STABLE_GITEE_MIRRORS = {
    "v1.2.2": "7b23e244ef5078cba6d49e53221f3d04d13646e2060f1de125bd3aeb02d67094",
}


def gh(*args):
    return subprocess.check_output(
        ["gh", *args, "--repo", os.environ["GITHUB_REPOSITORY"]], text=True, encoding="utf-8"
    )


def stage(channel, release, directory):
    tag = release["tagName"]
    release_dir = directory / channel
    release_dir.mkdir()
    gh("release", "download", tag, "--pattern", "update-manifest.json",
       "--pattern", "ZhiJi-v*-original-signed.apk", "--pattern", "SHA256SUMS-*.txt",
       "--dir", str(release_dir))
    manifest_file = release_dir / "update-manifest.json"
    manifest = json.loads(manifest_file.read_text(encoding="utf-8"))
    version = manifest["version_name"]
    code = manifest["version_code"]
    sha = manifest["sha256"]
    if (not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+[-A-Za-z0-9.]*", version)
            or tag != f"v{version}" or manifest.get("schema_version") != 1
            or manifest.get("channel") != channel or type(code) is not int or code <= 0
            or not re.fullmatch(r"[0-9a-f]{64}", sha)):
        raise ValueError(f"{tag} 的渠道或版本清单无效")

    current = Path("updates") / f"{channel}.json"
    if current.exists() and code < json.loads(current.read_text(encoding="utf-8"))["version_code"]:
        raise ValueError(f"{tag} 的版本号低于渠道当前版本")

    apk_name = f"ZhiJi-{tag}-original-signed.apk"
    apk = release_dir / apk_name
    asset_checksums = list(release_dir.glob("SHA256SUMS-*.txt"))
    checksum = f"{sha}  {apk_name}"
    if (len(list(release_dir.glob("ZhiJi-v*-original-signed.apk"))) != 1
            or len(asset_checksums) != 1
            or asset_checksums[0].name != f"SHA256SUMS-{version}.txt"
            or asset_checksums[0].read_text(encoding="utf-8").split() != [sha, apk_name]):
        raise ValueError(f"{tag} 的发布资产无效")
    with apk.open("rb") as source:
        if hashlib.file_digest(source, "sha256").hexdigest() != sha:
            raise ValueError(f"{tag} 的 APK 校验值不匹配")

    dl = Path("docs/dl")
    apk_name_on_pages = "latest.apk" if channel == "stable" else "latest-test.apk"
    checksum_prefix = "SHA256SUMS-" if channel == "stable" else "SHA256SUMS-test-"
    for old in dl.glob(f"{checksum_prefix}*.txt"):
        if channel == "test" or not old.name.startswith("SHA256SUMS-test-"):
            old.unlink()
    shutil.copyfile(apk, dl / apk_name_on_pages)
    (dl / f"{checksum_prefix}{version}.txt").write_text(checksum + "\n", encoding="utf-8")
    if channel == "stable" and STABLE_GITEE_MIRRORS.get(tag) == sha:
        manifest["apk_url"] = (
            f"https://gitee.com/youyoudezhuzhu/zhiji-release/releases/download/{tag}/{apk_name}"
        )
        current.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    else:
        shutil.copyfile(manifest_file, current)
    shutil.copyfile(current, dl / current.name)
    if channel == "stable":
        subprocess.run([sys.executable, ".github/scripts/render_index.py", str(current),
                        str(apk.stat().st_size), "docs/downloads/index.html"], check=True)
    print(f"{channel}: {tag} ({code})")


def main():
    releases = json.loads(gh("release", "list", "--exclude-drafts", "--limit", "100",
                             "--json", "tagName,isLatest,isPrerelease,publishedAt"))
    stable = next((release for release in releases if release["isLatest"] and not release["isPrerelease"]), None)
    test = max((release for release in releases if release["isPrerelease"]),
               key=lambda release: release["publishedAt"], default=None)
    target_tag = os.environ.get("INPUT_TAG")
    if target_tag:
        target = next((release for release in releases if release["tagName"] == target_tag), None)
        if target is None:
            raise ValueError(f"没有已发布的 {target_tag}")
        if target["isPrerelease"]:
            test = target
        else:
            stable = target
    if stable is None:
        raise ValueError("没有已发布的稳定版")

    with TemporaryDirectory() as temp:
        directory = Path(temp)
        stage("stable", stable, directory)
        if test is not None:
            stage("test", test, directory)
        else:
            for path in [Path("updates/test.json"), *Path("docs/dl").glob("SHA256SUMS-test-*.txt"),
                         Path("docs/dl/test.json"), Path("docs/dl/latest-test.apk")]:
                path.unlink(missing_ok=True)

    event_tag = os.environ.get("EVENT_TAG")
    published = next((release for release in (stable, test) if release and release["tagName"] == event_tag), None)
    if published:
        older_tags = [release["tagName"] for release in releases
                      if release["isPrerelease"] == published["isPrerelease"]
                      and release["publishedAt"] < published["publishedAt"]]
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
            output.write(f"older_tags={json.dumps(older_tags)}\n")


if __name__ == "__main__":
    main()
