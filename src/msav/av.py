import argparse
import subprocess
import urllib.parse
import urllib.request
from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path

from mashumaro.mixins.toml import DataClassTOMLMixin

CACHE_DIR = ".cache"
CONCAT_FILE = "concat.txt"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
}


@dataclass
class AV:
    # code is also save directory
    code: str
    # m3u8_url is a media playlist url, not master one
    m3u8_url: str
    # description
    desc: str = ""
    # ignore=True will skip
    ignore: bool = False


@dataclass
class Config(DataClassTOMLMixin):
    savepath: Path = Path(".")
    av: Sequence[AV] = field(default_factory=list)


def cli():
    parser = argparse.ArgumentParser()
    parser.add_argument("av_file", type=Path, help="av.toml")
    args = parser.parse_args()

    config = Config.from_toml(args.av_file.read_text())
    config.savepath.mkdir(parents=True, exist_ok=True)
    cache_path = config.savepath / CACHE_DIR
    cache_path.mkdir(exist_ok=True)

    for av in config.av:
        if av.ignore:
            continue

        code = av.code.lower()
        segs_path = cache_path / code
        segs_path.mkdir(exist_ok=True)
        concat_file_path = segs_path / CONCAT_FILE
        output_file_path = config.savepath / f"{code}.mp4"

        req = urllib.request.Request(av.m3u8_url, headers=HEADERS)
        with urllib.request.urlopen(req) as resp:
            segs = [
                line
                for line in resp.read().decode().strip().splitlines()
                if not line.startswith("#")
            ]

        # seg has 3 forms:
        # 1. seg.ts
        # 2. /path/to/seg
        # 3. https://...
        # use form 1
        seg_urls = []
        for seg in segs:
            cache_file = segs_path / seg
            if cache_file.exists() and not segs_path.joinpath(f"{seg}.aria2").exists():
                continue
            # NOTE: urljoin will replace basename if not end with /
            seg_urls.append(urllib.parse.urljoin(av.m3u8_url, seg))

        # NOTE: relative path to concat file
        concat_file_path.write_text("\n".join(f"file '{seg}'" for seg in segs))

        subprocess.run(
            [
                "aria2c",
                "--max-concurrent-downloads=8",
                f"--dir={segs_path}",
                "--continue=true",
                "--input-file=-",
            ],
            check=True,
            text=True,
            input="\n".join(seg_urls),
        )

        subprocess.run(
            [
                "ffmpeg",
                "-hide_banner",
                "-f",
                "concat",
                "-safe",
                "0",
                "-i",
                concat_file_path,
                "-c",
                "copy",
                output_file_path,
            ],
            check=True,
        )
