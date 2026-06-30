"""
Diagnostic script: Compare arm_mfcc_f32 all-in-one call vs manual step-by-step MFCC pipeline.
Writes results to debug_results.txt
"""
import os, sys
import numpy as np
import scipy.signal as sig
from scipy.io import wavfile
import cmsisdsp as dsp
import cmsisdsp.mfcc as mfcc_lib
from cmsisdsp.datatype import F32

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_FILE = os.path.join(SCRIPT_DIR, "debug_results.txt")
f = open(OUT_FILE, "w")
def log(msg=""):
    print(msg)
    f.write(msg + "\n")

fftSize = 1024
sampleRate = 8000
numOfMelFilters = 20
numOfDctOutputs = 13
freq_min = 20
freq_high = sampleRate / 2

window = sig.get_window("hamming", fftSize)
filtLen, filtPos, packedFilters = mfcc_lib.melFilterMatrix(
    F32, freq_min, freq_high, numOfMelFilters, sampleRate, fftSize)
dctMatrixFilters = mfcc_lib.dctMatrix(F32, numOfDctOutputs, numOfMelFilters)

mfccf32 = dsp.arm_mfcc_instance_f32()
dsp.arm_mfcc_init_f32(mfccf32, fftSize, numOfMelFilters, numOfDctOutputs,
                       dctMatrixFilters, filtPos, filtLen, packedFilters, window)

wav_path = os.path.join(SCRIPT_DIR, "test.wav")
sr, audio = wavfile.read(wav_path)
audio = audio.astype(np.float32)
audio = audio / np.max(np.abs(audio))
log(f"Audio: {len(audio)} samples, max={np.max(np.abs(audio)):.6f}")
log()

# TEST 1: Separate tmp buffers
log("=== TEST 1: Separate tmp vs Shared tmp ===")
fh1 = audio[:fftSize].copy()
sh1 = audio[fftSize:2*fftSize].copy()
t1a = np.zeros(fftSize+2, dtype=np.float32)
m1a = dsp.arm_mfcc_f32(mfccf32, fh1, t1a)
t1b = np.zeros(fftSize+2, dtype=np.float32)
m1b = dsp.arm_mfcc_f32(mfccf32, sh1, t1b)

fh2 = audio[:fftSize].copy()
sh2 = audio[fftSize:2*fftSize].copy()
t_shared = np.zeros(fftSize+2, dtype=np.float32)
m2a = dsp.arm_mfcc_f32(mfccf32, fh2, t_shared)
m2b = dsp.arm_mfcc_f32(mfccf32, sh2, t_shared)

log(f"W1 max diff (sep vs shared tmp): {np.max(np.abs(m1a-m2a)):.2e}")
log(f"W2 max diff (sep vs shared tmp): {np.max(np.abs(m1b-m2b)):.2e}")
log()

# TEST 2: Does arm_mfcc_f32 modify input?
log("=== TEST 2: Does arm_mfcc_f32 modify input? ===")
inp = audio[:fftSize].copy()
inp_orig = inp.copy()
t = np.zeros(fftSize+2, dtype=np.float32)
_ = dsp.arm_mfcc_f32(mfccf32, inp, t)
modified = not np.array_equal(inp, inp_orig)
log(f"Input modified: {modified}")
if modified:
    log(f"Max input change: {np.max(np.abs(inp-inp_orig)):.6e}")
log()

# TEST 3: Call order (W2 first, then W1)
log("=== TEST 3: Call order effect ===")
s2f = audio[fftSize:2*fftSize].copy()
s1f = audio[:fftSize].copy()
tr1 = np.zeros(fftSize+2, dtype=np.float32)
mr2 = dsp.arm_mfcc_f32(mfccf32, s2f, tr1)
tr2 = np.zeros(fftSize+2, dtype=np.float32)
mr1 = dsp.arm_mfcc_f32(mfccf32, s1f, tr2)

log(f"W1 (1st call vs 2nd call) max diff: {np.max(np.abs(m1a-mr1)):.2e}")
log(f"W2 (2nd call vs 1st call) max diff: {np.max(np.abs(m1b-mr2)):.2e}")
log()

# TEST 4: View vs Copy (THE KEY TEST)
log("=== TEST 4: numpy VIEW vs COPY (KEY TEST) ===")
sample_copy = audio.copy()
fh_copy = sample_copy[:fftSize].copy()   # COPY
sh_copy = sample_copy[fftSize:2*fftSize].copy()   # COPY
tc1 = np.zeros(fftSize+2, dtype=np.float32)
mc1 = dsp.arm_mfcc_f32(mfccf32, fh_copy, tc1)
tc2 = np.zeros(fftSize+2, dtype=np.float32)
mc2 = dsp.arm_mfcc_f32(mfccf32, sh_copy, tc2)

sample_view = audio.copy()
fh_view = sample_view[:fftSize]   # VIEW (no copy)
sh_view = sample_view[fftSize:2*fftSize]   # VIEW (no copy)
tv1 = np.zeros(fftSize+2, dtype=np.float32)
mv1 = dsp.arm_mfcc_f32(mfccf32, fh_view, tv1)

log(f"After 1st MFCC call, was sample_view[0:1024] modified? {not np.array_equal(sample_view[:fftSize], audio[:fftSize])}")
log(f"After 1st MFCC call, was sample_view[1024:2048] modified? {not np.array_equal(sample_view[fftSize:2*fftSize], audio[fftSize:2*fftSize])}")

tv2 = np.zeros(fftSize+2, dtype=np.float32)
mv2 = dsp.arm_mfcc_f32(mfccf32, sh_view, tv2)

log(f"W1 max diff (copy vs view): {np.max(np.abs(mc1-mv1)):.2e}")
log(f"W2 max diff (copy vs view): {np.max(np.abs(mc2-mv2)):.2e}")
log()
if np.max(np.abs(mc2-mv2)) > 0.01:
    log("*** SIGNIFICANT DIFFERENCE FOUND IN WINDOW 2 ***")
    log(f"  Copy W2 DCT[0]: {mc2[0]:.6f}")
    log(f"  View W2 DCT[0]: {mv2[0]:.6f}")
    log(f"  Diff: {abs(mc2[0]-mv2[0]):.6f}")
    log(f"  -> arm_mfcc_f32 modifies input IN-PLACE.")
    log(f"  -> When using a VIEW, the modification to W1 data")
    log(f"     corrupts the shared buffer, affecting W2!")
    log()

# Compare all features
log("=== FEATURE COMPARISON (copy) ===")
full_copy = np.concatenate((mc1, mc2))
log(f"Feature[0]  (W1 DCT[0]): {full_copy[0]:.6f}")
log(f"Feature[13] (W2 DCT[0]): {full_copy[13]:.6f}")
log()
log("=== FEATURE COMPARISON (view) ===")
full_view = np.concatenate((mv1, mv2))
log(f"Feature[0]  (W1 DCT[0]): {full_view[0]:.6f}")
log(f"Feature[13] (W2 DCT[0]): {full_view[13]:.6f}")

f.close()
print(f"\nResults written to: {OUT_FILE}")
