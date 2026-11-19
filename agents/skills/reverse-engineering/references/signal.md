# Behaviour that is a signal

For a target whose output is a stream of numbers and not a file or a packet: an audio effect or instrument, a sensor-to-sound or sensor-to-motion mapping, a filter, a model inference pipeline. The goal is usually a reimplementation that behaves the same. The difficulty is that "the same" has no single measure, and that a wrong model can score well.

## Core discipline

Put this in the prompt of any agent given work in this area.

```
- Read the whole processing routine before fitting any number. Confirm it is the routine that runs per block, not the one that prepares.
- Fitted constants are not evidence of structure. Say which constants were read and which were fitted.
- Prefer intermediate values from the original, then an oracle for a subsystem, then recordings.
- Score on several measures (shape, level, timbre, tail, timing) and look at all of them.
- Estimate the best score the data allows and report against it.
- Match floating-point settings when comparing against compiled source, and state the tolerance otherwise.
- Write the predicted value before each measurement.
```

## Structure before constants

Read the whole processing routine first: the function that runs once per block or per frame, start to end, and what it calls. Know every stage and its order before fitting any number.

- Find that routine by its registration (the callback given to the audio or timer system). A set-up routine that prepares buffers looks similar and is the classic misidentification.
- Fitting constants to recordings can hide a wrong structure. A model with enough free parameters reproduces a noisy capture whatever it is. If constants had to be fitted, say so, and treat the model as unconfirmed until its structure has been read in the code.
- Check controls from the code: a parameter that seems to do nothing in the model may be read in a place you have not looked.
- Recognise bought-in components. A reverb, a codec, a resampler or a recognition model is often a known library or product: a set of parameter names and default values that matches a published one identifies it. Then the official build is an oracle for that stage.
- Before reading any processing code, test the simple hypothesis: do recordings of the original correlate with the raw samples shipped in the app, at what rate and offset? That tells how much is playback and how much is synthesis.

## Ground truth

In order of strength:

1. **Intermediate values dumped from the original** at each stage (see the instrumentation reference). Errors then point at one stage. One orientation or scaling mistake in a filter bank is found in minutes this way and hardly ever by listening.
2. **An oracle for a subsystem**: the official component run alone, fed impulses and test signals at each sample rate.
3. **The original's code run in isolation**: the released source compiled, or the original instructions in an emulator.
4. **Recordings of the original** with known input. The weakest, since they include the capture chain, and often the only one available.

## A capture rig for recordings

When the input is physical (motion, touch, sound) and the output is recorded:

- Record the input and the output on one clock, or put a synchronisation mark into both: a short tone or flash at the start and the end. Two marks let you correct for clock drift between devices; three show whether the drift is constant.
- Exclude the marks from scoring.
- Do not disturb what you measure. A vibration, a sound from the capture device or a processing mode of the recorder changes the signal.
- Capture untrimmed, at the native rate, without lossy coding where possible. If the capture is lossy, apply the same coding to our render before comparing.
- Test the rig on a synthetic session with planted values before trusting it with a real one. If it cannot recover what you planted, it cannot measure the target.
- Write the predicted values before the capture.

## Scoring

Use several measures, each for one aspect, and look at all of them:

- **shape**: correlation of amplitude envelopes;
- **level**: a difference in loudness that is not removed by normalising;
- **timbre**: spectral centroid, long-term average spectrum, or a spectrogram difference;
- **tail**: the time to fall to several levels below the peak;
- **timing**: onset positions.

A single measure that ignores scale or time can be satisfied by a wrong result: a tone that never decays can correlate well. Keep the plots (envelopes, spectrograms) of each iteration as a dated visual log; they show regressions that a number hides.

Know the ceiling. The input data limits the best score any model could reach (noise in the sensor log, unknown history of internal state). Estimate that limit and report results as a share of it. Say plainly when exactness is impossible because the output depends on state you cannot observe.

Exact comparison where it is possible:

- A null test (subtract and listen to, or measure, the remainder) for linear stages and for whole chains with identical input.
- Bit comparison of intermediate buffers against an oracle.
- Floating-point results differ by the last digits between compilers, math libraries and instruction sets (fused multiply-add in particular). Match the flags when comparing against compiled source, use a shared integer random generator, and state the tolerance otherwise.

## Model pipelines

For on-device machine learning: the model file's container lists its layers and tensor shapes; the pre-processing (resampling, windowing, filter bank, normalisation, tokenising) and post-processing are in the app's code and are where reimplementations go wrong. Dump the tensors that the original feeds to the model and compare stage by stage. Conditioning that differs between how a model was trained and how it is run is a common source of quiet errors.

## Recovering content from a recording

When the target is the recording itself (a chord progression, a rhythm, a parameter automation):

- Separate sources before analysing harmony; fit against harmonic templates; confirm doubtful cases by looking at the spectrum peaks directly.
- Tempo estimates are often off by a factor of two. Check against the bar structure.
- A vocabulary that is too small forces wrong labels. Do not impose a key or a rule to tidy the result.
- The final judge is a person listening to the original and a resynthesis, switched on one clock. Build that listening page and leave the verdict to the user.

## What the result claims

State for each subsystem whether the rebuild is exact, structurally faithful with measured tolerance, or a model in the spirit of the original. See the rebuild reference.

## Before you report

- The structure of the processing chain is read from the code, stage by stage.
- Each stage is checked against the strongest ground truth available for it, and that ground truth is named.
- No single scale-blind measure carries a claim.
- The capture rig was tested on synthetic data with planted values.
- Each subsystem states whether it is exact, faithful within a tolerance, or a model.
