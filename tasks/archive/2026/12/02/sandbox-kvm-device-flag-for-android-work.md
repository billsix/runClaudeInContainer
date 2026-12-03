# Sandbox launch flag for Android work: pass `/dev/kvm` into the sandbox

**Created:** 2026-11-30 (William Emerison Six <billsix@gmail.com>). **Done:** 2026-12-02
for runClaudeInContainer. github.com/billsix/runCrushInContainer keeps its copy of this
task open for the one step only a Crush client launch can check.

**Requested by:** the Android port of github.com/billsix/towersofhanoi, tasks
`android-emulator-and-instrumented-tests.md` (blocked on this until 2026-12-02) and
`android-port-in-kotlin-built-like-the-fossify-apps.md` (its `make local-deploy`).

## Outcome

A project that builds an Android app wanted the emulator inside its build container,
nested in the sandbox, which needs hardware virtualisation. The sandbox was not given
`/dev/kvm` (checked 2026-11-30).

**Decisions (William Emerison Six <billsix@gmail.com>, 2026-11-30).** (1) Pass
`/dev/kvm` behind a launch flag, off by default, in both sandboxes; the fallback, the
emulator on the host only, was kept in reserve. (2) Reach a real device by wireless
debugging (`adb pair` / `adb connect` over the LAN), with no USB flag; an
`ANDROID_USB=1` flag mounting `/dev/bus/usb` was left for a new task if wireless
debugging proves unreliable; doing both at once was rejected.

**Implementation (2026-11-30, unattended batch).** `KVM=1` in `Makefile` here and
`client/Makefile` in runCrushInContainer adds `--device /dev/kvm`,
`--group-add keep-groups` (once; this Makefile already adds it for game controllers) and
`-e SANDBOX_KVM=1` to the `shell` / `shell-exec` run line, and stops with a message when
`NESTED_PODMAN` is not 1 or the host has no `/dev/kvm`. Docs: a row in each repo's
`tasks/reference/nested-podman-design.md`, a line in each `README.md`, and an entry in
`tasks/reference/sandbox-capability-map.md` (this repo only).

**Verification (2026-12-02, in a sandbox the maintainer launched with
`NESTED_PODMAN=1 KVM=1`).**

- `/dev/kvm` present and writable (`crw-rw-rw-`; the owner shows as `nobody` inside the
  user namespace); `SANDBOX_KVM=1` in the session.
- `qemu-system-x86_64 -accel kvm` started a guest in the sandbox; its monitor's
  `info kvm` printed `kvm support: enabled`.
- A nested `fedora:45` container given `--device /dev/kvm` saw the node writable, and
  the same qemu check (qemu installed in that throwaway container) printed
  `kvm support: enabled`.
- A nested container on the default bridged network opened a TCP connection to a LAN
  host (192.168.0.186:22), which is what `adb connect` to a phone needs.

The "not yet verified" notes were removed here; runCrushInContainer's design-doc row now
says the flag is verified for this repo and not yet in a Crush client launch.
github.com/billsix/towersofhanoi `tasks/android-emulator-and-instrumented-tests.md` was
unblocked the same day.
