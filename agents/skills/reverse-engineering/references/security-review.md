# Security review, hidden features, and disclosure

For reviewing an app, a site or a device for security issues and for hidden or debug features. For a review of our own code base, use the `security-audit` skill instead.

## Core discipline

Put this in the prompt of any agent given work in this area.

```
- Work at the scope level you were given and no higher. By default: read only, send nothing.
- Never contact a host found in the target. Never use a credential found in the target. Never print one in full.
- A finding names who can do what to whom: the lower-trust actor, the input or action, the control that should stop it, the boundary crossed, the affected party or resource, and the concrete result.
- A missing best practice with no affected party is a hardening note. Do not call it a vulnerability.
- Controls that live on a server or in deployment are not visible in the artefact. Do not assume they are present or absent. Mark the finding as needing validation and name the missing fact.
- Do not strengthen a result: a crash is not code execution, a key in the app is not proof of what the key allows.
- Return findings in the structured form you were given, with places. Return an empty list when nothing survives.
```

## Scope ladder

Decide where the work stands on this ladder, write it at the top of the findings, and do not climb without the user saying they are authorized.

1. **Static.** Read what anyone can download. Send nothing.
2. **Own device, own account.** Run the app, intercept its traffic, change a copy of it, on hardware and accounts that belong to the user.
3. **Passive on production.** Look at a live system as an ordinary visitor would, at a visitor's rate.
4. **Active on a copy.** Exploit and break only a clone or test instance that the user controls, or a local mock.
5. **Active on production.** Only with written authorization from the owner, inside its terms.

Rules that hold at every level:

- **A recovered credential is not a permission.** A request that succeeds only because you hold a key or password taken from the target is unauthorized access, also when it only reads. The credential is the access boundary.
- No bulk enumeration, no writes, no other people's accounts or data.
- A challenge page, a rate limit or a block is a stop condition.
- If a small number of read-only requests is in scope, number them, log each with its time and response, and keep them to the minimum that settles the question.
- Every static finding is at the level "read". Write "not tested" where the impact depends on what a server does.

## Proof without trespass

To show that a finding is real without touching the owner's system:

- Rebuild the request exactly as the app builds it (the signing, the headers, the encryption) and send it to a mock on loopback that checks it the way the real server would be expected to. A client written for this refuses any address that is not loopback.
- Verify a recovered secret against public facts: a recovered pin against the certificate the server presents to everyone, a recovered key against a ciphertext shipped in the app.
- Show a hidden screen on a modified copy on the user's own device.
- Then write a "Limits" section: what the proof shows, and what only the owner can confirm. End with the one server-side check the owner should run.

## What counts as a finding

A security finding says who can do what to whom. Before something is a candidate, name all six:

1. the lower-trust actor and what they start with (anyone with the app, another app on the device, a user of another account, someone on the same network);
2. the input, value or action they control;
3. the control that should reject, bind or limit it;
4. the boundary that is crossed;
5. the affected party or resource;
6. the concrete result.

A deviation from good practice with no affected party is a hardening note and goes in its own list. A user doing to their own account or device what they are entitled to do is not a boundary crossing. Do not strengthen a result beyond what was shown: a crash is not code execution, a key in the app is not proof of what the key allows, a hidden screen is not proof that the server honours what it offers.

Controls can live where the artefact does not show them: on the server, in a gateway, in the provider's console, in the device's secure hardware. Do not assume they are present, and do not assume they are absent. When such a control decides the finding, the finding needs validation.

### Three verdicts

- **confirmed**: the path is traced in the artefact and the result was demonstrated within scope (read in the artefact itself, or shown on the user's device, a copy, or a local mock).
- **needs validation**: a specific, traced hypothesis whose decisive fact is outside what may be observed. It names the exact missing fact and a safe way for the owner to check it. It is not a weak confirmed finding.
- **rejected**: refuted on checking. It stays in the list with the reason.

Many findings split in two. "A production credential for a partner service ships in every copy of the app" is confirmed by reading. "That credential allows issuing tickets" needs validation. Write them as two statements.

### Severity

Only a confirmed finding gets a severity, and the severity cannot exceed what was demonstrated. A finding that needs validation has no severity; it may say what is at stake if the missing fact turns out the wrong way.

- **critical**: someone with no account gains code execution, the whole data store, or any user's account.
- **high**: an explicit security control is fully defeated with real consequences: sign-in bypassed, another user's data read or changed, code replaced for all users, a secret that grants backend rights exposed to everyone.
- **medium**: a real boundary crossing with a small blast radius or uncommon preconditions.
- **low**: disclosure of internals that are not secret, or much effort for little gain.
- **informational**: confirmed, minimal impact, useful mainly as a step in something larger.

The test between high and medium: is the control fully defeated for an action that matters, or only weakened? If you cannot state the concrete damage, the severity is lower than it feels.

## Two passes

Do both. They find different things.

**The walk.** Go through the places below in order and write one line per place, also when it is clean. This pass finds what is missing or misplaced.

**The hunt.** Search the app's logic for names: debug, developer, internal, test, mock, beta, staging, environment, toggle, flag, secret, admin, and the same words in the developers' language. Follow each hit to the code that decides whether the thing shows. This pass finds features.

**Moves that find things, in either pass:**

- Read the sibling paths. A check on one route, platform, version or message type does not protect the legacy path, the batch path, the retry, the error path or the other platform's build. Compare the controls for equivalence, not only for presence.
- Look for disagreement between two components about the same data: what one guarantees and what the next assumes, two parsers of one input, a check on one representation and a use of another.
- Try the unhappy inputs the interface accepts: absent, empty, zero, negative, maximal, duplicate, stale, revoked, reordered, mixed encodings.
- When one root cause is found, search for its variants, and establish the conditions of each separately.
- Trace only what can reach the boundary in question, and stop when the question is settled either way.
- For classes of weakness by domain (web and sign-in, client side, local inter-process calls and deep links, protocols, memory safety, supply chain, cloud deployment, model-based features), load the matching companion of the `security-audit` skill.

## The walk (mobile app; adapt the places for other targets)

1. **Manifest or property list.** Debuggable, backup rules, cleartext traffic, network security configuration. Every exported component with its permission and filters. URL schemes and verified links. Custom permissions. Permissions a release build should not need. Metadata: keys, analytics and consent defaults.
2. **Resources.** Library keys, server addresses, update-channel settings, file-sharing paths (a path of the whole storage is broad), backup rules.
3. **Build configuration.** Of the app's own package, and the environment object inside a script bundle. Flavour, logins, passwords, environment names.
4. **The app's own native code.** Read it in full when it is small: what each bridge does with credentials, log calls in the release build, how secrets are stored.
5. **Assets.** Configuration files, certificates and key stores, databases, models.
6. **Bundled configuration in the logic.** Defaults and per-environment endpoints. Look inside nested objects; the worst key is often three levels down in a section about something dull.
7. **Protected secrets.** Values that are encrypted or split in the app are protected only by code the user holds. If the key is derived in a native library, the derivation can be read there. Record the scheme and that it was recovered, not the values.
8. **Update channel.** If code can be replaced after install: where updates come from and whether a signature is verified.
9. **Network policy.** Cleartext allowed or not, certificate pinning or not, and where you looked for pinning. Request signing, if any, and what it covers.
10. **Entry points for outside input.** URL scheme and link handlers, push payloads, web-view settings and the origin of web-view content, exported components that take parameters.
11. **Environments.** Every host name, sorted by environment. Test and staging hosts and their login callbacks in a production build.
12. **Third-party panels.** Bug-report and feedback libraries, component galleries and test screens shipped in the release build, and whether a gesture or a link opens them.
13. **Licensing and tamper checks**, if the app has them: what is checked, where, against what.

For a website: the same idea over the page, the scripts, configuration modules, URL parameters, storage, third-party scripts and the requests the page makes. For a device: open ports and services, pairing, the update path, the debug interfaces, what it sends to its vendor.

## Rating a key found in a target

| Kind | Examples | Rating |
|---|---|---|
| Client identifier, public by design | a sign-in client id without secret, a payment client key, a crash-report address, an analytics key, a maps key, a push app key | Informational. Note which should be restricted on the provider's side. |
| Shared key that names the app, not the user | a gateway subscription key, a static key in a status address | Low. It stops nobody who has the app. Worth a line when it is the only protection of an endpoint. |
| Credential that grants rights on a backend | a login and password for a partner service, a cloud messaging or storage access key, a database password, a signing key, a server-side secret of a library | Its exposure is a confirmed finding. What it allows needs validation: state what the code does with it and the one fact the owner must check. Do not test it. |

Signs of the third kind: the words login, password, passphrase, secret or access key beside a production environment name; a key together with the resource names of a cloud service; a value the code passes to a call that sets credentials.

Keys for the other platform in this platform's bundle show that one configuration is shared, and where to look in the other app.

## Hidden and debug features

For each: what it does, its identifier, its place, and its gate.

- A gate is a build-time constant, a remote configuration value, a field of the user's profile from the server, a gesture, a link or URL parameter, or a stored flag. Find the comparison in the code and name its inputs.
- A gate on a constant or a stored flag in the client is one the user can change. Say so, and then say what the feature reaches, which decides whether it matters. A screen that shows translation keys is harmless. One that switches backends, copies tokens or enables paid features depends on what the server enforces, which a static review cannot tell.
- **Check that it still works.** Code for a feature can be present and dead: compiled in, never called, or missing the data it needs. Say for each feature whether it was reached on a device, is reachable by reading, or is vestigial.
- A feature flag changes what the client shows. Whether the backend refuses the feature is a separate, untested question.
- The stored settings of a developer menu, the route names of its screens and the labels in the translation tables are three lists that check each other.
- On the user's own device, a hidden screen can be reached by starting a component directly, by changing a constant in a copy of the app, or by writing a stored flag.
- Framework leftovers (developer preference files, debug strings of the runtime) are part of the framework and inert in a release build. Name them once.
- Release logging: count the log calls in the app's own code and read the ones that mention tokens, logins, cards or users.
- Record the negative result too: "no hidden menu was found; searched for these names in these places".

## The report

Write the report after verification, from the list of findings, so that the two cannot disagree. Keep the findings in a structured file (one entry per finding: a stable identifier, verdict, severity if confirmed, the six gate fields, places, evidence, fix) and derive the prose from it.

Confirmed findings come first, by severity. For each: a title that says what and where, the gate fields, the place, the evidence, and the fix. The fix is the smallest change that enforces the missing rule at the last point the owner controls, stated specifically, and not a list of general hardening. Then:

- **Needs validation**: each with the missing fact and the safe check, without severity.
- **Hardening notes**: deviations with no affected party.

- **Done well**: the checks that came out clean. It gives a true picture and shows what was checked.
- **Hidden and debug features**: the tables from the hunt.
- **Not found**: what was looked for and where.
- **Not looked at.**
- **Scope**: what was and was explicitly not done.

Cite secrets by place and a prefix of a few characters. A finding that is refuted on a second look is marked rejected with the reason, and stays in the list.

Give each finding an identifier derived from its root cause (the component and the rule that is broken), not from a line number, a pass or a severity. The same identifier then follows the finding through every verdict, every pass and every version of the target.

## Disclosure

Whether and how to tell the owner is the user's decision. Say which findings are worth reporting, and draft when asked:

- Find the channel the owner names (a security contact file on their site, a published policy, a bug bounty). If there is none, the user chooses whom to write.
- Open with a summary in plain language for a reader who is not an engineer: what is affected and what the owner should do first.
- Then scope and method (what was read, what was not sent), numbered findings with severity, evidence with secrets redacted to a prefix and suffix, the recommended fix, what the owner does well, the one check only they can run, and a proposed timeline.
- Mark every fact still to be verified with a placeholder and resolve all of them before the user sends it.
- The draft goes out under the user's name. Stop after drafting.

## Diagnosing a service that misbehaves

When the task is to find out why a third party's public interface fails for the user (a sign-in flow, a webhook, an integration): this is black-box work at visitor level. Vary one factor per request, space the requests, record each with its time and full response, compare a sandbox with production where both exist, and separate what was observed from what is inferred with the evidence that would confirm each. Send no credentials unless the user provides their own for their own account. The result is a numbered request table and a support message for the user to send.

## Before you report

- Each finding passes the gate: actor, input, control, boundary, affected party, result.
- Each finding has one of three verdicts: confirmed, needs validation, rejected.
- Only confirmed findings carry a severity, and it does not exceed what was demonstrated.
- Each "needs validation" names the exact missing fact and a safe way for the owner to check it.
- The report and the structured findings agree; the report was written after verification.
- The scope statement says what was and was not done.
