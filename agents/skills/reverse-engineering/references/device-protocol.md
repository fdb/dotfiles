# Recovering a device protocol

For a device that a program controls over Bluetooth, USB, serial or the network, when the goal is a driver or client of our own, or local control without the vendor's cloud.

## Core discipline

Put this in the prompt of any agent given work in this area.

```
- Check for a known protocol family and for published source before deep work. What you take from them is assumed until tested here.
- Find the call where bytes leave the program and work back from it.
- A vendor example shows an order that works; the app may use another. Say which one a sequence comes from.
- Describe transport, framing, commands, sequence, model values and data encoding separately.
- Keep the encoder free of input and output so that it can be tested without hardware.
- Send nothing to a device unless told to. Then: read-only queries first, never a write to firmware or stored settings without the user's word.
```

## Before the code

- **Is it a known family?** Many devices use a protocol that open drivers already implement, or a chipset whose serial or module protocol is documented. Match the device's identifiers, service identifiers and the first bytes of a command against known ones before any deep work. A match found in ten minutes saves the project; mark what you take from it as assumed until tested on this device.
- **Discover what the device offers.** On a local network: service discovery announcements, a port scan of the user's own device, broadcast probes. Over Bluetooth: the advertisement and the list of services and characteristics with their properties. Over USB: the descriptors and interface classes. The discovery data names the protocol more often than expected.
- **Compare off against on.** Two scans, device powered and unpowered, show which signals belong to it.

## The narrow point in the program

Every command passes through the call that hands bytes to the operating system: a characteristic write, a socket write, a USB transfer, a serial write. Find that call and work back to the code that builds the bytes. In a cross-platform app the call on the native side belongs to a generic plugin, and the bytes are built on the other side of it.

- Search the native side for the write calls of each transport, and sort the code that contains them into vendor libraries and generic plugins. A vendor library in the package may serve another product of the family.
- Look in the assets for device tables.
- Vendor-specific service identifiers appear as strings. Which characteristic is written and which notifies differs per device; take it from the vendor's transport code or from the device, not from another project.
- A write without acknowledgement has no backpressure. Look for a flow-control channel and for words such as credit, window and packet size. A driver without it sends small jobs correctly and loses data on large ones.

## What a complete description has

- **Transport**: identifiers (or port, endpoint, speed), which channel is written and which ones report, the write type, the packet size, flow control, any handshake before the first command.
- **Framing**: whether commands have a length, a checksum, an escape scheme or a terminator, or are plain concatenation. Whether a wrapper (a system-exclusive message, a nibble encoding, a fragment header) sits around the frame.
- **Commands**: each with its bytes, arguments, and reply.
- **Sequence**: the order of commands in one job as the original sends it, with the conditions that change it.
- **Values for this model**, from the program's device table.
- **Data encoding**: for an image, the row order, bit order, which value is dark, the threshold, compression; for audio or motion data, the sample format and rate.
- **Security**: pairing, a key exchange, encryption of the channel. Identify a standard construction by its sizes and steps before reading it instruction by instruction.

Vendor example code shows an order of commands that works; the app may use another. Two implementations by one vendor can differ in detail (chunk size, how credits are counted). Write both down and follow the more conservative one until the device says otherwise.

## Ground truth

A capture of the original program driving the real device is the fastest way to a correct protocol and should not be the last resort. The instrumentation reference covers how to take one. With a capture:

- decode it with a script into a list of writes and notifications with times;
- name every command in it from the code;
- replay it unchanged as the first test of our transport, then replace the payload with our own.

A handshake seen in a capture and found in no code may belong to another layer (a module's own configuration protocol, the other platform's version of the app). Test whether the device needs it before copying it.

## The client

- Keep the encoder free of input and output: bytes in, bytes out, tested without hardware. The transport is a separate layer.
- Test the encoder against captured bytes, or against an independent implementation known to work, on varied inputs.
- First contact with the device is read-only queries. Their replies confirm the write channel, the reply format and the model.
- When the device accepts data and does nothing, the framing or the sequence is wrong at a level the acknowledgements do not show. Go to a paired capture.
- A parameter whose right value is a matter of taste or material (darkness, speed, gain) is found by a sweep that the user judges.

## Devices with a cloud

Many devices talk to a vendor service, and the app talks to the service as well as to the device.

- Map which functions are local and which go through the service. Local control needs only the first kind.
- The app's network layer holds the catalogue of service calls (interface annotations, generated query classes). A client for the user's own account, with the user's own credentials, is in scope when the user says so; other accounts never are.
- To cut a device off from its service: redirect its name lookups and connections on a router the user owns, answer with a local stand-in, and record the rules so they can be removed.
- When a new version of the app appears, the analysis must be redone. Leave a short recipe for that.

## Platform notes

- Desktop operating systems grant Bluetooth and local-network access per application. A script started from an application without that permission is refused or killed; run it from a terminal that has the permission and bring the output back through a file.
- A desktop system may give a Bluetooth device an identifier of its own in place of the hardware address. Find a device by name prefix or by that identifier.
- Some human-interface devices can be opened by one process only.
- Pair a wireless device to an isolated network.

## Before you report

- Every command in a capture, if there is one, is named.
- The encoder is tested against captured bytes or an independent implementation known to work.
- The result states what was tested on the device and what was not.
- Flow control and any handshake are described, or their absence is stated with where you looked.
- Commands are sorted into reads, normal operations, and writes to persistent state.
