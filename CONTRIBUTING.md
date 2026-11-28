# Contributing to ProctorAI

Thank you for contributing to **ProctorAI — Edge-AI Intelligent Examination Invigilator**!

## Getting Started

1. Fork and clone the repository:
   ```bash
   git clone https://github.com/Ankitraj-Sharma/exam-proctoring-ai.git
   cd exam-proctoring-ai
   ```

2. Create a virtual environment and install dependencies:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. Launch the Streamlit application:
   ```bash
   streamlit run app.py
   ```

## Development & Test Guidelines

- Run all unit tests:
  ```bash
  python -m unittest discover -p "test_*.py"
  ```
- All video frame processing operations must execute under 15ms per frame to maintain WebRTC video throughput.
- Keep facial landmark and gaze calculations scale-invariant.
