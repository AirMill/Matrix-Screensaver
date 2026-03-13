A custyom Matrix screensaver with adjustment functions for most fo the parameters of the digital rain. 

Can save presets
Can load presets
Can run in small window in app or fullscreen

Copiled in one exe file. 

---

# Matrix Screensaver

A high-performance **Matrix-style digital rain screensaver** implemented in Python.
The renderer generates vertical streams of characters with glow, fading traces, and controlled spacing to avoid symbol overlap while maintaining smooth animation.

The goal of the project is to recreate the iconic **Matrix terminal rain** effect while keeping the renderer lightweight and capable of **stable 60 FPS**.

---

# Features

• Matrix-style falling character streams
• Glow effect for leading symbols (“tulip”)
• Fading trail symbols
• Non-overlapping character spacing
• Adjustable stream speed and density
• Random symbol mutation for realistic rain effect
• Multiple render layers
• Stable animation at 60 FPS

---

# Visual Behavior

Each stream consists of:

**Tulip (Head Symbol)**
Bright glowing character leading the stream.

**Trace Symbols**
Fading characters behind the tulip that slowly disappear.

**Mutation**
Characters randomly change to simulate digital noise.

**Spacing Control**
Characters maintain a small gap to avoid visual overlap.

---

# Project Structure

```
Matrix/
│
├── main.py
├── app.py
├── render.py
├── stream.py
├── stream_fast.py
└── README.md
```

### main.py

Entry point of the program.

### app.py

Application wrapper responsible for window management and input.

### render.py

Core renderer responsible for:

* spawning streams
* updating streams
* managing render layers
* maintaining frame timing

### stream.py

Base stream logic.

Handles:

* symbol position
* trail lifetime
* mutation
* spacing control

### stream_fast.py

Optimized stream implementation used by the renderer for performance.

---

# Rendering Rules

To ensure the streams remain readable:

• Symbols must **never overlap vertically**
• Gap between characters: **2–5 pixels**
• Spacing must be **independent of font size**
• Streams should maintain smooth motion without jitter

---

# Core Parameters

Typical tuning values:

```
FONT_SIZE = 24

TULIP_SPEED = 210.0
TRACE_SPEED_FACTOR = 0.07

TULIP_LENGTH = 1

TRACE_GLOW_RATIO = 0.005
TULIP_GLOW_INTENSITY = 25

MAX_TRACE_LIFE = 3.2
MIN_TRACE_LIFE = 1.8

MUTATION_CHANCE = 0.70

X_JITTER = 1.5
SLOT_STEP = 34
```

These parameters control:

| Parameter          | Description                   |
| ------------------ | ----------------------------- |
| FONT_SIZE          | Symbol size                   |
| TULIP_SPEED        | Head symbol fall speed        |
| TRACE_SPEED_FACTOR | Trail speed relative to head  |
| MUTATION_CHANCE    | Probability of symbol change  |
| TRACE_GLOW_RATIO   | Glow applied to trace symbols |
| MAX_TRACE_LIFE     | Maximum trail lifetime        |
| MIN_TRACE_LIFE     | Minimum trail lifetime        |
| X_JITTER           | Horizontal randomness         |
| SLOT_STEP          | Horizontal stream spacing     |

---

# Performance

Renderer targets:

**60 FPS stable frame rate**

Optimizations include:

• lightweight stream objects
• minimal allocations per frame
• optimized update loops
• reduced overdraw

---

# Known Issues

Possible issues that may appear during development:

• stream spacing errors if font metrics change
• overlapping symbols when spacing logic is bypassed
• visual gaps if slot timing is misaligned

---

# Future Improvements

Planned enhancements:

• GPU acceleration (OpenGL / moderngl)
• customizable symbol sets
• color gradients per stream
• adaptive density scaling
• fullscreen screensaver mode

---

# Running

```
python main.py
```

---

# Inspiration

Inspired by the **digital rain effect** from:

**The Matrix (1999)**.
