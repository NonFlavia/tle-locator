# TLE Locator
 
A small Python tool that reads files containing many satellite orbital
data sets (TLE, Two-Line Element) and tells you where a chosen satellite
is right now.
 
> **Work in progress.** A personal project, built to learn how TLE data
> and orbital propagation work. See [Planned](#planned).
 
## Why I built this
 
I am passionate about physics, and this program was born from the wish
to join that passion with programming. It took me longer than expected
and it is still evolving. I would like it to become useful to
scientists, even if only in a small way: it is a daydream, but why not?
 
For now, the program looks for a satellite by its catalog number or its
name, and saves its position in a text file, in a folder it creates by
itself. I chose plain text to make the result easy to read for everyone.
If a result for that satellite already exists, the program asks whether
to overwrite it or to create a new version (`v0`, `v1`, `v2`: yes,
programmers count from 0).
 
## What it does
 
- Reads a file with many TLEs.
- Downloads fresh element sets from CelesTrak when the local copy is
  missing or too far from its epoch, and reuses the cached copy
  otherwise.
- Asks which satellite you want, and lists the available ones on
  request.
- Finds a satellite by its catalog number or by name.
- Computes its current latitude, longitude and height with Skyfield.
- Warns when the TLE is too far from its epoch to be reliable.
- Validates the result with Pydantic.
- Prints the result and saves it to a text file with a versioned name
  (`99003_v0.txt`, `99003_v1.txt`, ...).
 
## Example
 
```
$ python src/main.py
Loaded 11 satellites
Type a satellite name or catalog number, or 'list' to see them all
> 25544
name: ISS (ZARYA)
catalog_number: 25544
latitude_deg: -17.579451066896354
longitude_deg: -17.68010090624889
height_km: 418.27769568475236
```
 
## Checked against real data
 
Using a fresh TLE for the International Space Station, the position
computed by this program matched a public live tracker to within 0.13°
(about 15 km on the ground) and the altitude to within 100 metres. At
7.65 km/s, that ground distance is less than two seconds of flight: the
gap is the time between the two readings, not an error in the
computation.
 
## Planned
 
- Reading OMM data, the modern replacement for TLE, so that recently
  catalogued objects with six-digit numbers are covered too.
- Choosing the input file from the command line.
- A graphical interface.
 
## How to run
 
```
pip install -r requirements.txt
python src/main.py
```
 
## Project structure
 
```
src/
├── main.py        entry point: ties the pieces together
├── satellites.py  everything that talks to Skyfield: loading,
│                  downloading, searching, position and TLE age
├── output.py      writing results to text files
├── cli.py         the terminal dialogue with the user
├── models.py      the validated result (Pydantic)
└── paths.py       file locations and the CelesTrak URL
```
 
Dependencies only point one way: `cli` and `main` use `satellites` and
`output`, never the other way round. A graphical interface would replace
`cli.py` and leave everything else untouched.
 
## Sample data
 
`data/tle_multi_fittizio.tle` contains **fictional** satellites, made up
to test the program offline. They do not match any real object.
 
Real element sets are not stored in this repository: the program
downloads them from [CelesTrak](https://celestrak.org/) when the local
copy is missing or too far from its epoch.
 
## Built with
 
Python, [Skyfield](https://rhodesmill.org/skyfield/), Pydantic.
 