# Semesterplan Template Generator
A simple template file generator for the [Classrooms _Semesterplan_ component](https://github.com/SilasBerger/teaching-website/tree/main/website/components/Semesterplan).

## Usage
- `python3 -m venv venv`
- `source ./venv/bin/activate`
- `pip install -r requirements.txt`
- `cp manifest.example.json manifest.json`
- Fill in the required information in `manifest.json`
- `python terminplan_generator.py`
- Copy the files from `./output` to the required place in the teaching website source
