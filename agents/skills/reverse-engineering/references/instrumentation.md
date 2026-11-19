# Capturing and instrumenting a live target

For getting ground truth from the original while it runs: its traffic, its calls, its intermediate values. Use this when static reading gives contradictory answers, when a device accepts your bytes and does nothing, or from the start when the original and the means to run it are at hand. A day of capture often replaces a week of reading.

Everything here is done to the user's own device, account and network, on a copy of the program. Record that scope.

## Core discipline

Put this in the prompt of any agent given work in this area.

```
- Work on the user's own device, account and network, on a copy of the program. Never change the installed original.
- A raw capture is evidence and is never edited.
- One action per capture, with the time and what was physically seen.
- Verify that the capture is in the path before trusting an empty result.
- Write the removal step for every rule, setting and certificate you add.
- Captures hold tokens and personal data. Keep them local, and never print them in full.
- Give the person exact commands and wait for the pasted output. Do not guess what a step returned.
```

## Rules for any capture

- **A capture is evidence.** Raw captures are never edited. Decoding and trimming happen in copies or in scripts.
- **One change per capture.** Decide what each capture is for, do that one action, and note the time and what was physically seen (a light, a motor, a screen). Later the bytes have to be matched to events.
- **Capture in pairs.** The original doing the thing, and our code attempting the same thing, under the same conditions. The first difference between the two is the bug. Likewise device off against device on, before against after pairing.
- **Check the set-up before trusting the result.** A capture that shows nothing may be a capture that was not in the path. Verify each link (name resolution, routing, the proxy seeing a known request) at the start of every session, and do not rely on "it worked last time".
- **Write the teardown with the set-up.** Every routing rule, proxy setting, certificate and port forward gets a matching removal step and a marker by which it can be found.
- **Captures hold secrets.** Tokens, addresses, account data. They stay local and ignored by version control.

## Network traffic

- **In the path.** Options, from least to most invasive: a proxy setting on the device; a hosts or name-resolution override; redirection rules on a router the user owns; a debug bridge's global proxy on a development device. Then an intercepting proxy for HTTP and TLS, or a small proxy of our own for datagram and custom protocols.
- **TLS.** Interception needs the device to trust our certificate. An app that pins its certificate will refuse; that is a finding, and it is checked by presenting a forged certificate and recording what the app does. Getting past a pin means changing the app (below).
- **A fake server.** When the target calls home, answering in place of the vendor's server (on loopback or the isolated network) shows what it asks for and lets crafted replies test how it reacts. This is also how a device is made to work without its cloud.
- **Passive capture.** A packet capture on the user's own network, read with a protocol analyser, costs nothing and changes nothing. On a network that is not the user's, only passive listening to broadcast traffic, and only if the user says it is allowed.
- **From the operating system.** Phones can record their own Bluetooth traffic: a developer option on one platform, a logging profile and a diagnostics archive on the other. Desktop systems have tracing facilities whose output converts to the common capture format. These need no extra hardware and are the fastest route to a ground-truth protocol trace.

## Hooking a running program

- **Work on a copy.** Copy the app, change the copy, and re-sign it for local use. On desktop systems a copy may need extra entitlements before a debugger or an injected library is allowed. Never change the installed original.
- **Library interposition.** A small library loaded into the process replaces chosen system functions (file, socket, cryptography, serial calls) with versions that log their arguments and call the real one. Inside a replacement, never call the function being replaced by its public name.
- **Inline hooks** on the program's own functions, where the function is not imported. Platform protections (pages that cannot be both writable and executable, pointer checks) constrain how; expect to need a trampoline.
- **Runtime swizzling or method replacement** in managed and dynamic runtimes, to wrap the method that supplies inputs or receives results.
- **A dynamic instrumentation toolkit.** On a phone it can be embedded in a repackaged copy of the app, so that no modified system is needed. Keep the original signer's certificate on record; some apps check it.
- **A preload for script runtimes.** A script-based desktop app can be started with a module that wraps its network and inter-process functions.
- **A debugger with scripts** for dumping memory and values at chosen points.
- **Keys in memory.** A search of process memory for key schedules can find a cipher key. When a careful search finds none, say so, stop, and go back to the code that derives the key.

## Oracles for intermediate values

For a pipeline (audio processing, model inference, an encoder), hook the point where each stage hands over its data and dump it: the input tensor, the filtered buffer, the encoded frame. Then compare our reimplementation stage by stage. An error then points at one stage, where a comparison of final outputs only says that something is wrong somewhere. If a component is a known library or product, the official build of that component can be run on its own as the oracle.

## Driving the original

Captures are comparable only if the original was doing the same thing each time.

- Script the original's user interface to reach a known state (a debugging protocol for web-based apps, an accessibility interface, a test framework), so that the same action can be captured again tomorrow.
- A vendor program that expects a peer can be given a dummy one (a listener on the port it wants) so that it runs far enough to be observed.
- An emulator running the vendor's phone app can stand in for a phone, and is where a format or flag is settled quickly before a slow step on real hardware.
- A state change that takes long on a real device (a backup restore, a firmware update) is rehearsed on an emulator or a copy first. Know which follow-up action would undo it.

## What only the person can do

Some steps need hands: pressing a button, starting a session in a signed-in app, switching networks, plugging in. For these, write a runbook: numbered steps, the exact command for each, what to watch for, what to report back. When a step needs a different network, elevated rights or physical access, give the command, and wait for the pasted output. Ask for physical observations in specific terms (which light, how many blinks, when the motor started).

Physical output is evidence too: a camera pointed at the device, the user reading a printout, a sweep of a parameter printed as strips for the user to pick the best.

## Environment traps

- Access to Bluetooth, the local network or location is granted per application by the operating system. A process started by an app without that permission is refused or killed. Find out which terminal or host has the permission, run there, and bring the output back through a file.
- Operating systems cache scan results. Trust a list of devices or networks only after it has refreshed.
- Joining a device's own access point drops the machine's internet connection, and the agent's with it. Plan for the user to do that step and report.
- Some device interfaces can be opened by only one process at a time.
- A server we start for the work binds to loopback unless there is a reason, and refuses other addresses by code where the work is sensitive.

## Before you report

- Each capture has a purpose, a time, and the action that produced it.
- The set-up was verified at the start of the session.
- A paired capture (original against ours, or before against after) supports each conclusion about a difference.
- Teardown was done or is listed as outstanding.
- What was changed on the user's device or network is written down with how to undo it.
