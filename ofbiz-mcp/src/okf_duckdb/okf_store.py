"""okf_store.py — flat-file source adapters."""
from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path
import os


@dataclass(frozen=True)
class Entry:
    rel_path: str
    etag: str
    size: int


class Storage(ABC):
    @abstractmethod
    def scan(self) -> dict[str, Entry]: ...
    @abstractmethod
    def read(self, rel_path: str) -> bytes: ...


class LocalStorage(Storage):
    def __init__(self, root: str | Path):
        print(Path(root).resolve())
        self.root = Path(root).resolve()

    def scan(self) -> dict[str, Entry]:
        out = {}
        for p in self.root.rglob("*.md"):           
            if p.is_file(): 
                print(p)               
                st = p.stat()
                rel = p.relative_to(self.root).as_posix()
                out[rel] = Entry(rel, f"{st.st_mtime_ns}:{st.st_size}", st.st_size)
        return out

    def read(self, rel_path: str) -> bytes:
        return (self.root / rel_path).read_bytes()


class S3Storage(Storage):
    def __init__(self, bucket: str, prefix: str = "", region: str | None = None):
        import boto3
        self.client = boto3.client("s3", region_name=region)
        self.bucket = bucket
        self.prefix = (prefix.rstrip("/") + "/") if prefix else ""

    def scan(self) -> dict[str, Entry]:
        out = {}
        paginator = self.client.get_paginator("list_objects_v2")
        for page in paginator.paginate(Bucket=self.bucket, Prefix=self.prefix):
            for obj in page.get("Contents", []):
                key = obj["Key"]
                if not key.endswith(".md"):
                    continue
                rel = key[len(self.prefix):] if self.prefix else key
                out[rel] = Entry(rel, obj["ETag"].strip('"'), obj["Size"])
        return out

    def read(self, rel_path: str) -> bytes:
        key = self.prefix + rel_path
        return self.client.get_object(Bucket=self.bucket, Key=key)["Body"].read()


def build_storage_from_env() -> Storage:
    kind = os.getenv("OKF_SOURCE", "local").lower()
    if kind == "local":
        return LocalStorage(os.getenv("OKF_ROOT", "./okf"))
    if kind == "s3":
        return S3Storage(
            bucket=os.environ["OKF_S3_BUCKET"],
            prefix=os.getenv("OKF_S3_PREFIX", ""),
            region=os.getenv("AWS_REGION"),
        )

    raise ValueError(f"unsupported OKF_SOURCE={kind!r}")