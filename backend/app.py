from flask import Flask, jsonify
from flask_cors import CORS
import sounddevice as sd
import numpy as np

app = Flask(__name__)
CORS(app, origins=["http://localhost:5173"])

def waitRecord(samplingRate):
    waitSoundVolume = sd.rec(int(samplingRate*0.5), samplerate=samplingRate, channels=1, dtype='float64')
    sd.wait()
    waitSoundVolume = waitSoundVolume.flatten()
    waitSoundVolume = np.linalg.norm(waitSoundVolume)
    return waitSoundVolume

def recordSound(duration, samplingRate):
    sound = sd.rec(int(duration*samplingRate), samplerate=samplingRate, channels=1, dtype='float64')
    sd.wait()
    sound = sound.flatten()
    return sound

# fmin and fmax represent the min and max frequency respectively
def yin_pitch(sound, samplingRate, fmin=15, fmax=7000, threshold=0.1):
    sound = sound - np.mean(sound)
    N = len(sound)
    max_lag = int(samplingRate / fmin)
    max_lag = min(max_lag, N - 1)

    diff = np.zeros(max_lag)

    for tau in range(1, max_lag):
        shifted = np.roll(sound, -tau)
        diff[tau] = np.sum((sound[:-tau] - shifted[:-tau]) ** 2)

    cmnd = np.zeros_like(diff)
    cmnd[1] = diff[1]

    for tau in range(2, max_lag):
        cmnd[tau] = diff[tau] / ((1/tau) * np.sum(diff[1:tau+1]))

    tau_estimate = None
    for tau in range(2, max_lag):
        if cmnd[tau] < threshold:
            tau_estimate = tau
            break

    if tau_estimate is None:
        tau_estimate = np.argmin(cmnd[1:]) + 1

    frequency = samplingRate / tau_estimate
    return frequency

def frequencyToMidi(frequency):
    return 69.0 + 12.0 * np.log2(frequency / 440)

def midiToNote(midi):
    midiRounded = int(round(midi))
    notes = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
    octave = (midiRounded // 12) - 1
    noteIndex = midiRounded % 12
    return notes[noteIndex], octave

def cents(frequency):
    midi = frequencyToMidi(frequency)
    midiNearest = round(midi)
    return (midi - midiNearest) * 100

@app.route("/analyze-frequency", methods=["GET"])
def findFrequency():
    samplingRate = 44100
    duration = 1
    threshold = 0.5

    while (waitRecord(samplingRate) < threshold):
        pass

    sound = recordSound(duration, samplingRate)
    sound = sound * np.hanning(len(sound))

    if np.linalg.norm(sound) < 1e-6:
        return jsonify({"error": "Play a Note!"})

    frequency = yin_pitch(sound, samplingRate, fmin=15, fmax=4000, threshold=0.12)

    if frequency == 0:
        return jsonify({"error": "Play a Note!"})

    midi = frequencyToMidi(frequency)
    note, octave = midiToNote(midi)
    centsDeviation = cents(frequency)

    return jsonify({
        "frequency": frequency,
        "note": note,
        "octave": octave,
        "cents": centsDeviation
    })

if __name__ == "__main__":
    app.run(port=5000, debug=True)
