# Python scripts for batch analysis of patch-clamp data

Python tools for analyzing whole-cell patch clamp recordings stored in Axon Binary Format (`.abf`) files.

## Repository Contents

| Script | Description |
|----------|-------------|
| `plot_traces.py` | Visualize voltage and current traces from ABF recordings |
| `patch_by_currents.py` | Extract electrophysiological features across multiple current injection steps |
| `PatchClampAnalysisnalysis.py` | Quantify action potential waveform properties from a selected sweep |

---

## Features

### Visualization
- Plot voltage responses across all sweeps
- Plot injected current protocols
- Quick quality control of recordings

### Intrinsic Membrane Properties
- Resting membrane potential (RMP)
- Input resistance
- Membrane capacitance
- Rheobase

### Firing Properties
- Spike count
- Firing frequency
- Average inter-spike interval (ISI)

### Action Potential Waveform Analysis
- Spike threshold
- AP amplitude
- Rise time (10–90%)
- Decay time (90–10%)
- Half-width
- Afterhyperpolarization (AHP)
- Latency to first spike

---

## Requirements

```bash
pip install pyabf efel numpy pandas matplotlib openpyxl
```

## Scripts

### 1. plot_traces.py

Visualizes voltage and current traces from ABF recordings.

### 2. patch_by_currents.py

Extracts:
- RMP
- Input resistance
- Membrane capacitance
- Rheobase
- Firing rate
- AP count
- AP threshold
- AP amplitude
- Rise time
- Decay time
- Half-width
- fAHP

Outputs:
- `extracted_features.xlsx`
- `average_across_currents.xlsx`

### 3. PatchClampAnalysisnalysis.py

Measures the first action potential from a selected sweep and extracts:
- Latency
- Threshold
- AP height
- Rise time
- Decay time
- Half-width
- AHP

Output:
- `compiled_data.csv`

---

## Typical Workflow

```text
ABF Recordings
      │
      ├── plot_traces.py
      │        └── Quality Control
      │
      ├── patch_by_currents.py
      │        ├── Passive Properties
      │        ├── Firing Properties
      │        └── Excel Reports
      │
      └── ap_waveform_analysis.py
               └── AP Waveform Metrics
```

