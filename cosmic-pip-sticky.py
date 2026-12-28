#!/usr/bin/env python3
"""Make Picture-in-Picture windows sticky (on top, on every workspace) on COSMIC,
and give keyboard focus back to the window that had it before they appeared.

Event driven: it sleeps until the compositor announces a window, so there is no
polling. Standard library only.

    --dry-run   report matches without touching any window
    --once      read the current windows, print how many were seen, and exit

Set PIP_REGEX to replace the video Picture-in-Picture title pattern.
"""

import os
import re
import socket
import struct
import sys

# Titles Chrome and Firefox give to their video PiP window.
VIDEO_PIP = re.compile(os.environ.get("PIP_REGEX") or r"^picture[- ]in[- ]picture$", re.I)
# Values of zcosmic_toplevel_handle_v1.state
ACTIVATED = 2
STICKY = 4

WANTED = {"wl_seat": 1,
          "ext_foreign_toplevel_list_v1": 1,
          "zcosmic_toplevel_info_v1": 3,
          "zcosmic_toplevel_manager_v1": 4}


def pip_kind(title, app_id):
    """Return "video", "meet" or None."""
    if VIDEO_PIP.search(title):
        return "video"
    # Google Meet's automatic PiP is titled after the meeting. A regular Chrome
    # window ends in " - Google Chrome"; the PiP window does not.
    if (app_id == "google-chrome" and re.match(r"Meet(:| [-–—]) ", title)
            and not title.endswith(" - Google Chrome")):
        return "meet"
    return None


def u32(*values):
    return struct.pack(f"<{len(values)}I", *values)


def string(data):
    size = struct.unpack_from("<I", data)[0]
    return data[4:4 + size - 1].decode(errors="replace")


class Watcher:
    def __init__(self, dry_run=False, once=False):
        self.dry_run, self.once = dry_run, once
        path = os.path.join(os.environ["XDG_RUNTIME_DIR"],
                            os.environ.get("WAYLAND_DISPLAY", "wayland-0"))
        self.sock = socket.socket(socket.AF_UNIX)
        self.sock.connect(path)
        self.last_id = 1
        self.globals, self.bound = {}, {}
        self.windows = {}  # foreign toplevel handle id -> window data
        self.cosmic = {}   # COSMIC handle id -> foreign toplevel handle id
        self.focused = []  # handles in the order they were last activated
        self.started = False  # True once the windows already open were listed
        self.roundtrips = 0

    def new_id(self):
        self.last_id += 1
        return self.last_id

    def send(self, obj, opcode, body=b""):
        self.sock.sendall(u32(obj, (8 + len(body)) << 16 | opcode) + body)

    def sync(self):
        callback = self.new_id()
        self.send(1, 0, u32(callback))
        return callback

    def bind(self, interface):
        name, version = self.globals[interface]
        obj = self.new_id()
        raw = interface.encode() + b"\0"
        padded = raw + b"\0" * (-len(raw) % 4)
        self.send(self.registry, 0, u32(name, len(raw)) + padded + u32(version, obj))
        self.bound[interface] = obj

    def run(self):
        self.registry = self.new_id()
        self.send(1, 1, u32(self.registry))
        self.callback = self.sync()
        buffer = b""
        while True:
            data = self.sock.recv(65536)
            if not data:
                sys.exit("the compositor closed the connection")
            buffer += data
            while len(buffer) >= 8:
                obj, word = struct.unpack_from("<II", buffer)
                size, opcode = word >> 16, word & 0xFFFF
                if len(buffer) < size:
                    break
                body, buffer = buffer[8:size], buffer[size:]
                self.handle(obj, opcode, body)

    def handle(self, obj, opcode, body):
        if obj == 1 and opcode == 0:
            sys.exit(f"protocol error: {string(body[8:])}")
        elif obj == self.registry and opcode == 0:
            name = struct.unpack_from("<I", body)[0]
            interface = string(body[4:])
            if interface in WANTED:
                version = struct.unpack_from("<I", body, len(body) - 4)[0]
                self.globals[interface] = (name, min(version, WANTED[interface]))
        elif obj == self.callback:
            self.on_roundtrip()
        elif obj == self.bound.get("ext_foreign_toplevel_list_v1") and opcode == 0:
            handle = struct.unpack_from("<I", body)[0]
            cosmic = self.new_id()
            self.send(self.bound["zcosmic_toplevel_info_v1"], 1, u32(cosmic, handle))
            self.windows[handle] = {"cosmic": cosmic}
            self.cosmic[cosmic] = handle
        elif obj in self.windows:
            self.on_window(obj, opcode, body)
        elif obj in self.cosmic and opcode == 8:  # state
            window = self.windows[self.cosmic[obj]]
            count = struct.unpack_from("<I", body)[0] // 4
            states = struct.unpack_from(f"<{count}I", body, 4)
            window["sticky"] = STICKY in states
            if ACTIVATED in states:
                self.forget(self.cosmic[obj])
                self.focused.append(self.cosmic[obj])
            window["has_state"] = True
            if window.get("ready"):
                self.stick(window)

    def on_window(self, handle, opcode, body):
        window = self.windows[handle]
        if opcode == 0:  # closed
            self.forget(handle)
            del self.windows[handle]
            del self.cosmic[window["cosmic"]]
            self.send(window["cosmic"], 0)
            self.send(handle, 0)
        elif opcode == 1:  # done
            window.setdefault("new", self.started)
            window["ready"] = True
            if window.get("has_state"):
                self.stick(window)
        elif opcode == 2:
            window["title"] = string(body)
        elif opcode == 3:
            window["app_id"] = string(body)

    def on_roundtrip(self):
        self.roundtrips += 1
        if self.roundtrips == 1:
            missing = set(WANTED) - set(self.globals)
            if missing:
                sys.exit(f"compositor lacks {', '.join(sorted(missing))} (is this COSMIC?)")
            # The manager is bound first so it exists when windows are announced.
            for interface in ("wl_seat", "zcosmic_toplevel_manager_v1", "zcosmic_toplevel_info_v1",
                              "ext_foreign_toplevel_list_v1"):
                self.bind(interface)
            print("watching for Picture-in-Picture windows", flush=True)
            self.callback = self.sync()
        elif self.roundtrips == 2:
            self.started = True
        if self.once:
            if self.roundtrips == 3:
                print(f"{len(self.windows)} windows seen")
                sys.exit(0)
            self.callback = self.sync()

    def forget(self, handle):
        if handle in self.focused:
            self.focused.remove(handle)

    def previous_window(self):
        """The window focused most recently that is not a PiP window."""
        for handle in reversed(self.focused):
            window = self.windows[handle]
            if not pip_kind(window.get("title", ""), window.get("app_id", "")):
                return window
        return None

    def stick(self, window):
        # Only once per window, so unsticking or focusing it by hand is respected.
        if window.get("handled"):
            return
        kind = pip_kind(window.get("title", ""), window.get("app_id", ""))
        if not kind:
            return
        window["handled"] = True
        # Titles are not logged: a Meet title carries the meeting code.
        print(f"{kind} PiP found" + (" (dry run)" if self.dry_run else ""), flush=True)
        if self.dry_run:
            return
        manager = self.bound["zcosmic_toplevel_manager_v1"]
        if not window.get("sticky"):
            self.send(manager, 11, u32(window["cosmic"]))  # set_sticky
        previous = self.previous_window()
        # A PiP window that was already open when we started keeps its focus.
        if window["new"] and previous:
            self.send(manager, 2, u32(previous["cosmic"], self.bound["wl_seat"]))  # activate


if __name__ == "__main__":
    Watcher("--dry-run" in sys.argv, "--once" in sys.argv).run()
