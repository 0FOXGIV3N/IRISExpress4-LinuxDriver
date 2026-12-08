#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Practical M13.3 physical-button-to-scan controller.

The controller holds a SANE handle only while polling the existing `message`
option. After a button event it closes that handle, acquires validated PPM
through the packaged scanimage launcher, converts and validates the configured
local format, atomically publishes without replacement, and returns to
monitoring.
"""

import argparse
import binascii
import configparser
import ctypes
import ctypes.util
import datetime as dt
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from typing import Callable, Optional
import zlib

SANE_STATUS_GOOD = 0
SANE_STATUS_DEVICE_BUSY = 3
SANE_ACTION_GET_VALUE = 0
SANE_CAP_INACTIVE = 1 << 5
SANE_TYPE_STRING = 3


class ScannerUnavailable(RuntimeError):
    """Scanner is absent or temporarily owned; retry after releasing SANE."""


class SaneDevice(ctypes.Structure):
    _fields_ = [
        ("name", ctypes.c_char_p),
        ("vendor", ctypes.c_char_p),
        ("model", ctypes.c_char_p),
        ("type", ctypes.c_char_p),
    ]


class SaneRange(ctypes.Structure):
    _fields_ = [("min", ctypes.c_int32), ("max", ctypes.c_int32), ("quant", ctypes.c_int32)]


class SaneConstraint(ctypes.Union):
    _fields_ = [
        ("string_list", ctypes.POINTER(ctypes.c_char_p)),
        ("word_list", ctypes.POINTER(ctypes.c_int32)),
        ("range", ctypes.POINTER(SaneRange)),
    ]


class SaneOptionDescriptor(ctypes.Structure):
    _fields_ = [
        ("name", ctypes.c_char_p),
        ("title", ctypes.c_char_p),
        ("desc", ctypes.c_char_p),
        ("type", ctypes.c_int),
        ("unit", ctypes.c_int),
        ("size", ctypes.c_int),
        ("cap", ctypes.c_int),
        ("constraint_type", ctypes.c_int),
        ("constraint", SaneConstraint),
    ]


def text(value: Optional[bytes]) -> str:
    return value.decode("utf-8", "replace") if value else ""


def emit(state: str, **fields: object) -> None:
    record = {
        "time": dt.datetime.now(dt.timezone.utc).astimezone().isoformat(timespec="milliseconds"),
        "state": state,
    }
    record.update(fields)
    print(json.dumps(record, separators=(",", ":")), flush=True)


def load_sane(path: Optional[str]) -> ctypes.CDLL:
    library = path or ctypes.util.find_library("sane") or "libsane.so.1"
    sane = ctypes.CDLL(library)
    sane.sane_init.argtypes = [ctypes.POINTER(ctypes.c_int), ctypes.c_void_p]
    sane.sane_init.restype = ctypes.c_int
    sane.sane_exit.argtypes = []
    sane.sane_get_devices.argtypes = [
        ctypes.POINTER(ctypes.POINTER(ctypes.POINTER(SaneDevice))), ctypes.c_int
    ]
    sane.sane_get_devices.restype = ctypes.c_int
    sane.sane_open.argtypes = [ctypes.c_char_p, ctypes.POINTER(ctypes.c_void_p)]
    sane.sane_open.restype = ctypes.c_int
    sane.sane_close.argtypes = [ctypes.c_void_p]
    sane.sane_get_option_descriptor.argtypes = [ctypes.c_void_p, ctypes.c_int]
    sane.sane_get_option_descriptor.restype = ctypes.POINTER(SaneOptionDescriptor)
    sane.sane_control_option.argtypes = [
        ctypes.c_void_p, ctypes.c_int, ctypes.c_int, ctypes.c_void_p, ctypes.POINTER(ctypes.c_int)
    ]
    sane.sane_control_option.restype = ctypes.c_int
    sane.sane_strstatus.argtypes = [ctypes.c_int]
    sane.sane_strstatus.restype = ctypes.c_char_p
    return sane


def status_text(sane: ctypes.CDLL, status: int) -> str:
    return text(sane.sane_strstatus(status))


def select_device(sane: ctypes.CDLL, requested: Optional[str]) -> tuple[str, str, str]:
    devices = ctypes.POINTER(ctypes.POINTER(SaneDevice))()
    status = sane.sane_get_devices(ctypes.byref(devices), 1)
    if status != SANE_STATUS_GOOD:
        raise ScannerUnavailable(f"device enumeration failed: {status_text(sane, status)}")
    index = 0
    visible = []
    while devices[index]:
        device = devices[index].contents
        name, vendor, model = text(device.name), text(device.vendor), text(device.model)
        visible.append(f"{name} ({vendor} {model})")
        if requested == name or (
            requested is None and vendor == "IRIS" and model in ("IRIScan Express 4", "IRIScanExpress4")
        ):
            return name, vendor, model
        index += 1
    wanted = requested or "IRIS / IRIScan Express 4"
    raise ScannerUnavailable(
        f"device {wanted!r} not found; visible devices: {', '.join(visible) or 'none'}"
    )


def find_message_option(sane: ctypes.CDLL, handle: ctypes.c_void_p) -> tuple[int, int]:
    index = 0
    while True:
        pointer = sane.sane_get_option_descriptor(handle, index)
        if not pointer:
            break
        descriptor = pointer.contents
        if text(descriptor.name) == "message":
            if descriptor.type != SANE_TYPE_STRING:
                raise RuntimeError("SANE option 'message' is not a string")
            if descriptor.cap & SANE_CAP_INACTIVE:
                raise RuntimeError("SANE option 'message' is inactive")
            if descriptor.size < 2 or descriptor.size > 65536:
                raise RuntimeError(f"invalid SANE message size: {descriptor.size}")
            return index, descriptor.size
        index += 1
    raise RuntimeError("installed backend does not expose the SANE 'message' option")


def open_monitor(
    sane: ctypes.CDLL, requested: Optional[str], interval: float
) -> tuple[ctypes.c_void_p, int, int, str]:
    name, vendor, model = select_device(sane, requested)
    handle = ctypes.c_void_p()
    status = sane.sane_open(name.encode(), ctypes.byref(handle))
    if status != SANE_STATUS_GOOD:
        busy = " (another application owns the scanner)" if status == SANE_STATUS_DEVICE_BUSY else ""
        raise ScannerUnavailable(f"cannot open {name}: {status_text(sane, status)}{busy}")
    try:
        option, size = find_message_option(sane, handle)
    except Exception:
        sane.sane_close(handle)
        raise
    emit("monitoring", device=name, vendor=vendor, model=model, interval_ms=round(interval * 1000))
    return handle, option, size, name


def scanner_transport_present(device_name: str) -> bool:
    if not device_name.startswith("avision:/dev/sg"):
        return True
    device_path = Path(device_name[len("avision:"):])
    sysfs_path = Path("/sys/class/scsi_generic") / device_path.name
    return device_path.exists() and sysfs_path.exists()


def interruptible_wait(seconds: float, stopped: Callable[[], bool]) -> None:
    deadline = time.monotonic() + seconds
    while not stopped() and time.monotonic() < deadline:
        time.sleep(min(0.2, max(0.0, deadline - time.monotonic())))


def check_ppm(path: Path) -> tuple[int, int, int, bytes]:
    size = path.stat().st_size
    if size < 16:
        raise RuntimeError("PPM output is too small")
    with path.open("rb") as stream:
        header = stream.read(min(size, 4096))
    match = re.match(rb"P6\n(?:#[^\n]*\n)*([0-9]+) ([0-9]+)\n255\n", header)
    if not match:
        raise RuntimeError("output does not have the expected 8-bit RGB PPM header")
    width, height, offset = int(match.group(1)), int(match.group(2)), match.end()
    if width == 0 or height == 0:
        raise RuntimeError(f"invalid PPM dimensions: {width}x{height}")
    expected = offset + width * height * 3
    if size != expected:
        raise RuntimeError(f"incomplete PPM raster: expected {expected} bytes, found {size}")
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        stream.seek(offset)
        while True:
            block = stream.read(1024 * 1024)
            if not block:
                break
            digest.update(block)
    return width, height, offset, digest.digest()


def write_png_chunk(stream: object, chunk_type: bytes, data: bytes) -> None:
    stream.write(len(data).to_bytes(4, "big"))
    stream.write(chunk_type)
    stream.write(data)
    stream.write((binascii.crc32(chunk_type + data) & 0xFFFFFFFF).to_bytes(4, "big"))


def convert_ppm_to_png(source: Path, target: Path, width: int, height: int, offset: int) -> None:
    row_bytes = width * 3
    compressor = zlib.compressobj(level=6)
    with source.open("rb") as ppm, target.open("wb") as png:
        ppm.seek(offset)
        png.write(b"\x89PNG\r\n\x1a\n")
        ihdr = width.to_bytes(4, "big") + height.to_bytes(4, "big") + bytes((8, 2, 0, 0, 0))
        write_png_chunk(png, b"IHDR", ihdr)
        pixels_per_meter = round(300 / 0.0254)
        write_png_chunk(
            png, b"pHYs",
            pixels_per_meter.to_bytes(4, "big") + pixels_per_meter.to_bytes(4, "big") + b"\x01",
        )
        for _row in range(height):
            row = ppm.read(row_bytes)
            if len(row) != row_bytes:
                raise RuntimeError("PPM changed or became truncated during PNG conversion")
            encoded = compressor.compress(b"\x00" + row)
            if encoded:
                write_png_chunk(png, b"IDAT", encoded)
        encoded = compressor.flush()
        if encoded:
            write_png_chunk(png, b"IDAT", encoded)
        write_png_chunk(png, b"IEND", b"")


def validate_png(path: Path, expected_width: int, expected_height: int, expected_digest: bytes) -> None:
    digest = hashlib.sha256()
    inflater = zlib.decompressobj()
    row_bytes = expected_width * 3
    row_position = rows = 0
    saw_ihdr = saw_idat = saw_iend = False

    def consume(decoded: bytes) -> None:
        nonlocal row_position, rows
        position = 0
        while position < len(decoded):
            if row_position == 0:
                if decoded[position] != 0:
                    raise RuntimeError("converted PNG uses an unexpected row filter")
                position += 1
                row_position = 1
                if position == len(decoded):
                    continue
            count = min(len(decoded) - position, row_bytes - (row_position - 1))
            digest.update(decoded[position:position + count])
            position += count
            row_position += count
            if row_position == row_bytes + 1:
                rows += 1
                row_position = 0

    with path.open("rb") as stream:
        if stream.read(8) != b"\x89PNG\r\n\x1a\n":
            raise RuntimeError("converted output is not PNG")
        while True:
            chunk_header = stream.read(8)
            if len(chunk_header) != 8:
                raise RuntimeError("converted PNG has a truncated chunk header")
            length = int.from_bytes(chunk_header[:4], "big")
            chunk_type = chunk_header[4:]
            data = stream.read(length)
            crc = stream.read(4)
            if len(data) != length or len(crc) != 4:
                raise RuntimeError("converted PNG has a truncated chunk")
            expected_crc = binascii.crc32(chunk_type + data) & 0xFFFFFFFF
            if int.from_bytes(crc, "big") != expected_crc:
                raise RuntimeError("converted PNG has an invalid chunk checksum")
            if chunk_type == b"IHDR":
                if saw_ihdr or length != 13:
                    raise RuntimeError("converted PNG has an invalid IHDR")
                width, height = int.from_bytes(data[:4], "big"), int.from_bytes(data[4:8], "big")
                if (width, height, data[8], data[9]) != (expected_width, expected_height, 8, 2):
                    raise RuntimeError("converted PNG dimensions or RGB depth changed")
                saw_ihdr = True
            elif chunk_type == b"IDAT":
                saw_idat = True
                consume(inflater.decompress(data))
            elif chunk_type == b"IEND":
                if length != 0 or stream.read(1):
                    raise RuntimeError("converted PNG has a malformed final chunk")
                consume(inflater.flush())
                saw_iend = True
                break
    if not (saw_ihdr and saw_idat and saw_iend) or not inflater.eof:
        raise RuntimeError("converted PNG stream is incomplete")
    if row_position != 0 or rows != expected_height or digest.digest() != expected_digest:
        raise RuntimeError("converted PNG raster does not match the acquired PPM")


def find_jpeg_converter() -> tuple[str, str]:
    for name in ("magick", "convert", "pnmtojpeg"):
        path = shutil.which(name)
        if path:
            return name, path
    raise RuntimeError(
        "JPEG output requested, but no local magick, convert, or pnmtojpeg utility was found"
    )


def convert_ppm_to_jpeg(source: Path, target: Path, converter: tuple[str, str]) -> None:
    name, executable = converter
    if name == "pnmtojpeg":
        with source.open("rb") as input_stream, target.open("wb") as output_stream:
            completed = subprocess.run(
                [executable, "--quality=95"], stdin=input_stream, stdout=output_stream,
                stderr=subprocess.PIPE, text=False,
            )
    else:
        completed = subprocess.run(
            [executable, str(source), "-quality", "95", str(target)],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        )
    if completed.returncode != 0:
        detail = completed.stderr.decode("utf-8", "replace") if isinstance(completed.stderr, bytes) else completed.stderr
        lines = detail.strip().splitlines()
        raise RuntimeError(f"JPEG converter exited {completed.returncode}: {lines[-1] if lines else 'no diagnostic'}")


def validate_jpeg(path: Path, expected_width: int, expected_height: int) -> None:
    data = path.read_bytes()
    if len(data) < 4 or data[:2] != b"\xff\xd8" or data[-2:] != b"\xff\xd9":
        raise RuntimeError("converted JPEG is incomplete")
    position = 2
    dimensions = None
    sof_markers = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}
    while position + 4 <= len(data):
        if data[position] != 0xFF:
            position += 1
            continue
        while position < len(data) and data[position] == 0xFF:
            position += 1
        if position >= len(data):
            break
        marker = data[position]
        position += 1
        if marker == 0xDA:
            break
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            continue
        if position + 2 > len(data):
            break
        length = int.from_bytes(data[position:position + 2], "big")
        if length < 2 or position + length > len(data):
            raise RuntimeError("converted JPEG has an invalid marker length")
        if marker in sof_markers:
            segment = data[position + 2:position + length]
            if len(segment) < 6:
                raise RuntimeError("converted JPEG has a truncated frame header")
            dimensions = (int.from_bytes(segment[3:5], "big"), int.from_bytes(segment[1:3], "big"), segment[0], segment[5])
            break
        position += length
    if dimensions != (expected_width, expected_height, 8, 3):
        raise RuntimeError(f"converted JPEG dimensions or RGB components changed: {dimensions}")


def next_final_path(destination: Path, prefix: str, extension: str) -> Path:
    stamp = dt.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    base = destination / f"{prefix}_{stamp}.{extension}"
    if not base.exists():
        return base
    for number in range(1, 10000):
        candidate = destination / f"{prefix}_{stamp}_{number:03d}.{extension}"
        if not candidate.exists():
            return candidate
    raise RuntimeError("could not allocate a unique output filename")


def finalize_without_overwrite(temporary: Path, destination: Path) -> None:
    try:
        os.link(temporary, destination)
    except FileExistsError:
        raise RuntimeError(f"refusing to overwrite existing file: {destination}") from None
    temporary.unlink()
    directory_fd = os.open(destination.parent, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
    try:
        os.fsync(directory_fd)
    finally:
        os.close(directory_fd)


def scan_once(args: argparse.Namespace, device: str, sequence: int) -> bool:
    destination = args.destination
    destination.mkdir(mode=0o700, parents=True, exist_ok=True)
    if not destination.is_dir():
        raise RuntimeError(f"destination is not a directory: {destination}")

    acquisition_fd, acquisition_name = tempfile.mkstemp(
        prefix=".iriscan-acquired-", suffix=".ppm", dir=destination
    )
    os.fchmod(acquisition_fd, 0o600)
    os.close(acquisition_fd)
    acquisition = Path(acquisition_name)
    converted: Optional[Path] = None
    acquisition_valid = False
    command = [
        str(args.launcher),
        "-d", device,
        "--source", "ADF Front",
        "--mode", "Color",
        "--resolution", "300",
        "-x", "215.9",
        "-y", "914.4",
        "--format=pnm",
        f"--output-file={acquisition}",
    ]
    emit("scan-started", sequence=sequence, temporary=acquisition.name)
    try:
        completed = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if completed.returncode != 0:
            detail = completed.stderr.strip().splitlines()
            raise RuntimeError(
                f"scanimage exited {completed.returncode}: {detail[-1] if detail else 'no diagnostic'}"
            )
        width, height, offset, raster_digest = check_ppm(acquisition)
        acquisition_valid = True
        emit(
            "acquisition-complete", sequence=sequence, width=width, height=height,
            bytes=acquisition.stat().st_size,
        )

        extension = "png" if args.output_format == "png" else "jpg"
        converted_fd, converted_name = tempfile.mkstemp(
            prefix=".iriscan-converting-", suffix=f".{extension}", dir=destination
        )
        os.fchmod(converted_fd, 0o600)
        os.close(converted_fd)
        converted = Path(converted_name)
        if args.output_format == "png":
            convert_ppm_to_png(acquisition, converted, width, height, offset)
            validate_png(converted, width, height, raster_digest)
        else:
            convert_ppm_to_jpeg(acquisition, converted, args.jpeg_converter)
            validate_jpeg(converted, width, height)

        with converted.open("rb") as stream:
            os.fsync(stream.fileno())
        final = next_final_path(destination, args.prefix, extension)
        finalize_without_overwrite(converted, final)
        converted = None
        acquisition.unlink()
        emit(
            "scan-saved", sequence=sequence, path=str(final), format=args.output_format,
            width=width, height=height, bytes=final.stat().st_size,
        )
        return True
    except Exception as error:
        if converted is not None:
            try:
                converted.unlink(missing_ok=True)
            except OSError:
                pass
        if acquisition_valid:
            raise RuntimeError(f"{error}; validated PPM preserved at {acquisition}") from error
        try:
            acquisition.unlink(missing_ok=True)
        except OSError:
            pass
        raise


def verify_pnm_support(launcher: Path, device: str) -> None:
    completed = subprocess.run(
        [str(launcher), "-d", device, "--help"],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
    )
    if completed.returncode != 0:
        raise RuntimeError(f"scanimage option probe exited {completed.returncode}")
    if not re.search(r"(?i)(?:^|[^a-z])pnm(?:[^a-z]|$)", completed.stdout):
        raise RuntimeError("the packaged scanimage runtime does not advertise PNM output")


def default_config_path() -> Path:
    base = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
    return base / "iriscan-express4" / "one-touch.conf"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Practical IRIScan one-touch scanning prototype")
    parser.add_argument("--config", type=Path, default=default_config_path())
    parser.add_argument("--destination", type=Path, help="override configured destination")
    parser.add_argument("--format", choices=("png", "jpeg", "jpg"), dest="output_format")
    parser.add_argument("--prefix", help="override configured filename prefix")
    parser.add_argument("--device", help="exact SANE device name; default selects IRIScan Express 4")
    parser.add_argument("--interval", type=float, default=0.5)
    parser.add_argument("--max-scans", type=int, default=0, help="stop after this many successful scans; 0 is unlimited")
    parser.add_argument("--launcher", type=Path, default=Path("/opt/iriscan-express4/bin/iriscan-scanimage"))
    parser.add_argument("--recovery-interval", type=float, default=5.0, help=argparse.SUPPRESS)
    parser.add_argument("--library", help=argparse.SUPPRESS)
    return parser.parse_args()


def apply_configuration(args: argparse.Namespace) -> None:
    parser = configparser.ConfigParser(interpolation=None)
    config_path = args.config.expanduser().resolve()
    if config_path.exists():
        if config_path.stat().st_uid != os.getuid():
            raise RuntimeError(f"configuration file is not owned by the current user: {config_path}")
        try:
            with config_path.open("r", encoding="utf-8") as stream:
                parser.read_file(stream)
        except (OSError, configparser.Error) as error:
            raise RuntimeError(f"cannot read configuration {config_path}: {error}") from error
    section = parser["output"] if parser.has_section("output") else {}
    destination_value = args.destination or section.get("destination", "~/Documents/Scans")
    prefix_value = args.prefix or section.get("prefix", "Scan")
    format_value = (args.output_format or section.get("format", "png")).lower()
    if format_value == "jpg":
        format_value = "jpeg"
    if format_value not in ("png", "jpeg"):
        raise RuntimeError(f"unsupported output format in configuration: {format_value}")
    destination_text = os.path.expandvars(str(destination_value))
    args.destination = Path(destination_text).expanduser().resolve()
    args.prefix = str(prefix_value)
    args.output_format = format_value
    args.config = config_path


def acquire_instance_lock() -> int:
    runtime = os.environ.get("XDG_RUNTIME_DIR") or f"/run/user/{os.getuid()}"
    runtime_path = Path(runtime)
    if not runtime_path.is_dir():
        raise RuntimeError(f"user runtime directory is unavailable: {runtime_path}")
    lock_path = runtime_path / "iriscan-one-touch.lock"
    descriptor = os.open(lock_path, os.O_RDWR | os.O_CREAT | os.O_CLOEXEC, 0o600)
    try:
        fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        os.close(descriptor)
        raise RuntimeError("another IRIScan one-touch controller instance is already running") from None
    os.ftruncate(descriptor, 0)
    os.write(descriptor, f"{os.getpid()}\n".encode())
    return descriptor


def main() -> int:
    args = parse_args()
    try:
        apply_configuration(args)
        args.jpeg_converter = find_jpeg_converter() if args.output_format == "jpeg" else None
    except RuntimeError as error:
        emit("error", message=str(error))
        return 1
    if args.interval < 0.1 or args.recovery_interval < 1.0:
        print("error: --interval must be at least 0.1 and recovery interval at least 1 second", file=sys.stderr)
        return 2
    if (
        args.max_scans < 0 or not args.prefix or "/" in args.prefix or "\\" in args.prefix
        or args.prefix in (".", "..")
    ):
        print("error: invalid --max-scans or --prefix", file=sys.stderr)
        return 2
    if not args.launcher.is_file() or not os.access(args.launcher, os.X_OK):
        emit("error", message=f"scanimage launcher is not executable: {args.launcher}")
        return 1
    try:
        instance_lock = acquire_instance_lock()
    except (OSError, RuntimeError) as error:
        emit("error", message=f"cannot acquire instance lock: {error}")
        return 1
    emit(
        "configuration", config=str(args.config), destination=str(args.destination),
        format=args.output_format, prefix=args.prefix, resolution=300, mode="Color",
        jpeg_converter=args.jpeg_converter[0] if args.jpeg_converter else None,
    )

    stop = False

    def request_stop(_signum: int, _frame: object) -> None:
        nonlocal stop
        stop = True

    signal.signal(signal.SIGINT, request_stop)
    signal.signal(signal.SIGTERM, request_stop)
    try:
        sane = load_sane(args.library)
    except OSError as error:
        emit("error", message=f"cannot load SANE library: {error}")
        os.close(instance_lock)
        return 1

    handle: Optional[ctypes.c_void_p] = None
    sane_initialized = False
    successful = 0
    events = 0
    format_checked = False
    waiting = False
    try:
        while not stop and (args.max_scans == 0 or successful < args.max_scans):
            try:
                if not sane_initialized:
                    version = ctypes.c_int()
                    status = sane.sane_init(ctypes.byref(version), None)
                    if status != SANE_STATUS_GOOD:
                        raise ScannerUnavailable(f"sane_init failed: {status_text(sane, status)}")
                    sane_initialized = True

                handle, option, size, device = open_monitor(sane, args.device, args.interval)
                if waiting:
                    emit("scanner-recovered", device=device)
                    waiting = False
                if not format_checked:
                    sane.sane_close(handle)
                    handle = None
                    verify_pnm_support(args.launcher, device)
                    format_checked = True
                    emit("format-ready", format="pnm", encoding="P6 RGB 8-bit", extension="ppm")
                    continue

                while not stop:
                    if not scanner_transport_present(device):
                        raise ScannerUnavailable(f"scanner transport disappeared: {device}")
                    value = ctypes.create_string_buffer(size)
                    info = ctypes.c_int()
                    status = sane.sane_control_option(
                        handle, option, SANE_ACTION_GET_VALUE, value, ctypes.byref(info)
                    )
                    if status != SANE_STATUS_GOOD:
                        raise ScannerUnavailable(f"button poll failed: {status_text(sane, status)}")
                    message = value.value.decode("utf-8", "replace")
                    if message:
                        events += 1
                        emit("button", sequence=events, message=message)
                        sane.sane_close(handle)
                        handle = None
                        if scan_once(args, device, events):
                            successful += 1
                        break
                    interruptible_wait(args.interval, lambda: stop)
            except ScannerUnavailable as error:
                if handle is not None:
                    sane.sane_close(handle)
                    handle = None
                if sane_initialized:
                    sane.sane_exit()
                    sane_initialized = False
                if not waiting:
                    emit("scanner-waiting", message=str(error), retry_seconds=args.recovery_interval)
                    waiting = True
                interruptible_wait(args.recovery_interval, lambda: stop)
        emit("stopped", events=events, scans=successful, reason="signal" if stop else "limit")
        return 0
    except (OSError, RuntimeError) as error:
        emit("error", message=str(error), events=events, scans=successful)
        return 1
    finally:
        if handle is not None:
            sane.sane_close(handle)
        if sane_initialized:
            sane.sane_exit()
        os.close(instance_lock)


if __name__ == "__main__":
    raise SystemExit(main())
